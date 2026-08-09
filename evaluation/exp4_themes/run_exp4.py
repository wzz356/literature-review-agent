"""Experiment 4 (M4): theme-organization strategy comparison.

Variants over the 21 frozen evidence cards of formal run 20260808_151231:
  A one_shot   — themes and assignments produced in a single LLM call
  B two_stage  — define 3-6 themes first, then assign papers in batches of 5
  C balanced   — B plus a deterministic Python balance pass (empty themes
                 dropped, singleton themes merged by an LLM reassignment call,
                 >70% dominance flagged)

Metrics: theme count, in-range (3-6), assignment coverage, unassigned papers,
singleton themes, dominant-theme share, plus LLM-judge coherence/distinctness
scores (1-5, disclosed as automated judgment).
"""
from __future__ import annotations

import csv
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import TOPIC, call_llm, extract_json, topic1_artifacts, write_json

EXP_DIR = Path(__file__).resolve().parent


def compress_cards(cards: list[dict]) -> list[dict]:
    return [{
        "paper_id": c["paper_id"], "title": c["title"],
        "research_question": str(c.get("research_question", ""))[:300],
        "method": str(c.get("method", ""))[:300],
        "main_findings": str(c.get("main_findings", ""))[:300],
    } for c in cards]


def llm_json(instructions: str, payload, max_tokens: int = 1800):
    import json
    raw = call_llm(instructions, json.dumps(payload, ensure_ascii=False), max_tokens=max_tokens)
    return raw, extract_json(raw)


def define_themes(compact: list[dict]) -> tuple[str, list[dict]]:
    raw, parsed = llm_json(
        "You are organising a literature review on "
        f"'{TOPIC}'. From the compressed evidence cards, define 3-6 research-mechanism "
        "themes. Group by shared research problem/mechanism, never by author or year. "
        'Return JSON only: {"themes": [{"theme_id": "T1", "name": str, "description": str, '
        '"inclusion_rule": str, "exclusion_rule": str}]}.',
        compact, max_tokens=2000,
    )
    themes = parsed.get("themes", []) if isinstance(parsed, dict) else []
    return raw, [t for t in themes if isinstance(t, dict) and t.get("theme_id") and t.get("name")]


def assign_batch(themes: list[dict], batch: list[dict]) -> list[dict]:
    theme_brief = [{"theme_id": t["theme_id"], "name": t["name"], "inclusion_rule": t.get("inclusion_rule", "")} for t in themes]
    _, parsed = llm_json(
        "Assign each paper to exactly one primary theme from the supplied list. "
        'Return JSON only: {"assignments": [{"paper_id": str, "theme_id": str, "reason": "<=25 words"}]}. '
        "Every paper_id in the input must appear exactly once; theme_id must come from the list.",
        {"themes": theme_brief, "papers": batch}, max_tokens=1500,
    )
    return parsed.get("assignments", []) if isinstance(parsed, dict) else []


def run_variant_a(compact: list[dict]) -> dict:
    raw, parsed = llm_json(
        "You are organising a literature review on "
        f"'{TOPIC}'. In ONE step, define 3-6 research-mechanism themes AND assign every paper "
        "to exactly one primary theme. Return JSON only: "
        '{"themes": [{"theme_id": "T1", "name": str, "description": str}], '
        '"assignments": [{"paper_id": str, "theme_id": str, "reason": "<=25 words"}]}.',
        compact, max_tokens=4000,
    )
    return {"raw": raw, "themes": (parsed or {}).get("themes", []), "assignments": (parsed or {}).get("assignments", [])}


def run_variant_b(compact: list[dict]) -> dict:
    raw_def, themes = define_themes(compact)
    assignments, raws = [], [raw_def]
    for i in range(0, len(compact), 5):
        batch = compact[i : i + 5]
        try:
            assignments.extend(assign_batch(themes, batch))
        except Exception as error:
            raws.append(f"batch {i // 5} error: {error}")
        raws.append(f"batch {i // 5} done")
    return {"raw": "\n---\n".join(raws), "themes": themes, "assignments": assignments}


def balance_pass(result: dict, compact: list[dict]) -> dict:
    """Variant C: deterministic Python post-processing over variant B output."""
    themes = [t for t in result["themes"]]
    assignments = [a for a in result["assignments"] if isinstance(a, dict)]
    valid_ids = {t["theme_id"] for t in themes}
    counts = Counter(a.get("theme_id") for a in assignments)
    # Drop empty themes.
    themes = [t for t in themes if counts.get(t["theme_id"], 0) > 0]
    valid_ids = {t["theme_id"] for t in themes}
    # Papers with invalid/missing theme get reassigned by the LLM to a kept theme.
    fixed, notes = [], []
    for a in assignments:
        if a.get("theme_id") not in valid_ids:
            try:
                reassigned = assign_batch(themes, [c for c in compact if c["paper_id"] == a.get("paper_id")])
                if reassigned and reassigned[0].get("theme_id") in valid_ids:
                    a = {**a, "theme_id": reassigned[0]["theme_id"], "reason": "balance-pass reassignment"}
                    notes.append(f"reassigned {a.get('paper_id')}")
            except Exception:
                notes.append(f"failed to reassign {a.get('paper_id')}")
        fixed.append(a)
    counts = Counter(a.get("theme_id") for a in fixed)
    # Singleton themes: merge into the largest theme (deterministic rule).
    largest = counts.most_common(1)[0][0] if counts else None
    for tid, n in list(counts.items()):
        if n == 1 and largest and tid != largest:
            for a in fixed:
                if a.get("theme_id") == tid:
                    a["theme_id"] = largest
                    a["reason"] = "singleton merged into largest theme"
            notes.append(f"singleton theme {tid} merged into {largest}")
    counts = Counter(a.get("theme_id") for a in fixed)
    total = sum(counts.values()) or 1
    dominant = {tid: n / total for tid, n in counts.items() if n / total > 0.7}
    return {"themes": [t for t in themes if counts.get(t["theme_id"], 0) > 0],
            "assignments": fixed, "notes": notes, "dominant_flags": dominant}


def structural_metrics(result: dict, paper_ids: list[str]) -> dict:
    themes = result.get("themes", [])
    assignments = [a for a in result.get("assignments", []) if isinstance(a, dict)]
    valid_ids = {t.get("theme_id") for t in themes}
    assigned = {a.get("paper_id") for a in assignments if a.get("theme_id") in valid_ids}
    counts = Counter(a.get("theme_id") for a in assignments if a.get("theme_id") in valid_ids)
    total = len(paper_ids)
    return {
        "theme_count": len(themes),
        "theme_count_in_3_6": int(3 <= len(themes) <= 6),
        "coverage": round(len(assigned & set(paper_ids)) / total, 3),
        "unassigned": total - len(assigned & set(paper_ids)),
        "singleton_themes": sum(1 for n in counts.values() if n == 1),
        "max_theme_share": round(max(counts.values(), default=0) / max(sum(counts.values()), 1), 3),
    }


def judge_themes(result: dict) -> dict:
    """LLM-judge coherence/distinctness (1-5), disclosed as automated."""
    brief = [{"theme_id": t.get("theme_id"), "name": t.get("name"), "description": str(t.get("description", ""))[:200]} for t in result.get("themes", [])]
    if not brief:
        return {"coherence": None, "distinctness": None, "rationale": "no themes"}
    _, parsed = llm_json(
        "Rate this theme structure for a literature review on "
        f"'{TOPIC}'. Score coherence (papers within a theme genuinely belong together, 1-5) "
        "and distinctness (themes are clearly separable, 1-5). "
        'Return JSON only: {"coherence": int, "distinctness": int, "rationale": "<=40 words"}.',
        brief, max_tokens=400,
    )
    return parsed if isinstance(parsed, dict) else {"coherence": None, "distinctness": None, "rationale": "judge parse failure"}


def main() -> None:
    art = topic1_artifacts()
    cards = art["cards"]
    paper_ids = [c["paper_id"] for c in cards]
    compact = compress_cards(cards)
    write_json(EXP_DIR / "experiment_config.json", {
        "experiment": "exp4_themes", "topic": TOPIC, "paper_count": len(cards),
        "variants": ["A_one_shot", "B_two_stage", "C_balanced"],
        "backend": "deepseek (project .env)",
        "inputs": "frozen evidence_cards.json of run 20260808_151231, compressed to 300 chars/field",
        "judge": "DeepSeek LLM-as-judge for coherence/distinctness; automated, not human labels",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    })

    results = {"A_one_shot": run_variant_a(compact), "B_two_stage": run_variant_b(compact)}
    results["C_balanced"] = {**results["B_two_stage"], **balance_pass(results["B_two_stage"], compact)}

    rows = []
    for variant, res in results.items():
        write_json(EXP_DIR / "raw_outputs" / f"{variant}.json", res)
        metrics = structural_metrics(res, paper_ids)
        scores = judge_themes(res)
        rows.append({"variant": variant, **metrics,
                     "coherence_1_5": scores.get("coherence"), "distinctness_1_5": scores.get("distinctness"),
                     "judge_rationale": str(scores.get("rationale", ""))[:200]})
        print(variant, rows[-1], flush=True)

    with open(EXP_DIR / "metrics.csv", "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print("done")


if __name__ == "__main__":
    main()
