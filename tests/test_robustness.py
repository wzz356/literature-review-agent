"""Robustness spot-checks for the scenarios listed in the day-25 plan.

Complements the existing suite (which already covers empty supplemental
rounds, run locks, provider rejection and review fallback) with the remaining
high-risk scenarios: empty topic, HTTP 429 from both sources, title-only
evidence, malformed LLM JSON, and frozen decision boundaries.
"""
import json

import httpx
import pytest

from src.phase2 import intake, llm
from src.phase2.schemas import DocumentChunk, FullTextRecord, PaperRecord


def test_empty_topic_fails_fast_with_clear_error():
    with pytest.raises(ValueError, match="non-empty research topic"):
        intake.generate_initial_queries("   ")


def test_retrieval_survives_http_429_from_both_sources(monkeypatch):
    request = httpx.Request("GET", "https://example.test")

    class RateLimitedClient:
        def __init__(self, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

        def get(self, url, params=None):
            raise httpx.HTTPStatusError(
                "429 Too Many Requests", request=request,
                response=httpx.Response(429, request=request),
            )

    monkeypatch.setattr(intake.httpx, "Client", RateLimitedClient)
    papers = intake.retrieve_initial_candidates("any topic", [{"query_id": "Q1", "query": "x"}])

    assert papers == []
    sources = {error["source"] for error in intake.retrieve_initial_candidates.last_errors}
    assert sources == {"openalex", "semantic_scholar"}


def test_title_only_evidence_cannot_be_included():
    # Even a perfect score must not promote a title-only record past Borderline.
    assert llm.screening_decision(10, 4, "title_only") == "Borderline"
    assert llm.screening_decision(9, 3, "abstract") == "Include"


def test_frozen_threshold_excludes_low_total_or_low_direct():
    assert llm.screening_decision(4, 4, "fulltext") == "Exclude"
    assert llm.screening_decision(10, 1, "fulltext") == "Exclude"
    assert llm.screening_decision(6, 3, "fulltext") == "Borderline"


def test_llm_extractor_rejects_malformed_json(monkeypatch):
    monkeypatch.setattr(llm, "_response_text", lambda *args, **kwargs: "this is not json")
    extractor = llm.make_llm_evidence_extractor()
    paper = PaperRecord(paper_id="P1", title="Any paper")
    record = FullTextRecord(
        paper_id="P1", evidence_source="abstract",
        chunks=[DocumentChunk(paper_id="P1", chunk_id="P1:c1", section="abstract",
                              page_start=1, page_end=1, text="Some abstract text.")],
    )
    with pytest.raises((ValueError, json.JSONDecodeError)):
        extractor(paper, record)
