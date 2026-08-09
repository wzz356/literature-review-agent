"""Human-label evaluation for the frozen Phase 1 screening decisions.

This module deliberately refuses blank labels.  It reports model-vs-human
metrics only after a reviewer has entered the Gold Standard in the CSV created
by :func:`build_gold_template`.
"""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

from .data import write_json


VALID_HUMAN_LABELS = {"include", "exclude", "borderline"}


def _binary_metrics(rows: list[dict], predictor) -> dict:
    counts = Counter()
    cases: list[dict] = []
    for row in rows:
        actual = row["human_label"] == "include"
        predicted = predictor(row)
        outcome = "tp" if predicted and actual else "fp" if predicted else "fn" if actual else "tn"
        counts[outcome] += 1
        if outcome in {"fp", "fn"}:
            cases.append({"paper_id": row["paper_id"], "title": row["title"], "outcome": outcome})
    precision = counts["tp"] / (counts["tp"] + counts["fp"]) if counts["tp"] + counts["fp"] else 0.0
    recall = counts["tp"] / (counts["tp"] + counts["fn"]) if counts["tp"] + counts["fn"] else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"confusion_matrix": dict(counts), "precision": precision, "recall": recall, "f1": f1, "errors": cases}


def evaluate_gold_labels(gold_csv: Path, destination: Path) -> dict:
    """Compare three frozen score-to-decision strategies on human labels.

    ``binary`` reproduces Phase 1's Include label.  ``five_point`` compresses
    the 10-point total score before choosing 4/5 as positive.  ``multidim``
    preserves the documented 7+ threshold and title-only safeguard.
    Borderline human labels remain visible in the report and count as
    non-includes for the binary metrics; their count is never hidden.
    """

    with gold_csv.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    incomplete = [row.get("paper_id", "") for row in rows if row.get("human_label", "").strip().lower() not in VALID_HUMAN_LABELS]
    if incomplete:
        raise ValueError(f"Gold CSV has {len(incomplete)} blank/invalid human labels; finish manual annotation first.")

    for row in rows:
        row["human_label"] = row["human_label"].strip().lower()
        row["score"] = int(row["phase1_total_score"])
        row["phase1_decision"] = row["phase1_decision"].strip().lower()
        row["evidence_available"] = row["evidence_available"].strip().lower()

    report = {
        "label_count": len(rows),
        "human_label_distribution": dict(Counter(row["human_label"] for row in rows)),
        "borderline_policy": "reported separately and treated as non-include for binary metrics",
        "strategies": {
            "binary_phase1": _binary_metrics(rows, lambda row: row["phase1_decision"] == "include"),
            "five_point_score": _binary_metrics(rows, lambda row: (row["score"] + 1) // 2 >= 4),
            "ten_point_multidimensional": _binary_metrics(
                rows,
                lambda row: row["score"] >= 7 and row["evidence_available"] != "title_only",
            ),
        },
        "manual_review_queue": [
            {"paper_id": row["paper_id"], "title": row["title"], "human_reason": row.get("human_reason", ""), "notes": row.get("notes", "")}
            for row in rows if row["human_label"] == "borderline"
        ],
    }
    write_json(destination, report)
    return report
