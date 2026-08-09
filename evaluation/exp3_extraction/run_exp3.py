"""Experiment 3 (M4): information-extraction strategy comparison.

Variants (same 10 frozen papers, same source text, same backend):
  A free_text   — prose summary of the four aspects, no structure required
  B schema      — strict JSON with four fields, no supporting spans
  C schema_span — JSON fields plus verbatim supporting spans (production design)

Metrics per variant: format-validity rate, field-completeness rate,
verbatim-traceability rate, and unsupported-claim rate (LLM-as-judge,
disclosed as automated judgment, not human labels).
"""
from __future__ import annotations

import csv
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _common import (TOPIC, call_llm, extract_json, judge_support, load_json,
                     source_text, topic1_artifacts, verbatim_sentence_rate, write_json)

EXP_DIR = Path(__file__).resolve().parent
FIELDS = ["research_question", "method", "main_findings", "limitations"]
ASPECT_HINTS = {
    "research_question": ["question", "aim", "purpose", "objective", "investigate", "whether", "how "],
    "method": ["method", "approach", "model", "framework", "simulation", "interview", "case stud", "survey"],
    "main_findings": ["find", "result", "show", "demonstrat", "improve", "increase", "reduce", "outcome"],
    "limitations": ["limitation", "limit", "future research", "drawback", "challenge", "constraint"],
}
SAMPLE_SIZE = 10

PROMPTS = {
    "A_free_text": (
        "You are extracting study facts for a literature review on "
        f"'{TOPIC}'. From the SOURCE text, write a concise prose summary (120-200 words) "
        "covering: the research question, the method, the main findings, and the limitations. "
        "Do not invent anything that is not stated in the SOURCE."
    ),
    "B_schema": (
        "You are extracting study facts for a literature review. Read the SOURCE and return "
        "JSON only with exactly these string fields: research_question, method, main_findings, "
        "limitations. Use an empty string for anything the SOURCE does not state. Never invent content."
    ),
    "C_schema_span": (
        "You are extracting study facts for a literature review. Read the SOURCE and return JSON only: "
        '{"research_question": str, "method": str, "main_findings": str, "limitations": str, '
        '"supporting_spans": [{"field": one of the four field names, "text": "a sentence copied VERBATIM '
        'from the SOURCE"}]}. Every field except limitations must have at least one verbatim span. '
        "Use an empty string for anything the SOURCE does not state. Never invent content."
    ),
}


def aspect_coverage(text: str) -> dict:
    low = text.lower()
    return {k: any(h in low for h in hints) for k, hints in ASPECT_HINTS.items()}


def run_variant(variant: str, paper_id: str, src: str) -> dict:
    raw = call_llm(PROMPTS[variant], f"SOURCE:\n{src}", max_tokens=1200)
    out = {"paper_id": paper_id, "raw": raw}
    if variant == "A_free_text":
        cov = aspect_coverage(raw)
        out.update(
            format_valid=all(cov.values()),
            fields={k: (raw if v else "") for k, v in cov.items()},
            fields_complete=sum(cov.values()),
            verbatim_rate=verbatim_sentence_rate(raw, src),
            claims=[s.strip() for s in re.split(r"(?<=[.!?])\s+", raw) if len(s.strip()) >= 60][:3],
        )
        return out
    parsed = extract_json(raw)
    if not isinstance(parsed, dict):
        out.update(format_valid=False, fields={}, fields_complete=0, verbatim_rate=0.0, claims=[], parse_error=True)
        return out
    fields = {k: str(parsed.get(k, "") or "") for k in FIELDS}
    spans = parsed.get("supporting_spans", []) if variant == "C_schema_span" else []
    span_hits, span_total = 0, 0
    for span in spans if isinstance(spans, list) else []:
        if isinstance(span, dict) and span.get("text"):
            span_total += 1
            if verbatim_sentence_rate(str(span["text"]), src, min_len=20) > 0:
                span_hits += 1
    out.update(
        format_valid=True,
        fields=fields,
        fields_complete=sum(1 for v in fields.values() if v.strip()),
        verbatim_rate=(span_hits / span_total) if variant == "C_schema_span" and span_total else (
            verbatim_sentence_rate(" ".join(v for v in fields.values() if v), src) if variant == "B_schema" else 0.0),
        span_total=span_total,
        claims=[fields["research_question"], fields["main_findings"]],
    )
    return out


def main() -> None:
    art = topic1_artifacts()
    cards = [c for c in art["cards"] if art["fulltext"].get(c["paper_id"], {}).get("evidence_source") != "unavailable"]
    cards.sort(key=lambda c: c["paper_id"])
    sample = cards[:SAMPLE_SIZE]
    write_json(EXP_DIR / "experiment_config.json", {
        "experiment": "exp3_extraction", "topic": TOPIC, "sample_size": len(sample),
        "sample_paper_ids": [c["paper_id"] for c in sample],
        "variants": list(PROMPTS), "backend": "deepseek (project .env)",
        "inputs": "frozen fulltext_records.json of run 20260808_151231 (abstract/fulltext as recorded)",
        "judge": "DeepSeek LLM-as-judge for claim support; automated, not human labels",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    })

    rows, judge_log = [], {}
    for variant in PROMPTS:
        for card in sample:
            pid = card["paper_id"]
            src = source_text(art["fulltext"][pid])
            try:
                res = run_variant(variant, pid, src)
            except Exception as error:  # one paper must not kill the experiment
                res = {"paper_id": pid, "format_valid": False, "fields_complete": 0,
                       "verbatim_rate": 0.0, "claims": [], "error": str(error)[:200]}
            unsupported, judged = 0, 0
            for claim in res.get("claims", []):
                if not claim or len(claim) < 15:
                    continue
                verdict = judge_support(claim, src)
                judged += 1
                if verdict["supported"] is False:
                    unsupported += 1
                judge_log[f"{variant}|{pid}|{judged}"] = {"claim": claim[:300], **verdict}
            rows.append({
                "variant": variant, "paper_id": pid,
                "format_valid": int(res.get("format_valid", False)),
                "fields_complete": res.get("fields_complete", 0),
                "verbatim_rate": round(res.get("verbatim_rate", 0.0), 3),
                "claims_judged": judged, "claims_unsupported": unsupported,
                "error": res.get("error", ""),
            })
            write_json(EXP_DIR / "raw_outputs" / variant / f"{pid.replace('/', '_')}.json", res)
            print(f"{variant} {pid}: valid={rows[-1]['format_valid']} fields={rows[-1]['fields_complete']} "
                  f"verb={rows[-1]['verbatim_rate']} unsup={unsupported}/{judged}", flush=True)

    write_json(EXP_DIR / "raw_outputs" / "judge_log.json", judge_log)
    with open(EXP_DIR / "metrics.csv", "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print("done:", len(rows), "rows")


if __name__ == "__main__":
    main()
