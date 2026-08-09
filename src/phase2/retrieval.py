"""Bounded public OpenAlex retrieval and Priority Borderline evidence recovery."""

from __future__ import annotations

import os
import time
import httpx
from dotenv import load_dotenv

from .data import deduplicate_papers, normalise_doi
from .schemas import PaperRecord, SupplementalQuery


OPENALEX_URL = "https://api.openalex.org/works"
SEMANTIC_SCHOLAR_PAPER_URL = "https://api.semanticscholar.org/graph/v1/paper"


def reconstruct_abstract(index: dict | None) -> str | None:
    if not index:
        return None
    positions = [(position, word) for word, values in index.items() for position in values]
    return " ".join(word for _, word in sorted(positions)) or None


def _openalex_params(**parameters: object) -> dict[str, object]:
    """Use a configured key when available, otherwise use the public endpoint."""

    load_dotenv()
    api_key = os.getenv("OPENALEX_API_KEY")
    if api_key:
        parameters["api_key"] = api_key
    return parameters


def recover_priority_metadata(papers: list[PaperRecord], priority_only: bool = True) -> tuple[list[PaperRecord], list[dict]]:
    """Recover OpenAlex abstract/OA-PDF metadata without changing a decision.

    It does not treat a landing page or an unavailable abstract as sufficient
    evidence.  The screen node remains responsible for evidence-aware
    reassessment. With ``priority_only=False`` it also enriches confirmed
    Include records so their OA PDFs can be attempted safely.
    """

    recovered: list[PaperRecord] = []
    audit: list[dict] = []
    with httpx.Client(timeout=30.0) as client:
        for paper in papers:
            is_priority = (paper.decision or "").lower() == "borderline" and (paper.total_score or 0) >= 7 and paper.evidence_available == "title_only"
            if not paper.doi or (priority_only and not is_priority):
                recovered.append(paper)
                continue
            abstract = paper.abstract
            raw = {**paper.raw}
            item_audit = {"paper_id": paper.paper_id, "doi": paper.doi}
            try:
                response = client.get(f"{OPENALEX_URL}/https://doi.org/{paper.doi}", params=_openalex_params())
                response.raise_for_status()
                work = response.json()
                location = work.get("best_oa_location") or {}
                abstract = abstract or reconstruct_abstract(work.get("abstract_inverted_index"))
                if location.get("pdf_url"):
                    raw["oa_pdf_url"] = location["pdf_url"]
                if location.get("landing_page_url"):
                    raw["oa_landing_url"] = location["landing_page_url"]
                item_audit.update({"openalex_lookup_status": "success", "openalex_abstract_recovered": bool(work.get("abstract_inverted_index")), "openalex_pdf_url_available": bool(location.get("pdf_url"))})
            except (httpx.HTTPError, ValueError) as error:
                item_audit.update({"openalex_lookup_status": "failed", "openalex_message": str(error)})
            # Semantic Scholar is used only when OpenAlex/Prior data lacks an
            # abstract. Its PDF URL still goes through type/signature checks.
            if not abstract:
                try:
                    response = client.get(
                        f"{SEMANTIC_SCHOLAR_PAPER_URL}/DOI:{paper.doi}",
                        params={"fields": "abstract,openAccessPdf"},
                    )
                    response.raise_for_status()
                    semantic = response.json()
                    abstract = semantic.get("abstract") or None
                    semantic_pdf = (semantic.get("openAccessPdf") or {}).get("url")
                    if semantic_pdf:
                        raw["semantic_scholar_pdf_url"] = semantic_pdf
                        raw["oa_pdf_url"] = raw.get("oa_pdf_url") or semantic_pdf
                    item_audit.update({"semantic_scholar_lookup_status": "success", "semantic_scholar_abstract_recovered": bool(semantic.get("abstract")), "semantic_scholar_pdf_url_available": bool(semantic_pdf)})
                except (httpx.HTTPError, ValueError) as error:
                    item_audit.update({"semantic_scholar_lookup_status": "failed", "semantic_scholar_message": str(error)})
            recovered.append(paper.model_copy(update={"abstract": abstract, "raw": raw}))
            item_audit.update({"lookup_status": "success" if item_audit.get("openalex_lookup_status") == "success" or item_audit.get("semantic_scholar_lookup_status") == "success" else "failed", "abstract_recovered": bool(abstract), "oa_pdf_url_available": bool(raw.get("oa_pdf_url")), "oa_landing_url_available": bool(raw.get("oa_landing_url"))})
            audit.append(item_audit)
    return recovered, audit


def openalex_supplemental_retriever(queries: list[SupplementalQuery], per_query: int = 10) -> list[PaperRecord]:
    """Retrieve per query with bounded retries and partial-result isolation."""

    records: list[PaperRecord] = []
    errors: list[dict] = []
    for query in queries:
        response = None
        for attempt in range(1, 4):
            try:
                # A short-lived client avoids one disconnected keep-alive
                # connection preventing the other gap queries from running.
                response = httpx.get(OPENALEX_URL, params=_openalex_params(search=query.query, **{"per-page": per_query}), timeout=30.0)
                response.raise_for_status()
                break
            except httpx.HTTPError as error:
                response = None
                if attempt == 3:
                    errors.append({"query_id": query.query_id, "query": query.query, "attempts": attempt, "message": str(error)})
                else:
                    time.sleep(0.5 * attempt)
        if response is None:
            continue
        for work in response.json().get("results", []):
            location = work.get("best_oa_location") or {}
            authors = [((authorship.get("author") or {}).get("display_name") or "").strip() for authorship in work.get("authorships") or []]
            doi = normalise_doi(work.get("doi"))
            paper_id = doi or str(work.get("id") or "").lower()
            if not paper_id or not work.get("display_name"):
                continue
            records.append(PaperRecord(
                paper_id=paper_id, title=work["display_name"], authors=[name for name in authors if name],
                year=work.get("publication_year"), abstract=reconstruct_abstract(work.get("abstract_inverted_index")),
                venue=((work.get("primary_location") or {}).get("source") or {}).get("display_name"), doi=doi,
                url=location.get("landing_page_url") or work.get("doi") or work.get("id"), source="openalex",
                matched_queries=[query.query_id], retrieval_stages=["supplemental"],
                raw={"oa_pdf_url": location.get("pdf_url"), "parent_gap_id": query.parent_gap_id},
            ))
    # Exposed to the orchestration layer without changing the lightweight
    # callable contract used by tests and alternate retrievers.
    openalex_supplemental_retriever.last_errors = errors
    return deduplicate_papers(records)


openalex_supplemental_retriever.last_errors = []
