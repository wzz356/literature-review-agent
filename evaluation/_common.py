"""Shared helpers for the M4 design-decision experiments (evaluation/).

All experiments reuse the frozen artifacts of the two formal runs; no new
retrieval happens here except experiment 1 (query generation). LLM calls go
through the project's configured backend (DeepSeek), reusing src/phase2/llm.py
so provider handling stays identical to production runs.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.phase2.llm import _response_text  # noqa: E402  (project-internal reuse)

TOPIC1_DIR = ROOT / "outputs" / "runs" / "20260808_151231_digital-twin-applications-in-supply-chain-resili"
TOPIC = "digital twin applications in supply chain resilience"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def topic1_artifacts() -> dict:
    return {
        "fulltext": {r["paper_id"]: r for r in load_json(TOPIC1_DIR / "fulltext_records.json")},
        "cards": load_json(TOPIC1_DIR / "evidence_cards.json"),
        "themes": load_json(TOPIC1_DIR / "themes.json"),
        "synthesis": load_json(TOPIC1_DIR / "theme_synthesis.json"),
        "selected": load_json(TOPIC1_DIR / "phase2_run_state.json")["selected_papers"],
    }


def source_text(record: dict, max_chars: int = 6000) -> str:
    """Concatenate the paper's available evidence text (abstract/PDF chunks)."""
    parts = [c.get("text", "") for c in record.get("chunks", []) if c.get("text")]
    return "\n".join(parts)[:max_chars]


def call_llm(instructions: str, input_text: str, max_tokens: int = 1800) -> str:
    try:
        return _response_text(instructions, input_text, schema=None, max_tokens=max_tokens)
    except RuntimeError as error:
        # Reasoning models can exhaust the visible-token budget on the hidden
        # chain; retry once with a doubled budget before giving up.
        if "no message content" not in str(error):
            raise
        return _response_text(instructions, input_text, schema=None, max_tokens=max_tokens * 2)


def extract_json(text: str):
    """Best-effort JSON object/array extraction from a model response."""
    cleaned = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass
    for opener, closer in (("{", "}"), ("[", "]")):
        start, end = cleaned.find(opener), cleaned.rfind(closer)
        if start != -1 and end > start:
            try:
                return json.loads(cleaned[start : end + 1])
            except json.JSONDecodeError:
                continue
    return None


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w ]", " ", text.lower())).strip()


def verbatim_sentence_rate(text: str, source: str, min_len: int = 40) -> float:
    """Fraction of substantive sentences appearing verbatim in the source."""
    norm_source = normalize(source)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) >= min_len]
    if not sentences:
        return 0.0
    hits = sum(1 for s in sentences if normalize(s) in norm_source)
    return hits / len(sentences)


def judge_support(claim: str, source: str) -> dict:
    """LLM-as-judge: is the claim supported by the supplied source text?

    Disclosed in the report as an automated judge (DeepSeek), not a human label.
    """
    raw = call_llm(
        "You are a strict fact-checker for literature-review extraction. "
        "Decide whether the CLAIM is explicitly supported by the SOURCE text. "
        'Answer with JSON only: {"supported": true/false, "reason": "<=30 words"}.',
        f"SOURCE:\n{source[:4000]}\n\nCLAIM:\n{claim}",
        max_tokens=300,
    )
    parsed = extract_json(raw)
    if isinstance(parsed, dict) and "supported" in parsed:
        return {"supported": bool(parsed["supported"]), "reason": str(parsed.get("reason", ""))}
    return {"supported": None, "reason": "judge_parse_failure", "raw": raw[:200]}


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
