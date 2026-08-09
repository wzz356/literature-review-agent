"""Validated, serialisable data contracts for Phase 2.

These models are the boundary between extraction, thematic synthesis, review
writing, and the LangGraph state.  They intentionally keep source fragments
alongside every extracted claim so a generated review can be audited.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Phase2Model(BaseModel):
    """Forbid accidental schema drift in persisted Phase 2 artefacts."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class PaperRecord(Phase2Model):
    paper_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    authors: list[str] = Field(default_factory=list)
    year: int | None = Field(default=None, ge=1600, le=2100)
    abstract: str | None = None
    venue: str | None = None
    doi: str | None = None
    url: str | None = None
    source: str | None = None
    decision: str | None = None
    total_score: int | None = Field(default=None, ge=0, le=10)
    evidence_available: str | None = None
    matched_queries: list[str] = Field(default_factory=list)
    retrieval_stages: list[str] = Field(default_factory=list)
    raw: dict = Field(default_factory=dict)


class SupportingSpan(Phase2Model):
    """A verbatim source fragment that supports an EvidenceCard field."""

    field: Literal[
        "research_question",
        "method",
        "data_or_sample",
        "main_finding",
        "limitation",
        "topic_relation",
    ]
    text: str = Field(min_length=1)
    section: str = "unknown"
    page_start: int | None = Field(default=None, ge=1)
    page_end: int | None = Field(default=None, ge=1)
    chunk_id: str | None = None


class DocumentChunk(Phase2Model):
    paper_id: str
    chunk_id: str
    section: str = "unknown"
    page_start: int | None = Field(default=None, ge=1)
    page_end: int | None = Field(default=None, ge=1)
    text: str = Field(min_length=1)


class FullTextRecord(Phase2Model):
    paper_id: str
    evidence_source: Literal["fulltext", "abstract", "unavailable"]
    pdf_path: str | None = None
    pdf_url: str | None = None
    page_count: int | None = Field(default=None, ge=0)
    chunks: list[DocumentChunk] = Field(default_factory=list)
    errors: list[dict] = Field(default_factory=list)


class EvidenceCard(Phase2Model):
    paper_id: str
    title: str
    research_question: str | None = None
    method: str | None = None
    data_or_sample: str | None = None
    main_findings: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    topic_relation: str | None = None
    evidence_source: Literal["fulltext", "abstract", "unavailable"]
    supporting_spans: list[SupportingSpan] = Field(default_factory=list)
    missing_fields: list[str] = Field(default_factory=list)
    confidence: Literal["low", "medium", "high"] = "low"
    extraction_mode: Literal["extractive", "llm_structured"] = "extractive"


class ThemeDefinition(Phase2Model):
    theme_id: str
    name: str
    description: str
    inclusion_rule: str
    exclusion_rule: str
    representative_paper_ids: list[str] = Field(default_factory=list)
    distinction: str


class ThemeAssignment(Phase2Model):
    paper_id: str
    primary_theme_id: str
    secondary_theme_ids: list[str] = Field(default_factory=list)
    reason: str
    confidence: Literal["low", "medium", "high"]


class SynthesisClaim(Phase2Model):
    text: str
    supporting_paper_ids: list[str] = Field(min_length=1)


class ThemeSynthesis(Phase2Model):
    theme_id: str
    consensus: list[SynthesisClaim] = Field(default_factory=list)
    disagreements: list[SynthesisClaim] = Field(default_factory=list)
    method_differences: list[SynthesisClaim] = Field(default_factory=list)
    evolution: list[SynthesisClaim] = Field(default_factory=list)
    limitations: list[SynthesisClaim] = Field(default_factory=list)
    research_gaps: list[SynthesisClaim] = Field(default_factory=list)


class ReviewThemeSection(Phase2Model):
    theme_id: str
    heading: str
    key_points: list[str]
    paper_ids: list[str]


class ReviewOutline(Phase2Model):
    title: str
    introduction_points: list[str]
    theme_sections: list[ReviewThemeSection]
    conclusion_points: list[str]


class CoverageGap(Phase2Model):
    gap_id: str
    gap_type: Literal[
        "thin_theme",
        "missing_evidence",
        "limited_methods",
        "insufficient_recent_work",
        "single_source_claim",
    ]
    description: str
    affected_theme_ids: list[str] = Field(default_factory=list)
    severity: Literal["low", "medium", "high"]
    recommended_search_direction: str


class SupplementalQuery(Phase2Model):
    query_id: str
    query: str
    parent_gap_id: str
    purpose: str


class ScreeningReassessment(Phase2Model):
    """An evidence-aware follow-up assessment; Python owns final decisions."""

    paper_id: str
    direct_topic_relevance: int | None = Field(default=None, ge=0, le=4)
    scope_match: int | None = Field(default=None, ge=0, le=3)
    review_usefulness: int | None = Field(default=None, ge=0, le=3)
    total_score: int | None = Field(default=None, ge=0, le=10)
    decision: Literal["Include", "Borderline", "Exclude"]
    reason: str | None = None
    evidence_source: Literal["fulltext", "abstract", "unavailable"]
    assessment_mode: Literal["llm_v2", "manual", "callback"]
    reviewer: str | None = None
