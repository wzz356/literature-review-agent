"""Generic topic intake for the Personnel-B end-to-end workflow.

The retained Phase 1 handoff remains a reproducible historical experiment.
This module is the separate boundary for *new* topics: it produces an
auditable set of query records and paper records that use the same Phase 2
schemas as the frozen handoff.  It deliberately has no dependency on an LLM;
an optional LLM query generator can be injected by the CLI.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

import httpx

from .data import deduplicate_papers, normalise_doi
from .retrieval import OPENALEX_URL, _openalex_params, reconstruct_abstract
from .schemas import FullTextRecord, PaperRecord, ScreeningReassessment


SEMANTIC_SCHOLAR_SEARCH_URL = "https://api.semanticscholar.org/graph/v1/paper/search"
SEMANTIC_SCHOLAR_FIELDS = "paperId,title,authors,year,abstract,venue,citationCount,externalIds,url,openAccessPdf"
_WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9-]{2,}|[\u4e00-\u9fff]{2,}")
_STOP_WORDS = {
    "about", "across", "analysis", "and", "are", "based", "between", "for", "from", "into", "its",
    "literature", "of", "on", "or", "research", "review", "study", "the", "their", "this", "using", "with",
    "影响", "分析", "发展", "研究", "综述", "及其", "相关", "中的", "以及", "方法",
}


def _topic_terms(topic: str) -> list[str]:
    return [term.lower() for term in _WORD_RE.findall(topic) if term.lower() not in _STOP_WORDS]


def generate_initial_queries(topic: str, maximum: int = 7) -> list[dict]:
    """Create transparent, facet-diverse fallback queries for any topic.

    They are intentionally usable when no cloud key or local model is
    available.  In normal automatic mode the CLI asks the configured local
    model for a more domain-specific replacement, then validates it against
    this same lightweight record contract.
    """

    topic = " ".join(topic.split())
    if not topic:
        raise ValueError("A non-empty research topic is required.")
    suffixes = [
        ("broad", "core concept", "core concepts and terminology"),
        ("focused", "mechanisms", "mechanisms determinants pathways"),
        ("focused", "methods", "empirical study model methodology"),
        ("focused", "outcomes", "outcomes effects performance impact"),
        ("targeted", "contexts", "contexts applications case study"),
        ("targeted", "governance and limits", "governance policy ethics limitations"),
        ("targeted", "recent work", "2023 2024 2025"),
    ]
    queries = []
    for number, (query_type, facet, expansion) in enumerate(suffixes[:maximum], start=1):
        query = topic if number == 1 else f"{topic} {expansion}"
        queries.append({
            "query_id": f"IQ{number:02d}",
            "query": query,
            "query_type": query_type,
            "facet": facet,
            "purpose": f"Retrieve literature on the {facet} facet of the stated topic.",
            "generator": "deterministic_fallback",
        })
    return queries


def _openalex_record(work: dict, query_id: str) -> PaperRecord | None:
    title = (work.get("display_name") or work.get("title") or "").strip()
    work_id = str(work.get("id") or "").strip().lower()
    doi = normalise_doi(work.get("doi"))
    if not title or not (doi or work_id):
        return None
    location = work.get("best_oa_location") or work.get("primary_location") or {}
    authors = [
        ((authorship.get("author") or {}).get("display_name") or "").strip()
        for authorship in work.get("authorships") or []
    ]
    return PaperRecord(
        paper_id=doi or work_id,
        title=title,
        authors=[name for name in authors if name],
        year=work.get("publication_year"),
        abstract=reconstruct_abstract(work.get("abstract_inverted_index")),
        venue=((work.get("primary_location") or {}).get("source") or {}).get("display_name"),
        doi=doi,
        url=location.get("landing_page_url") or work.get("doi") or work_id,
        source="openalex",
        evidence_available="title_and_abstract" if work.get("abstract_inverted_index") else "title_only",
        matched_queries=[query_id],
        retrieval_stages=["initial"],
        raw={
            "citation_count": work.get("cited_by_count"),
            "oa_pdf_url": location.get("pdf_url"),
            "source_ids": {"openalex": work_id},
        },
    )


def _semantic_record(item: dict, query_id: str) -> PaperRecord | None:
    title = (item.get("title") or "").strip()
    paper_id = str(item.get("paperId") or "").strip().lower()
    doi = normalise_doi((item.get("externalIds") or {}).get("DOI"))
    if not title or not (doi or paper_id):
        return None
    authors = [str(author.get("name") or "").strip() for author in item.get("authors") or []]
    oa_pdf = (item.get("openAccessPdf") or {}).get("url")
    return PaperRecord(
        paper_id=doi or paper_id,
        title=title,
        authors=[name for name in authors if name],
        year=item.get("year"),
        abstract=item.get("abstract") or None,
        venue=item.get("venue") or None,
        doi=doi,
        url=item.get("url") or (f"https://www.semanticscholar.org/paper/{paper_id}" if paper_id else None),
        source="semantic_scholar",
        evidence_available="title_and_abstract" if item.get("abstract") else "title_only",
        matched_queries=[query_id],
        retrieval_stages=["initial"],
        raw={
            "citation_count": item.get("citationCount"),
            "oa_pdf_url": oa_pdf,
            "source_ids": {"semantic_scholar": paper_id},
        },
    )


def _merge_provenance(papers: Iterable[PaperRecord]) -> list[PaperRecord]:
    """Deduplicate while preserving query and source provenance from both APIs."""

    merged: dict[str, PaperRecord] = {}
    title_index: dict[str, str] = {}
    for paper in papers:
        title_key = re.sub(r"\W+", "", paper.title.lower())
        key = f"doi:{paper.doi}" if paper.doi else f"id:{paper.paper_id}"
        key = title_index.get(title_key, key)
        previous = merged.get(key)
        if previous is None:
            merged[key] = paper
            title_index[title_key] = key
            continue
        preferred = paper if len(paper.abstract or "") > len(previous.abstract or "") else previous
        sources = dict(previous.raw.get("source_ids") or {})
        sources.update(paper.raw.get("source_ids") or {})
        citation_values = [value for value in (previous.raw.get("citation_count"), paper.raw.get("citation_count")) if isinstance(value, int)]
        raw = {**previous.raw, **paper.raw, "source_ids": sources}
        if citation_values:
            raw["citation_count"] = max(citation_values)
        merged[key] = preferred.model_copy(update={
            "matched_queries": sorted(set(previous.matched_queries + paper.matched_queries)),
            "retrieval_stages": sorted(set(previous.retrieval_stages + paper.retrieval_stages)),
            "raw": raw,
        })
    return deduplicate_papers(merged.values())


def retrieve_initial_candidates(topic: str, queries: list[dict], per_query: int = 10, maximum: int = 36) -> list[PaperRecord]:
    """Retrieve and normalise a bounded, dual-source candidate pool.

    OpenAlex is queried for every query; Semantic Scholar is queried for the
    first half of the diversified query set.  A failure of either source is
    recorded on the callable and does not discard results from the other.
    """

    del topic  # Topic provenance is held in the query records and run state.
    records: list[PaperRecord] = []
    errors: list[dict] = []
    source_counts = {"openalex": 0, "semantic_scholar": 0}
    with httpx.Client(timeout=30.0, trust_env=False, headers={"User-Agent": "literature-review-agent/phase2"}) as client:
        for index, query in enumerate(queries):
            query_id = str(query.get("query_id") or f"IQ{index + 1:02d}")
            query_text = str(query.get("query") or "").strip()
            if not query_text:
                continue
            try:
                response = client.get(OPENALEX_URL, params=_openalex_params(search=query_text, **{"per-page": per_query}))
                response.raise_for_status()
                source_records = [_openalex_record(item, query_id) for item in response.json().get("results", [])]
                usable = [item for item in source_records if item is not None]
                records.extend(usable)
                source_counts["openalex"] += len(usable)
            except (httpx.HTTPError, ValueError) as error:
                errors.append({"source": "openalex", "query_id": query_id, "query": query_text, "message": str(error)})
            if index >= max(1, len(queries) // 2):
                continue
            try:
                response = client.get(SEMANTIC_SCHOLAR_SEARCH_URL, params={"query": query_text, "limit": per_query, "fields": SEMANTIC_SCHOLAR_FIELDS})
                response.raise_for_status()
                source_records = [_semantic_record(item, query_id) for item in response.json().get("data", [])]
                usable = [item for item in source_records if item is not None]
                records.extend(usable)
                source_counts["semantic_scholar"] += len(usable)
            except (httpx.HTTPError, ValueError) as error:
                errors.append({"source": "semantic_scholar", "query_id": query_id, "query": query_text, "message": str(error)})
    merged = _merge_provenance(records)
    ranked = sorted(
        merged,
        key=lambda paper: (
            bool(paper.abstract),
            paper.raw.get("citation_count") if isinstance(paper.raw.get("citation_count"), int) else -1,
            paper.year or 0,
            paper.title.lower(),
        ),
        reverse=True,
    )[:maximum]
    retrieve_initial_candidates.last_errors = errors
    retrieve_initial_candidates.last_statistics = {
        "query_count": len(queries), "raw_source_counts": source_counts,
        "deduplicated_candidate_count": len(merged), "returned_candidate_count": len(ranked),
    }
    return ranked


retrieve_initial_candidates.last_errors: list[dict] = []
retrieve_initial_candidates.last_statistics: dict = {}


def make_rule_based_rescreener(topic: str):
    """Return a no-key fallback screener for new-topic smoke tests.

    This is not presented as a substitute for the local semantic screener.  It
    makes the generic pipeline runnable if Ollama is temporarily unavailable,
    and records its mode explicitly in every assessment.
    """

    terms = _topic_terms(topic)

    def rescreen(paper: PaperRecord, document: FullTextRecord) -> dict:
        text = " ".join([paper.title, paper.abstract or ""]).lower()
        overlap = sum(term in text for term in terms)
        has_abstract = document.evidence_source in {"abstract", "fulltext"}
        direct = 4 if len(terms) and overlap >= max(2, len(terms) // 2) else 3 if overlap else 2 if has_abstract else 1
        scope = 3 if has_abstract and overlap else 2 if has_abstract else 0
        usefulness = 3 if has_abstract and len(paper.abstract or "") >= 250 else 2 if has_abstract else 0
        total = direct + scope + usefulness
        decision = "Include" if total >= 7 and direct >= 3 else "Borderline" if total >= 5 else "Exclude"
        return ScreeningReassessment(
            paper_id=paper.paper_id,
            direct_topic_relevance=direct,
            scope_match=scope,
            review_usefulness=usefulness,
            total_score=total,
            decision=decision,
            reason="Rule-based fallback scored lexical topic overlap and usable abstract evidence; semantic screening was unavailable.",
            evidence_source=document.evidence_source,
            assessment_mode="callback",
        ).model_dump(mode="json")

    return rescreen
