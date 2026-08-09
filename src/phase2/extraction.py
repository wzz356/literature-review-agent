"""Grounded evidence-card extraction with an offline-safe extractive baseline."""

from __future__ import annotations

import re
from collections import defaultdict

from .schemas import DocumentChunk, EvidenceCard, FullTextRecord, PaperRecord, SupportingSpan


FIELD_PATTERNS = {
    "research_question": re.compile(r"\b(aims?|objective|purpose|research question|this study (?:examines|investigates|explores|analy[sz]es)|we (?:examine|investigate|explore))\b", re.I),
    "method": re.compile(r"\b(method|methodology|model|experiment|survey|interview|case study|simulation|regression|grounded theory|system dynamics|deep learning)\b", re.I),
    "data_or_sample": re.compile(r"\b(data|sample|participants?|observations?|dataset|interviews?|surveyed|collected)\b", re.I),
    "main_finding": re.compile(r"\b(find|finding|results? (?:show|indicate|suggest|reveal)|we show|demonstrat|conclude|impact|effect|propos(?:e|es|ed)|develop(?:s|ed)?|improv(?:e|es|ed)|achiev(?:e|es|ed))\b", re.I),
    "limitation": re.compile(r"\b(limitations?|future research|restricted|constraint|caution|generaliz)\b", re.I),
}
SECTION_PRIORITY = {
    "research_question": ("introduction", "abstract", "unknown"),
    "method": ("method", "abstract", "unknown"),
    "data_or_sample": ("method", "results", "abstract", "unknown"),
    "main_finding": ("results", "discussion", "conclusion", "abstract", "unknown"),
    "limitation": ("limitations", "discussion", "conclusion", "abstract", "unknown"),
}


def sentence_split(text: str) -> list[str]:
    return [item.strip() for item in re.split(r"(?<=[.!?])\s+|\n+", text) if len(item.strip()) >= 20]


def select_spans(chunks: list[DocumentChunk], field: str, limit: int = 1) -> list[SupportingSpan]:
    """Select verbatim sentences; it never manufactures a missing field."""

    selected: list[SupportingSpan] = []
    ordered = sorted(
        chunks,
        key=lambda chunk: (SECTION_PRIORITY[field].index(chunk.section) if chunk.section in SECTION_PRIORITY[field] else 99, chunk.chunk_id),
    )
    for chunk in ordered:
        for sentence in sentence_split(chunk.text):
            if FIELD_PATTERNS[field].search(sentence):
                selected.append(SupportingSpan(
                    field=field, text=sentence, section=chunk.section,
                    page_start=chunk.page_start, page_end=chunk.page_end, chunk_id=chunk.chunk_id,
                ))
                if len(selected) >= limit:
                    return selected
    if selected:
        return selected
    # Abstracts often express the contribution without using a result verb.
    # Keep the last substantive source sentence as an explicitly grounded,
    # low-interpretation finding rather than leaving a card with no evidence.
    if field == "main_finding":
        for chunk in ordered:
            sentences = sentence_split(chunk.text)
            if sentences:
                sentence = sentences[-1]
                return [SupportingSpan(
                    field=field, text=sentence, section=chunk.section,
                    page_start=chunk.page_start, page_end=chunk.page_end, chunk_id=chunk.chunk_id,
                )]
    return selected


def extract_evidence_card(paper: PaperRecord, document: FullTextRecord) -> EvidenceCard:
    """Create a traceable evidence card from supplied chunks.

    The baseline is intentionally extractive.  An unavailable method or
    limitation stays in ``missing_fields`` instead of becoming an LLM guess.
    """

    if document.evidence_source == "unavailable":
        return EvidenceCard(
            paper_id=paper.paper_id,
            title=paper.title,
            evidence_source="unavailable",
            supporting_spans=[SupportingSpan(field="topic_relation", text=paper.title, section="metadata")],
            topic_relation=f"Title scope: {paper.title}",
            missing_fields=["research_question", "method", "data_or_sample", "main_findings", "limitations"],
            confidence="low",
        )

    by_field = {field: select_spans(document.chunks, field, limit=3 if field == "main_finding" else 1) for field in FIELD_PATTERNS}
    spans = [span for values in by_field.values() for span in values]
    spans.append(SupportingSpan(field="topic_relation", text=paper.title, section="metadata"))
    findings = [span.text for span in by_field["main_finding"]]
    missing = []
    values = {
        "research_question": by_field["research_question"],
        "method": by_field["method"],
        "data_or_sample": by_field["data_or_sample"],
        "main_findings": findings,
        "limitations": by_field["limitation"],
    }
    for name, value in values.items():
        if not value:
            missing.append(name)
    present = len(values) - len(missing)
    confidence = "high" if document.evidence_source == "fulltext" and present >= 4 else "medium" if present >= 3 else "low"
    return EvidenceCard(
        paper_id=paper.paper_id,
        title=paper.title,
        research_question=by_field["research_question"][0].text if by_field["research_question"] else None,
        method=by_field["method"][0].text if by_field["method"] else None,
        data_or_sample=by_field["data_or_sample"][0].text if by_field["data_or_sample"] else None,
        main_findings=findings,
        limitations=[span.text for span in by_field["limitation"]],
        topic_relation=f"Title scope: {paper.title}",
        evidence_source=document.evidence_source,
        supporting_spans=spans,
        missing_fields=missing,
        confidence=confidence,
    )


def merge_partial_extractions(cards: list[EvidenceCard]) -> EvidenceCard:
    """Deduplicate spans and lower confidence when partial outputs conflict."""

    if not cards:
        raise ValueError("At least one partial EvidenceCard is required.")
    first = cards[0]
    if any(card.paper_id != first.paper_id for card in cards):
        raise ValueError("Can only merge cards for one paper.")
    spans: dict[tuple[str, str], SupportingSpan] = {}
    text_values: dict[str, set[str]] = defaultdict(set)
    findings: list[str] = []
    limitations: list[str] = []
    sources = {card.evidence_source for card in cards}
    for card in cards:
        for span in card.supporting_spans:
            spans[(span.field, span.text)] = span
        for field in ("research_question", "method", "data_or_sample", "topic_relation"):
            value = getattr(card, field)
            if value:
                text_values[field].add(value)
        findings.extend(card.main_findings)
        limitations.extend(card.limitations)
    conflicts = [field for field, values in text_values.items() if len(values) > 1]
    merged_values = {field: next(iter(values), None) for field, values in text_values.items()}
    finding_values = list(dict.fromkeys(findings))
    limitation_values = list(dict.fromkeys(limitations))
    missing = [field for field in ("research_question", "method", "data_or_sample", "main_findings", "limitations") if not (merged_values.get(field) if field != "main_findings" else finding_values)]
    if conflicts:
        missing.append(f"conflicting_partial_fields:{','.join(conflicts)}")
    source = "fulltext" if "fulltext" in sources else "abstract" if "abstract" in sources else "unavailable"
    confidence = "low" if conflicts or source == "unavailable" else "medium"
    return EvidenceCard(
        paper_id=first.paper_id, title=first.title,
        research_question=merged_values.get("research_question"), method=merged_values.get("method"),
        data_or_sample=merged_values.get("data_or_sample"), main_findings=finding_values,
        limitations=limitation_values, topic_relation=merged_values.get("topic_relation"),
        evidence_source=source, supporting_spans=list(spans.values()), missing_fields=missing,
        confidence=confidence,
    )
