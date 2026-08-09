"""Optional OpenAI or local Ollama adapters bounded by the Phase 2 schemas.

They are not used by the offline baseline.  When configured, every LLM output
is still validated and its supporting spans are checked against supplied text.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import httpx
from dotenv import load_dotenv
from openai import OpenAI

from .schemas import EvidenceCard, FullTextRecord, PaperRecord, ReviewOutline, ScreeningReassessment, ThemeAssignment, ThemeDefinition, ThemeSynthesis


PROMPT_DIR = Path("prompts")
DEFAULT_OPENAI_MODEL = "gpt-5.6-luna"
DEFAULT_OLLAMA_MODEL = "qwen3:4b"
DEFAULT_DEEPSEEK_MODEL = "deepseek-v4-pro"


@dataclass(frozen=True)
class LLMSettings:
    """Runtime settings for the optional semantic-analysis backend."""

    provider: str
    model: str
    ollama_base_url: str | None = None
    deepseek_base_url: str | None = None


def _settings() -> LLMSettings:
    """Load backend settings late, so project-root .env values are honoured."""

    load_dotenv()
    provider = os.getenv("PHASE2_LLM_PROVIDER", "openai").strip().lower()
    if provider == "openai":
        if not os.getenv("OPENAI_API_KEY"):
            raise RuntimeError(
                "Missing OPENAI_API_KEY. Configure it in .env, or set "
                "PHASE2_LLM_PROVIDER=ollama for a local no-API-key backend."
            )
        return LLMSettings(provider="openai", model=os.getenv("PHASE2_OPENAI_MODEL", DEFAULT_OPENAI_MODEL))
    if provider == "ollama":
        return LLMSettings(
            provider="ollama",
            model=os.getenv("PHASE2_OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL),
            ollama_base_url=os.getenv("PHASE2_OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/"),
        )
    if provider == "deepseek":
        if not os.getenv("DEEPSEEK_API_KEY"):
            raise RuntimeError(
                "Missing DEEPSEEK_API_KEY. Configure it in .env, or set "
                "PHASE2_LLM_PROVIDER=ollama for a local no-API-key backend."
            )
        return LLMSettings(
            provider="deepseek",
            model=os.getenv("PHASE2_DEEPSEEK_MODEL", DEFAULT_DEEPSEEK_MODEL),
            deepseek_base_url=os.getenv("PHASE2_DEEPSEEK_BASE_URL", "https://api.deepseek.com").rstrip("/"),
        )
    raise RuntimeError("Unsupported PHASE2_LLM_PROVIDER. Use 'openai', 'ollama', or 'deepseek'.")


def _client() -> OpenAI:
    return OpenAI(timeout=120.0, max_retries=0)


def _ollama_response_text(
    settings: LLMSettings, instructions: str, input_text: str, schema: dict | None = None, max_tokens: int = 1800,
) -> str:
    """Call a local Ollama server without sending document evidence off-device."""

    user_content = input_text
    payload: dict = {
        "model": settings.model,
        "messages": [{"role": "system", "content": instructions}, {"role": "user", "content": user_content}],
        "stream": False,
        # Qwen's reasoning mode can emit a very long hidden chain before the
        # answer. Phase 2 needs concise, auditable extractions instead.
        "think": False,
        "options": {"temperature": 0, "num_predict": max_tokens},
    }
    if schema is not None:
        # Ollama enforces this schema locally; spelling it out also helps smaller
        # local models stay faithful to the requested response shape.
        payload["format"] = schema
        payload["messages"][1]["content"] += "\n\nReturn only JSON that conforms to this schema:\n" + json.dumps(schema, ensure_ascii=False)
    try:
        # Explicitly bypass system proxy variables: 127.0.0.1 must remain local
        # so paper evidence is never routed through a configured HTTP proxy.
        with httpx.Client(timeout=120.0, trust_env=False) as client:
            response = client.post(f"{settings.ollama_base_url}/api/chat", json=payload)
            response.raise_for_status()
    except httpx.HTTPError as error:
        raise RuntimeError(
            "Unable to reach the local Ollama server. Install/start Ollama and run "
            f"`ollama pull {settings.model}` before retrying. ({error})"
        ) from error
    content = response.json().get("message", {}).get("content")
    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("Ollama returned no message content.")
    return content.strip()


def _deepseek_response_text(
    settings: LLMSettings, instructions: str, input_text: str, schema: dict | None = None, max_tokens: int = 1800,
) -> str:
    """Call the DeepSeek chat-completions API (OpenAI-compatible, no Responses API)."""

    user_content = input_text
    request: dict = {
        "model": settings.model,
        "messages": [{"role": "system", "content": instructions}, {"role": "user", "content": user_content}],
        "temperature": 0,
        # DeepSeek reasoning models count hidden reasoning tokens against
        # max_tokens; a bare content budget can be exhausted before any
        # visible answer is produced, so leave ample headroom.
        "max_tokens": min(8000, max(max_tokens * 4, 4000)),
    }
    if schema is not None:
        # DeepSeek enforces JSON-object output; spelling the schema out in the
        # prompt keeps the fields faithful to the requested shape.
        request["response_format"] = {"type": "json_object"}
        request["messages"][1]["content"] += "\n\nReturn only JSON that conforms to this schema:\n" + json.dumps(schema, ensure_ascii=False)
    try:
        client = OpenAI(
            api_key=os.environ["DEEPSEEK_API_KEY"], base_url=settings.deepseek_base_url,
            timeout=300.0, max_retries=0,
        )
        content = client.chat.completions.create(**request).choices[0].message.content
    except Exception as error:
        raise RuntimeError(
            "Unable to reach the DeepSeek API. Check DEEPSEEK_API_KEY and "
            f"PHASE2_DEEPSEEK_BASE_URL before retrying. ({error})"
        ) from error
    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("DeepSeek returned no message content.")
    return content.strip()


def _response_text(instructions: str, input_text: str, schema: dict | None = None, max_tokens: int = 1800) -> str:
    """Generate text through the selected OpenAI or local Ollama backend."""

    settings = _settings()
    if settings.provider == "ollama":
        return _ollama_response_text(settings, instructions, input_text, schema, max_tokens)
    if settings.provider == "deepseek":
        return _deepseek_response_text(settings, instructions, input_text, schema, max_tokens)
    request: dict = {
        "model": settings.model,
        "reasoning": {"effort": "medium"},
        "instructions": instructions,
        "input": input_text,
    }
    if schema is not None:
        request["text"] = {"format": {"type": "json_schema", "name": "phase2_structured_output", "strict": True, "schema": schema}}
    return _client().responses.create(**request).output_text


def _prompt(name: str) -> str:
    path = PROMPT_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"Missing prompt: {path}")
    return path.read_text(encoding="utf-8")


def _document_payload(paper: PaperRecord, document: FullTextRecord) -> dict:
    # Keep a request bounded while retaining page/section provenance.
    chunks = [chunk.model_dump(mode="json") for chunk in document.chunks[:30]]
    return {"paper": paper.model_dump(mode="json"), "evidence_source": document.evidence_source, "chunks": chunks}


def make_llm_evidence_extractor() -> Callable[[PaperRecord, FullTextRecord], EvidenceCard]:
    """Return a structured extractor with post-response grounding checks."""

    def extract(paper: PaperRecord, document: FullTextRecord) -> EvidenceCard:
        output_text = _response_text(
            _prompt("evidence_card_extraction_v1.md"),
            json.dumps(_document_payload(paper, document), ensure_ascii=False),
            EvidenceCard.model_json_schema(),
            max_tokens=1800,
        )
        card = EvidenceCard.model_validate(json.loads(output_text))
        if card.paper_id != paper.paper_id:
            raise ValueError("LLM EvidenceCard paper_id does not match the supplied paper.")
        allowed_text = {chunk.text for chunk in document.chunks}
        allowed_text.add(paper.title)
        for span in card.supporting_spans:
            if span.text not in allowed_text and not any(span.text in text for text in allowed_text):
                raise ValueError(f"Supporting span for {span.field} is not present in the supplied evidence.")
        return card.model_copy(update={"extraction_mode": "llm_structured", "evidence_source": document.evidence_source})
    return extract


def screening_decision(total_score: int, direct_relevance: int, evidence_source: str) -> str:
    if total_score <= 4 or direct_relevance <= 1:
        return "Exclude"
    if evidence_source == "title_only":
        return "Borderline"
    if 5 <= total_score <= 6 or (total_score >= 7 and direct_relevance == 2):
        return "Borderline"
    return "Include" if total_score >= 7 and direct_relevance >= 3 else "Borderline"


def make_evidence_aware_rescreener(topic: str, prompt_name: str = "screening_v2.md") -> Callable[[PaperRecord, FullTextRecord], dict]:
    """Create a V2 re-screener for priority and supplemental papers.

    Python, rather than the model, applies the retained V1 decision threshold.
    """

    schema = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "direct_topic_relevance": {"type": "integer", "minimum": 0, "maximum": 4},
            "scope_match": {"type": "integer", "minimum": 0, "maximum": 3},
            "review_usefulness": {"type": "integer", "minimum": 0, "maximum": 3},
            "reason": {"type": "string", "minLength": 1},
        },
        "required": ["direct_topic_relevance", "scope_match", "review_usefulness", "reason"],
    }

    def rescreen(paper: PaperRecord, document: FullTextRecord) -> dict:
        if document.evidence_source == "unavailable":
            return ScreeningReassessment(
                paper_id=paper.paper_id, decision="Borderline", reason="No usable abstract or full-text evidence is available.",
                evidence_source="unavailable", assessment_mode="llm_v2",
            ).model_dump(mode="json")
        output_text = _response_text(
            _prompt(prompt_name),
            json.dumps({"research_topic": topic, **_document_payload(paper, document)}, ensure_ascii=False),
            schema,
            max_tokens=600,
        )
        result = json.loads(output_text)
        total = result["direct_topic_relevance"] + result["scope_match"] + result["review_usefulness"]
        evidence = "title_and_abstract" if document.evidence_source in {"abstract", "fulltext"} else "title_only"
        return ScreeningReassessment(
            paper_id=paper.paper_id,
            direct_topic_relevance=result["direct_topic_relevance"],
            scope_match=result["scope_match"],
            review_usefulness=result["review_usefulness"],
            total_score=total,
            decision=screening_decision(total, result["direct_topic_relevance"], evidence),
            reason=result["reason"], evidence_source=document.evidence_source, assessment_mode="llm_v2",
        ).model_dump(mode="json")
    return rescreen


def _topic_coverage(topic: str, paper: PaperRecord) -> float:
    """Estimate whether a new-topic paper covers several essential topic terms.

    This is a guardrail around the semantic scorer, not a replacement for it:
    a generic LLM or adjacent-domain paper must not receive a high relevance
    score merely because it shares one fashionable term with the query.
    """

    terms = re.findall(r"[A-Za-z][A-Za-z0-9-]{2,}|[\u4e00-\u9fff]{2,}", topic.lower())
    stop = {"and", "for", "from", "into", "the", "with", "using", "about", "research", "study", "研究", "关于", "以及"}
    terms = [term for term in terms if term not in stop]
    if not terms:
        return 1.0
    text = " ".join([paper.title, paper.abstract or ""]).lower()
    hits = sum(term in text for term in terms)
    # Retrieval-augmented generation and similar hyphenated technical names
    # commonly appear as an acronym in scholarly metadata.  Add a transparent
    # alias instead of treating the abbreviation as a missing concept.
    words = re.findall(r"[a-z]{3,}", topic.lower())
    if len(words) >= 3:
        acronym = "".join(word[0] for word in words[:3])
        if len(acronym) >= 3 and re.search(rf"\b{re.escape(acronym)}\b", text):
            hits = max(hits, min(len(terms), 3))
    return hits / len(terms)


def _focused_facet_coverage(topic: str, paper: PaperRecord) -> tuple[bool, float | None]:
    """Check the technical head and focal context of ``X for Y`` topics.

    Many focused research questions use this form.  Requiring both sides avoids
    admitting a general foundation-model paper merely because its full text
    mentions the application domain in passing.
    """

    parts = re.split(r"\s+for\s+", topic, maxsplit=1, flags=re.I)
    if len(parts) != 2:
        return True, None
    head_words = re.findall(r"[A-Za-z][A-Za-z0-9-]{2,}", parts[0].lower().replace("-", " "))
    tail_words = re.findall(r"[A-Za-z][A-Za-z0-9-]{2,}", parts[1].lower())
    if not head_words or not tail_words:
        return True, None
    text = " ".join([paper.title, paper.abstract or ""]).lower()
    head_match = all(word in text for word in head_words)
    acronym = "".join(word[0] for word in head_words)
    if len(acronym) >= 3 and re.search(rf"\b{re.escape(acronym)}\b", text):
        head_match = True
    aliases = {
        "medical": ("medical", "clinical", "healthcare", "health care", "biomedical"),
        "question": ("question", "q&a", "q and a", "qa", "query"),
        "answering": ("answering", "answer", "q&a", "q and a", "qa"),
    }
    tail_coverage = sum(any(alias in text for alias in aliases.get(word, (word,))) for word in tail_words) / len(tail_words)
    return head_match, tail_coverage


def make_generic_evidence_rescreener(topic: str) -> Callable[[PaperRecord, FullTextRecord], dict]:
    """Score new-topic candidates with semantic judgement plus coverage gates."""

    semantic_rescreener = make_evidence_aware_rescreener(topic, prompt_name="screening_generic_v3.md")

    def rescreen(paper: PaperRecord, document: FullTextRecord) -> dict:
        raw = semantic_rescreener(paper, document)
        assessment = ScreeningReassessment.model_validate(raw)
        coverage = _topic_coverage(topic, paper)
        core_match, context_coverage = _focused_facet_coverage(topic, paper)
        direct = assessment.direct_topic_relevance or 0
        # A paper missing most explicit topic facets may provide background,
        # but it cannot be a direct Include for a focused review question.
        if coverage < 0.34:
            direct = min(direct, 1)
        elif coverage < 0.50:
            direct = min(direct, 2)
        if not core_match:
            direct = min(direct, 1)
        elif context_coverage is not None and context_coverage < 0.25:
            direct = min(direct, 2)
        total = direct + (assessment.scope_match or 0) + (assessment.review_usefulness or 0)
        evidence = "title_and_abstract" if document.evidence_source in {"abstract", "fulltext"} else "title_only"
        facet_note = "n/a" if context_coverage is None else f"{context_coverage:.0%}"
        reason = (assessment.reason or "") + f" Topic-term coverage guardrail: {coverage:.0%}; core mechanism match: {core_match}; focal-context coverage: {facet_note}."
        return assessment.model_copy(update={
            "direct_topic_relevance": direct,
            "total_score": total,
            "decision": screening_decision(total, direct, evidence),
            "reason": reason,
        }).model_dump(mode="json")

    return rescreen


def make_llm_theme_organizer() -> Callable[[str, list[EvidenceCard]], tuple[list[ThemeDefinition], list[ThemeAssignment]]]:
    """Return one structured, topic-specific theme plan for a set of cards."""

    schema = {
        "type": "object", "additionalProperties": False,
        "properties": {
            "themes": {
                "type": "array", "minItems": 3, "maxItems": 6,
                "items": {
                    "type": "object", "additionalProperties": False,
                    "properties": {
                        "theme_id": {"type": "string"}, "name": {"type": "string"},
                        "description": {"type": "string"}, "inclusion_rule": {"type": "string"},
                        "exclusion_rule": {"type": "string"}, "representative_paper_ids": {"type": "array", "items": {"type": "string"}},
                        "distinction": {"type": "string"},
                    },
                    "required": ["theme_id", "name", "description", "inclusion_rule", "exclusion_rule", "representative_paper_ids", "distinction"],
                },
            },
            "assignments": {
                "type": "array",
                "items": {
                    "type": "object", "additionalProperties": False,
                    "properties": {
                        "paper_id": {"type": "string"}, "primary_theme_id": {"type": "string"},
                        "secondary_theme_ids": {"type": "array", "items": {"type": "string"}},
                        "reason": {"type": "string"}, "confidence": {"type": "string", "enum": ["low", "medium", "high"]},
                    },
                    "required": ["paper_id", "primary_theme_id", "secondary_theme_ids", "reason", "confidence"],
                },
            },
        },
        "required": ["themes", "assignments"],
    }

    def organise(topic: str, cards: list[EvidenceCard]) -> tuple[list[ThemeDefinition], list[ThemeAssignment]]:
        compact_cards = [{
            "paper_id": card.paper_id, "title": card.title, "research_question": card.research_question,
            "method": card.method, "main_findings": card.main_findings, "limitations": card.limitations,
            "evidence_source": card.evidence_source,
        } for card in cards]
        output_text = _response_text(
            _prompt("theme_organisation_v1.md"),
            "Organise the supplied evidence cards now. Return only the JSON object required by the schema.\n"
            + json.dumps({"research_topic": topic, "evidence_cards": compact_cards}, ensure_ascii=False),
            schema, max_tokens=1800,
        )
        payload = json.loads(output_text)
        themes = [ThemeDefinition.model_validate(item) for item in payload["themes"]]
        assignments = [ThemeAssignment.model_validate(item) for item in payload["assignments"]]
        paper_ids = {card.paper_id for card in cards}
        theme_ids = {theme.theme_id for theme in themes}
        if {assignment.paper_id for assignment in assignments} != paper_ids:
            raise ValueError("Theme organiser did not assign every supplied paper exactly once.")
        if len(assignments) != len(paper_ids):
            raise ValueError("Theme organiser returned duplicate paper assignments.")
        for theme in themes:
            if not set(theme.representative_paper_ids).issubset(paper_ids):
                raise ValueError("Theme organiser referenced a paper that was not supplied.")
        for assignment in assignments:
            if assignment.primary_theme_id not in theme_ids or not set(assignment.secondary_theme_ids).issubset(theme_ids):
                raise ValueError("Theme organiser returned an unknown theme ID.")
        return themes, assignments

    return organise


def make_llm_query_generator() -> Callable[[str], list[dict]]:
    """Return a local- or cloud-model academic query planner for new topics.

    The workflow catches backend failures and falls back to transparent
    deterministic queries, so a missing local service never prevents a user
    from obtaining an auditable baseline run.
    """

    schema = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "queries": {
                "type": "array", "minItems": 6, "maxItems": 8,
                "items": {
                    "type": "object", "additionalProperties": False,
                    "properties": {
                        "query_id": {"type": "string"},
                        "query": {"type": "string", "minLength": 3},
                        "query_type": {"type": "string", "enum": ["broad", "focused", "targeted"]},
                        "facet": {"type": "string", "minLength": 1},
                        "purpose": {"type": "string", "minLength": 1},
                    },
                    "required": ["query_id", "query", "query_type", "facet", "purpose"],
                },
            },
        },
        "required": ["queries"],
    }

    def generate(topic: str) -> list[dict]:
        output_text = _response_text(
            _prompt("query_generation_phase2_v1.md"),
            json.dumps({"research_topic": topic}, ensure_ascii=False),
            schema,
            max_tokens=1100,
        )
        payload = json.loads(output_text)
        queries = payload.get("queries") if isinstance(payload, dict) else None
        if not isinstance(queries, list) or not 6 <= len(queries) <= 8:
            raise ValueError("The query planner did not return 6–8 queries.")
        seen = set()
        normalised: list[dict] = []
        for number, item in enumerate(queries, start=1):
            if not isinstance(item, dict):
                raise ValueError("The query planner returned a non-object query.")
            query = str(item.get("query") or "").strip()
            key = " ".join(query.lower().split())
            if len(query) < 3 or key in seen:
                raise ValueError("The query planner returned an empty or duplicate query.")
            seen.add(key)
            normalised.append({
                "query_id": f"IQ{number:02d}",
                "query": query,
                "query_type": str(item.get("query_type") or "focused"),
                "facet": str(item.get("facet") or "unspecified"),
                "purpose": str(item.get("purpose") or "Retrieve a complementary literature facet."),
                "generator": "llm_structured",
            })
        return normalised

    return generate


def make_llm_review_writer() -> Callable[[str, list[PaperRecord], list[EvidenceCard], ReviewOutline, list[ThemeSynthesis]], str]:
    """Return an academic review writer constrained to supplied evidence and IDs."""

    def write(topic: str, papers: list[PaperRecord], cards: list[EvidenceCard], outline: ReviewOutline, synthesis: list[ThemeSynthesis]) -> str:
        paper_ids = {paper.paper_id: f"P{number:03d}" for number, paper in enumerate(sorted(papers, key=lambda item: item.paper_id), start=1)}
        payload = {
            "research_topic": topic,
            "citation_map": paper_ids,
            "outline": outline.model_dump(mode="json"),
            "evidence_cards": [card.model_dump(mode="json") for card in cards],
            "theme_synthesis": [item.model_dump(mode="json") for item in synthesis],
        }
        schema = {
            "type": "object", "additionalProperties": False,
            "properties": {"review_markdown": {"type": "string", "minLength": 400}},
            "required": ["review_markdown"],
        }
        output_text = _response_text(
            _prompt("academic_review_generation_v2.md"),
            "Generate the requested literature-review draft now. Return only the JSON object required by the schema.\n"
            + json.dumps(payload, ensure_ascii=False),
            schema, max_tokens=4200,
        )
        review = json.loads(output_text).get("review_markdown")
        if not isinstance(review, str) or not review.strip():
            raise ValueError("The review model did not return a non-empty review_markdown value.")
        return review.strip() + "\n"
    return write
