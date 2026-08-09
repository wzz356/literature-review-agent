"""Experiment 5 (M4): review-generation strategy comparison.

Inputs are the frozen artifacts of formal run 20260808_151231 (themes,
synthesis, assignments, compressed evidence cards with P-numbers).
Variants:
  A one_shot  — full review in a single LLM call
  B staged    — outline -> per-theme sections -> intro/conclusion -> assemble
  C audited   — B plus a citation audit and one bounded repair pass

Metrics: citation validity rate (deterministic), invalid citation count,
mean distinct papers cited per theme section, single-paper paragraph ratio
(paper-listing proxy), word count, and LLM-judge synthesis/logic scores (1-5,
disclosed as automated judgment).
"""
from __future__ import annotations

import csv
import json
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import TOPIC, TOPIC1_DIR, call_llm, extract_json, load_json, topic1_artifacts, write_json

EXP_DIR = Path(__file__).resolve().parent


def build_inputs() -> dict:
    art = topic1_artifacts()
    assignments = load_json(TOPIC1_DIR / "paper_theme_assignments.json")
    pid_to_num = {c["paper_id"]: f"P{i + 1:03d}" for i, c in enumerate(art["cards"])}
    compact = [{
        "ref": pid_to_num[c["paper_id"]], "title": c["title"],
        "research_question": str(c.get("research_question", ""))[:250],
        "method": str(c.get("method", ""))[:250],
        "main_findings": str(c.get("main_findings", ""))[:350],
        "limitations": str(c.get("limitations", ""))[:200],
    } for c in art["cards"]]
    theme_papers = defaultdict(list)
    for a in assignments:
        num = pid_to_num.get(a["paper_id"])
        if num:
            theme_papers[a["primary_theme_id"]].append(num)
    themes = [{
        "theme_id": t["theme_id"], "name": t["name"], "description": t["description"][:250],
        "papers": theme_papers.get(t["theme_id"], []),
    } for t in art["themes"]]
    synthesis = {s["theme_id"]: {k: str(v)[:300] for k, v in s.items() if k != "theme_id"} for s in art["synthesis"]}
    return {"pid_to_num": pid_to_num, "compact": compact, "themes": themes, "synthesis": synthesis}


CITE_RULE = (
    "Cite papers ONLY with their reference keys like [P003] or [P003, P007]. "
    "Never invent keys, DOIs, authors, or findings. Every claim must cite a key from the supplied list."
)


def variant_a(inputs: dict) -> str:
    payload = {"topic": TOPIC, "themes": inputs["themes"], "papers": inputs["compact"]}
    return call_llm(
        f"Write a literature review on '{TOPIC}' in one pass: introduction, one section per supplied "
        f"theme, and a conclusion with limitations and future directions. 700-1000 words. {CITE_RULE}",
        json.dumps(payload, ensure_ascii=False), max_tokens=6000,
    )


def variant_b(inputs: dict) -> dict:
    # 1) Outline.
    outline_raw = call_llm(
        f"Draft an outline for a literature review on '{TOPIC}': title, 2-3 introduction points, "
        "one line per supplied theme describing its section angle, and 2-3 conclusion points. "
        'Return JSON only: {"title": str, "intro_points": [str], "sections": [{"theme_id": str, "angle": str}], '
        '"conclusion_points": [str]}.',
        json.dumps({"themes": inputs["themes"]}, ensure_ascii=False), max_tokens=1200,
    )
    outline = extract_json(outline_raw) or {"title": f"Literature review: {TOPIC}", "sections": []}
    # 2) Per-theme sections.
    sections = {}
    for theme in inputs["themes"]:
        papers = [p for p in inputs["compact"] if p["ref"] in set(theme["papers"])]
        payload = {"theme": theme, "synthesis": inputs["synthesis"].get(theme["theme_id"], {}), "papers": papers}
        sections[theme["theme_id"]] = call_llm(
            f"Write the review section for the theme '{theme['name']}' (150-220 words). Open with a claim, "
            f"synthesise at least two papers, compare methods/findings, note disagreements and limits. "
            f"Do not list papers one by one. {CITE_RULE}",
            json.dumps(payload, ensure_ascii=False), max_tokens=2000,
        )
    # 3) Introduction and conclusion.
    intro = call_llm(
        f"Write the introduction (120-180 words) for a literature review on '{TOPIC}': background, scope, "
        f"corpus size of {len(inputs['compact'])} papers, and structure. {CITE_RULE}",
        json.dumps({"outline": outline}, ensure_ascii=False), max_tokens=1200,
    )
    conclusion = call_llm(
        f"Write the conclusion (120-180 words): consensus, disagreements, gaps, future directions. "
        f"Only claims supported by the supplied synthesis. {CITE_RULE}",
        json.dumps({"synthesis": inputs["synthesis"]}, ensure_ascii=False), max_tokens=1200,
    )
    parts = [f"# {outline.get('title', 'Literature review')}", "## Introduction", intro]
    for theme in inputs["themes"]:
        parts += [f"## {theme['name']}", sections.get(theme["theme_id"], "")]
    parts += ["## Conclusion", conclusion]
    return {"outline": outline, "sections": sections, "intro": intro, "conclusion": conclusion,
            "review": "\n\n".join(parts)}


def citation_audit(review: str, allowed: set[str]) -> dict:
    cited = re.findall(r"\[((?:P\d{3})(?:\s*,\s*P\d{3})*)\]", review)
    ids = [i.strip() for group in cited for i in group.split(",")]
    invalid = [i for i in ids if i not in allowed]
    return {"total": len(ids), "invalid": invalid,
            "validity_rate": round(1 - len(invalid) / len(ids), 3) if ids else None}


def repair_citations(review: str, allowed: set[str], invalid: list[str]) -> str:
    return call_llm(
        "The following review contains invalid citation keys: "
        f"{', '.join(sorted(set(invalid)))}. Valid keys are: {', '.join(sorted(allowed))}. "
        "Rewrite the review removing or replacing every invalid key with the closest valid one; "
        "if no valid key supports a claim, delete that claim. Keep everything else unchanged.",
        review, max_tokens=6000,
    )


def listing_ratio(review: str) -> float:
    paras = [p for p in review.split("\n\n") if p.strip() and not p.strip().startswith("#")]
    if not paras:
        return 0.0
    single = sum(1 for p in paras if len(re.findall(r"P\d{3}", p)) == len(set(re.findall(r"P\d{3}", p))) == 1)
    return round(single / len(paras), 3)


def section_paper_spread(review: str) -> float:
    sections = re.split(r"\n## ", review)
    spreads = []
    for sec in sections:
        if sec.lower().startswith(("introduction", "conclusion")):
            continue
        ids = set(re.findall(r"P\d{3}", sec))
        if ids:
            spreads.append(len(ids))
    return round(sum(spreads) / len(spreads), 2) if spreads else 0.0


def judge_review(review: str) -> dict:
    raw = call_llm(
        f"Rate this literature review on '{TOPIC}'. Score synthesis (papers compared and integrated, "
        "not listed one by one, 1-5) and logic (coherent argument flow, 1-5). "
        'Return JSON only: {"synthesis": int, "logic": int, "rationale": "<=40 words"}.',
        review[:6000], max_tokens=400,
    )
    parsed = extract_json(raw)
    return parsed if isinstance(parsed, dict) else {"synthesis": None, "logic": None, "rationale": "judge parse failure"}


def main() -> None:
    inputs = build_inputs()
    allowed = set(inputs["pid_to_num"].values())
    write_json(EXP_DIR / "experiment_config.json", {
        "experiment": "exp5_review", "topic": TOPIC, "paper_count": len(inputs["compact"]),
        "variants": ["A_one_shot", "B_staged", "C_audited"], "backend": "deepseek (project .env)",
        "inputs": "frozen themes/synthesis/assignments/cards of run 20260808_151231",
        "judge": "DeepSeek LLM-as-judge for synthesis/logic; automated, not human labels",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    })

    reviews = {"A_one_shot": variant_a(inputs)}
    b = variant_b(inputs)
    reviews["B_staged"] = b["review"]
    audit = citation_audit(b["review"], allowed)
    reviews["C_audited"] = b["review"] if not audit["invalid"] else repair_citations(b["review"], allowed, audit["invalid"])
    write_json(EXP_DIR / "raw_outputs" / "variant_b_parts.json",
               {"outline": b["outline"], "sections": b["sections"]})

    rows = []
    for variant, text in reviews.items():
        (EXP_DIR / "raw_outputs").mkdir(parents=True, exist_ok=True)
        (EXP_DIR / "raw_outputs" / f"{variant}.md").write_text(text, encoding="utf-8", newline="\n")
        audit = citation_audit(text, allowed)
        scores = judge_review(text)
        rows.append({
            "variant": variant, "word_count": len(text.split()),
            "citations_total": audit["total"], "citation_validity_rate": audit["validity_rate"],
            "invalid_citations": ";".join(sorted(set(audit["invalid"]))),
            "mean_papers_per_section": section_paper_spread(text),
            "single_paper_paragraph_ratio": listing_ratio(text),
            "synthesis_1_5": scores.get("synthesis"), "logic_1_5": scores.get("logic"),
            "judge_rationale": str(scores.get("rationale", ""))[:200],
        })
        print(variant, rows[-1], flush=True)

    with open(EXP_DIR / "metrics.csv", "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print("done")


if __name__ == "__main__":
    main()
