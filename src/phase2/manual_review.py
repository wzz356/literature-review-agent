"""Validate and import manually completed Screening V2 review worksheets."""

from __future__ import annotations

import csv
from pathlib import Path

from .llm import screening_decision
from .schemas import ScreeningReassessment


def _integer(row: dict[str, str], field: str, path: Path, row_number: int) -> int:
    value = (row.get(field) or "").strip()
    if not value:
        raise ValueError(f"{path}:{row_number} is missing {field}.")
    try:
        return int(value)
    except ValueError as error:
        raise ValueError(f"{path}:{row_number} has a non-integer {field}: {value!r}.") from error


def _evidence_source(value: str) -> str:
    normalised = value.strip().lower()
    if normalised == "title_and_abstract":
        return "abstract"
    if normalised in {"fulltext", "abstract", "unavailable"}:
        return normalised
    raise ValueError(f"Unsupported evidence_source {value!r}; expected fulltext, abstract, or unavailable.")


def load_manual_reassessments(paths: list[Path]) -> list[ScreeningReassessment]:
    """Import completed rows and enforce the same Python decision rule as V2.

    Blank decision rows are ignored so one worksheet may be reviewed in stages.
    A filled decision must include all three component scores and agree with the
    frozen threshold; this prevents accidental manual spreadsheet drift.
    """

    assessments: dict[str, ScreeningReassessment] = {}
    for path in paths:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            for row_number, row in enumerate(csv.DictReader(handle), start=2):
                decision = (row.get("screening_decision") or "").strip().title()
                if not decision:
                    continue
                if decision not in {"Include", "Borderline", "Exclude"}:
                    raise ValueError(f"{path}:{row_number} has invalid screening_decision {decision!r}.")
                paper_id = (row.get("paper_id") or "").strip()
                if not paper_id:
                    raise ValueError(f"{path}:{row_number} is missing paper_id.")
                direct = _integer(row, "direct_topic_relevance", path, row_number)
                scope = _integer(row, "scope_match", path, row_number)
                usefulness = _integer(row, "review_usefulness", path, row_number)
                total = direct + scope + usefulness
                evidence = _evidence_source(row.get("evidence_source") or "")
                expected = screening_decision(total, direct, "title_only" if evidence == "unavailable" else "title_and_abstract")
                if decision != expected:
                    raise ValueError(f"{path}:{row_number} decision {decision} conflicts with the frozen rule; expected {expected} for total {total}.")
                assessment = ScreeningReassessment(
                    paper_id=paper_id, direct_topic_relevance=direct, scope_match=scope,
                    review_usefulness=usefulness, total_score=total, decision=decision,
                    reason=(row.get("screening_reason") or "").strip() or None,
                    evidence_source=evidence, assessment_mode="manual",
                    reviewer=(row.get("reviewer") or "").strip() or None,
                )
                previous = assessments.get(paper_id)
                if previous and previous != assessment:
                    raise ValueError(f"Conflicting completed manual reviews for paper_id {paper_id}.")
                assessments[paper_id] = assessment
    return [assessments[paper_id] for paper_id in sorted(assessments)]
