"""Safe OA-PDF retrieval and page/section-aware text chunking."""

from __future__ import annotations

import os
import re
from pathlib import Path
from urllib.parse import urlparse

import fitz
import httpx

from .schemas import DocumentChunk, FullTextRecord, PaperRecord


MAX_PDF_BYTES = 25 * 1024 * 1024
SECTION_HEADINGS = {
    "abstract": re.compile(r"^\s*(abstract|摘要)\s*$", re.I),
    "introduction": re.compile(r"^\s*(\d+\.?\s*)?(introduction|引言)\s*$", re.I),
    "method": re.compile(r"^\s*(\d+\.?\s*)?(methods?|methodology|materials and methods|研究方法)\s*$", re.I),
    "results": re.compile(r"^\s*(\d+\.?\s*)?(results?|findings?|结果)\s*$", re.I),
    "discussion": re.compile(r"^\s*(\d+\.?\s*)?(discussion|讨论)\s*$", re.I),
    "limitations": re.compile(r"^\s*(\d+\.?\s*)?(limitations?|研究局限)\s*$", re.I),
    "conclusion": re.compile(r"^\s*(\d+\.?\s*)?(conclusions?|concluding remarks|结论)\s*$", re.I),
}


def safe_http_url(value: str | None) -> str | None:
    if not value:
        return None
    parsed = urlparse(value)
    return value if parsed.scheme in {"http", "https"} and parsed.netloc else None


def resolve_oa_pdf_url(paper: PaperRecord, timeout_seconds: float = 20.0) -> str | None:
    """Use an already-known OA PDF URL, then optional Unpaywall DOI lookup."""

    for key in ("oa_pdf_url", "pdf_url"):
        candidate = safe_http_url(paper.raw.get(key))
        if candidate:
            return candidate
    email = os.getenv("UNPAYWALL_EMAIL")
    if not paper.doi or not email:
        return None
    endpoint = f"https://api.unpaywall.org/v2/{paper.doi}"
    try:
        response = httpx.get(endpoint, params={"email": email}, timeout=timeout_seconds)
        response.raise_for_status()
    except httpx.HTTPError:
        return None
    payload = response.json()
    locations = [payload.get("best_oa_location")] + list(payload.get("oa_locations") or [])
    for location in locations:
        if isinstance(location, dict):
            for key in ("url_for_pdf", "pdf_url"):
                candidate = safe_http_url(location.get(key))
                if candidate:
                    return candidate
    return None


def download_pdf(url: str, destination: Path, timeout_seconds: float = 30.0) -> None:
    """Download a bounded PDF only after validating URL, type, and magic bytes."""

    if not safe_http_url(url):
        raise ValueError("Only absolute http(s) PDF URLs are allowed.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    content = bytearray()
    with httpx.stream("GET", url, follow_redirects=True, timeout=timeout_seconds, headers={"Accept": "application/pdf"}) as response:
        response.raise_for_status()
        content_type = response.headers.get("content-type", "").lower()
        for block in response.iter_bytes():
            content.extend(block)
            if len(content) > MAX_PDF_BYTES:
                raise ValueError(f"PDF exceeds {MAX_PDF_BYTES // (1024 * 1024)} MB limit.")
    if "pdf" not in content_type and not content.startswith(b"%PDF"):
        raise ValueError(f"Response is not a PDF (content-type: {content_type or 'missing'}).")
    if not content.startswith(b"%PDF"):
        raise ValueError("Downloaded content does not have a PDF signature.")
    destination.write_bytes(content)


def detect_section(text: str, current: str = "unknown") -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    for line in lines[:8]:
        for section, pattern in SECTION_HEADINGS.items():
            if pattern.match(line):
                return section
    return current


def _paragraphs(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"\n\s*\n+", text) if part.strip()]


def chunk_page_text(paper_id: str, pages: list[str], max_words: int = 320) -> list[DocumentChunk]:
    chunks: list[DocumentChunk] = []
    current_section = "unknown"
    for page_number, page_text in enumerate(pages, start=1):
        current_section = detect_section(page_text, current_section)
        for paragraph in _paragraphs(page_text):
            words = paragraph.split()
            for start in range(0, len(words), max_words):
                fragment = " ".join(words[start:start + max_words]).strip()
                if fragment:
                    chunks.append(DocumentChunk(
                        paper_id=paper_id,
                        chunk_id=f"{paper_id}:p{page_number}:c{len(chunks) + 1}",
                        section=current_section,
                        page_start=page_number,
                        page_end=page_number,
                        text=fragment,
                    ))
    return chunks


def parse_pdf(paper_id: str, pdf_path: Path) -> FullTextRecord:
    pages: list[str] = []
    try:
        with fitz.open(pdf_path) as document:
            pages = [page.get_text("text").strip() for page in document]
    except (fitz.FileDataError, RuntimeError, OSError) as error:
        return FullTextRecord(paper_id=paper_id, evidence_source="unavailable", pdf_path=str(pdf_path), errors=[{"stage": "parse_pdf", "message": str(error)}])
    if not any(pages):
        return FullTextRecord(paper_id=paper_id, evidence_source="unavailable", pdf_path=str(pdf_path), page_count=len(pages), errors=[{"stage": "parse_pdf", "message": "No extractable page text."}])
    return FullTextRecord(paper_id=paper_id, evidence_source="fulltext", pdf_path=str(pdf_path), page_count=len(pages), chunks=chunk_page_text(paper_id, pages))


def get_document_evidence(
    paper: PaperRecord,
    pdf_dir: Path,
    fetch_pdf: bool = False,
    download_timeout_seconds: float = 8.0,
) -> FullTextRecord:
    """Prefer a cached/downloaded PDF; fall back visibly to the abstract."""

    pdf_path = pdf_dir / f"{paper.paper_id.replace('/', '_').replace(':', '_')}.pdf"
    if pdf_path.exists():
        parsed = parse_pdf(paper.paper_id, pdf_path)
        if parsed.evidence_source == "fulltext":
            if paper.abstract:
                parsed = parsed.model_copy(update={"chunks": [
                    DocumentChunk(
                        paper_id=paper.paper_id, chunk_id=f"{paper.paper_id}:metadata_abstract",
                        section="abstract", text=paper.abstract,
                    ),
                    *parsed.chunks,
                ]})
            return parsed
    errors: list[dict] = []
    if fetch_pdf:
        url = resolve_oa_pdf_url(paper)
        if url:
            try:
                download_pdf(url, pdf_path, timeout_seconds=download_timeout_seconds)
                parsed = parse_pdf(paper.paper_id, pdf_path)
                parsed.pdf_url = url
                if parsed.evidence_source == "fulltext" and paper.abstract:
                    parsed = parsed.model_copy(update={"chunks": [
                        DocumentChunk(
                            paper_id=paper.paper_id, chunk_id=f"{paper.paper_id}:metadata_abstract",
                            section="abstract", text=paper.abstract,
                        ),
                        *parsed.chunks,
                    ]})
                return parsed
            except (httpx.HTTPError, OSError, ValueError) as error:
                errors.append({"stage": "download_pdf", "message": str(error)})
        else:
            errors.append({"stage": "resolve_oa_pdf", "message": "No OA PDF URL available."})
    if paper.abstract:
        return FullTextRecord(
            paper_id=paper.paper_id,
            evidence_source="abstract",
            chunks=[DocumentChunk(paper_id=paper.paper_id, chunk_id=f"{paper.paper_id}:abstract", section="abstract", text=paper.abstract)],
            errors=errors,
        )
    return FullTextRecord(paper_id=paper.paper_id, evidence_source="unavailable", errors=errors)
