"""LangGraph orchestration for the additive, auditable Phase 2 workflow.

Nodes are deliberately thin: each reads state, calls an ordinary business
function, and returns a state patch.  This leaves the business logic in the
other modules independently testable and preserves the frozen Phase 1 CLI.
"""

from __future__ import annotations

import operator
import csv
import os
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Annotated, Callable, Literal, TypedDict

from langgraph.graph import END, START, StateGraph

from .data import deduplicate_papers, load_phase1_papers, read_json, to_paper_record, write_json
from .intake import generate_initial_queries
from .extraction import extract_evidence_card
from .gaps import analyse_gaps, generate_supplemental_queries
from .pdf import get_document_evidence
from .review import attach_verified_references, audit_citations as audit_review_citations
from .review import audit_review_structure, make_outline, render_review, write_review_bundle
from .retrieval import recover_priority_metadata
from .schemas import CoverageGap, EvidenceCard, FullTextRecord, PaperRecord, ReviewOutline, ScreeningReassessment, SupplementalQuery, ThemeAssignment, ThemeDefinition, ThemeSynthesis
from .themes import assign_themes as assign_cards_to_themes
from .themes import build_synthesis as build_theme_synthesis
from .themes import discover_themes as discover_card_themes
from .themes import validate_assignments


SupplementalRetriever = Callable[[list[SupplementalQuery]], list[PaperRecord]]
InitialQueryGenerator = Callable[[str], list[dict]]
InitialRetriever = Callable[[str, list[dict]], list[PaperRecord]]
EvidenceRescreener = Callable[[PaperRecord, FullTextRecord], Literal["Include", "Borderline", "Exclude"] | str | dict]
EvidenceExtractor = Callable[[PaperRecord, FullTextRecord], EvidenceCard]
ReviewWriter = Callable[[str, list[PaperRecord], list[EvidenceCard], ReviewOutline, list[ThemeSynthesis]], str]
ThemeOrganizer = Callable[[str, list[EvidenceCard]], tuple[list[ThemeDefinition], list[ThemeAssignment]]]


class Phase2State(TypedDict, total=False):
    topic: str
    phase1_output_dir: str
    output_dir: str
    fetch_fulltext: bool
    max_refinement_rounds: int
    refinement_round: int
    initial_queries: list[dict]
    candidate_papers: list[dict]
    normalised_papers: list[dict]
    deduplicated_papers: list[dict]
    selected_papers: list[dict]
    documents: list[dict]
    evidence_cards: list[dict]
    themes: list[dict]
    organised_assignments: list[dict]
    assignments: list[dict]
    synthesis: list[dict]
    review_outline: dict
    review_text: str
    citation_audit: dict
    coverage_gaps: list[dict]
    supplemental_queries: list[dict]
    screening_reassessments: list[dict]
    last_added_count: int
    no_new_papers: bool
    events: Annotated[list[dict], operator.add]
    errors: Annotated[list[dict], operator.add]


@dataclass(frozen=True)
class WorkflowOptions:
    phase1_output_dir: Path = Path("outputs")
    output_dir: Path = Path("outputs/phase2")
    fetch_fulltext: bool = False
    max_refinement_rounds: int = 1
    initial_query_generator: InitialQueryGenerator | None = None
    initial_retriever: InitialRetriever | None = None
    supplemental_retriever: SupplementalRetriever | None = None
    recover_priority_metadata: bool = False
    recover_fulltext_metadata: bool = False
    pdf_download_timeout_seconds: float = 8.0
    pdf_download_workers: int = 4
    evidence_rescreener: EvidenceRescreener | None = None
    fallback_evidence_rescreener: EvidenceRescreener | None = None
    evidence_extractor: EvidenceExtractor | None = None
    theme_organizer: ThemeOrganizer | None = None
    review_writer: ReviewWriter | None = None
    manual_reassessments: list[dict] = field(default_factory=list)


def _event(node: str, message: str, **details: object) -> dict:
    return {"node": node, "message": message, **details}


def _output_dir(state: Phase2State) -> Path:
    return Path(state["output_dir"])


def _acquire_run_lock(output_dir: Path) -> Path:
    """Prevent two long local-model runs from overwriting the same artifacts."""

    output_dir.mkdir(parents=True, exist_ok=True)
    lock_path = output_dir / ".phase2_run.lock"
    try:
        with lock_path.open("x", encoding="utf-8") as handle:
            handle.write(f"pid={os.getpid()}\n")
    except FileExistsError as error:
        owner = lock_path.read_text(encoding="utf-8").strip() or "unknown process"
        raise RuntimeError(
            f"A Phase 2 run already owns {output_dir} ({owner}). "
            "Wait for it to finish before starting another run."
        ) from error
    return lock_path


def _papers(values: list[dict]) -> list[PaperRecord]:
    return [PaperRecord.model_validate(value) for value in values]


def _documents(values: list[dict]) -> list[FullTextRecord]:
    return [FullTextRecord.model_validate(value) for value in values]


def _cards(values: list[dict]) -> list[EvidenceCard]:
    return [EvidenceCard.model_validate(value) for value in values]


def _themes(values: list[dict]) -> list[ThemeDefinition]:
    return [ThemeDefinition.model_validate(value) for value in values]


def _assignments(values: list[dict]) -> list[ThemeAssignment]:
    return [ThemeAssignment.model_validate(value) for value in values]


def _write_rescreen_queue(path: Path, papers: list[PaperRecord], origin: str, documents: dict[str, FullTextRecord] | None = None) -> None:
    """Create a blank, evidence-bearing worksheet; never prefill a decision."""

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        fields = [
            "origin", "paper_id", "title", "year", "doi", "venue", "evidence_source", "abstract",
            "phase1_total_score", "direct_topic_relevance", "scope_match", "review_usefulness",
            "screening_decision", "screening_reason", "reviewer", "notes",
        ]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for paper in papers:
            document = documents.get(paper.paper_id) if documents else None
            writer.writerow({
                "origin": origin, "paper_id": paper.paper_id, "title": paper.title, "year": paper.year or "",
                "doi": paper.doi or "", "venue": paper.venue or "",
                "evidence_source": document.evidence_source if document else ("title_and_abstract" if paper.abstract else "title_only"),
                "abstract": paper.abstract or "", "phase1_total_score": paper.total_score if paper.total_score is not None else "",
                "direct_topic_relevance": "", "scope_match": "", "review_usefulness": "",
                "screening_decision": "", "screening_reason": "", "reviewer": "", "notes": "",
            })


def route_after_gap_analysis(state: Phase2State) -> Literal["supplement", "end"]:
    """Bound the loop: gaps, a remaining round, and new-paper potential are all required."""

    has_gaps = bool(state.get("coverage_gaps"))
    rounds_remaining = state.get("refinement_round", 0) < state.get("max_refinement_rounds", 1)
    return "supplement" if has_gaps and rounds_remaining and not state.get("no_new_papers", False) else "end"


def create_phase2_graph(options: WorkflowOptions | None = None):
    """Compile a graph while keeping service dependencies outside its state."""

    options = options or WorkflowOptions()

    def parse_topic(state: Phase2State) -> dict:
        topic = state.get("topic", "").strip()
        if topic:
            return {"topic": topic, "events": [_event("parse_topic", "Topic accepted.")]}
        return {"errors": [_event("parse_topic", "A non-empty research topic is required.")]}

    def generate_queries(state: Phase2State) -> dict:
        if options.initial_retriever is not None:
            errors: list[dict] = []
            try:
                queries = (options.initial_query_generator or generate_initial_queries)(state["topic"])
                if not queries:
                    raise ValueError("The query generator returned no queries.")
            except Exception as error:
                queries = generate_initial_queries(state["topic"])
                errors.append(_event("generate_queries", str(error), fallback="deterministic"))
            write_json(_output_dir(state) / "initial_queries.json", {
                "topic": state["topic"], "queries": queries,
            })
            return {
                "initial_queries": queries,
                "errors": errors,
                "events": [_event("generate_queries", "Generated auditable query plan for a new topic.", query_count=len(queries), generator=queries[0].get("generator", "custom"))],
            }
        path = Path(state["phase1_output_dir"]) / "followup_queries_v1.json"
        saved = read_json(path).get("queries", []) if path.exists() else []
        queries = [str(item.get("query", "")) for item in saved if item.get("query")]
        return {"events": [_event("generate_queries", "Reused frozen Phase 1 query provenance.", query_count=len(queries))]}

    def retrieve(state: Phase2State) -> dict:
        round_number = state.get("refinement_round", 0)
        if round_number == 0 and not state.get("candidate_papers"):
            if options.initial_retriever is not None:
                queries = list(state.get("initial_queries", []))
                try:
                    papers = options.initial_retriever(state["topic"], queries)
                except Exception as error:
                    return {"last_added_count": 0, "no_new_papers": True, "errors": [_event("retrieve", str(error), stage="initial_retrieval")]}
                retrieval_errors = list(getattr(options.initial_retriever, "last_errors", []))
                retrieval_stats = dict(getattr(options.initial_retriever, "last_statistics", {}))
                write_json(_output_dir(state) / "initial_retrieval.json", {
                    "topic": state["topic"], "queries": queries,
                    "candidate_count": len(papers), "statistics": retrieval_stats,
                    "query_errors": retrieval_errors,
                    "papers": [paper.model_dump(mode="json") for paper in papers],
                })
                return {
                    "candidate_papers": [paper.model_dump(mode="json") for paper in papers],
                    "last_added_count": len(papers), "no_new_papers": not papers,
                    "errors": [_event("retrieve", item.get("message", "Initial retrieval failed."), stage="initial_retrieval", source=item.get("source"), query_id=item.get("query_id")) for item in retrieval_errors],
                    "events": [_event("retrieve", "Retrieved a dual-source candidate pool for the new topic.", count=len(papers), **retrieval_stats)],
                }
            topic, papers = load_phase1_papers(Path(state["phase1_output_dir"]), include_priority_borderline=True)
            if state.get("topic") != topic:
                return {"errors": [_event("retrieve", "Topic does not match frozen Phase 1 handoff.", expected=topic)]}
            recovery = []
            if options.recover_priority_metadata or options.recover_fulltext_metadata:
                papers, recovery = recover_priority_metadata(papers, priority_only=not options.recover_fulltext_metadata)
                priority_ids = {paper.paper_id for paper in papers if (paper.decision or "").lower() == "borderline" and (paper.total_score or 0) >= 7}
                write_json(_output_dir(state) / "paper_metadata_recovery.json", recovery)
                write_json(_output_dir(state) / "priority_evidence_recovery.json", [item for item in recovery if item["paper_id"] in priority_ids])
            return {
                "candidate_papers": [paper.model_dump(mode="json") for paper in papers],
                "last_added_count": len(papers),
                "events": [_event("retrieve", "Loaded confirmed and priority-borderline handoff papers.", count=len(papers), metadata_lookups=len(recovery), metadata_scope="all_retained" if options.recover_fulltext_metadata else "priority_only")],
            }
        queries = [SupplementalQuery.model_validate(item) for item in state.get("supplemental_queries", [])]
        if not queries:
            return {"last_added_count": 0, "no_new_papers": True, "events": [_event("retrieve", "No supplemental queries to execute.")]}
        if options.supplemental_retriever is None:
            return {
                "last_added_count": 0, "no_new_papers": True,
                "events": [_event("retrieve", "Supplemental queries created but no retriever was configured; stopped without promotion.", query_count=len(queries))],
            }
        try:
            retrieved = options.supplemental_retriever(queries)
        except Exception as error:  # Caller-provided API code must not crash the graph.
            return {"last_added_count": 0, "no_new_papers": True, "errors": [_event("retrieve", str(error), stage="supplemental_retrieval")]}
        retrieval_errors = list(getattr(options.supplemental_retriever, "last_errors", []))
        existing = _papers(state.get("candidate_papers", []))
        merged = deduplicate_papers([*existing, *retrieved])
        existing_ids = {paper.paper_id for paper in existing}
        new_papers = [paper for paper in merged if paper.paper_id not in existing_ids]
        added = len(new_papers)
        write_json(_output_dir(state) / f"supplemental_retrieval_round_{round_number}.json", {
            "round": round_number,
            "queries": [query.model_dump(mode="json") for query in queries],
            "candidate_count_before": len(existing),
            "retrieved_unique_count": len(deduplicate_papers(retrieved)),
            "candidate_count_after": len(merged),
            "new_paper_count": added,
            "new_papers": [paper.model_dump(mode="json") for paper in new_papers],
            "selected_paper_count_before_rescreen": len(state.get("selected_papers", [])),
            "query_errors": retrieval_errors,
        })
        _write_rescreen_queue(_output_dir(state) / f"supplemental_screening_queue_round_{round_number}.csv", new_papers, f"supplemental_round_{round_number}")
        return {
            "candidate_papers": [paper.model_dump(mode="json") for paper in merged], "last_added_count": added,
            "no_new_papers": added == 0,
            "errors": [_event("retrieve", item["message"], stage="supplemental_retrieval", query_id=item["query_id"]) for item in retrieval_errors],
            "events": [_event("retrieve", "Executed supplemental retrieval.", query_count=len(queries), new_papers=added, query_errors=len(retrieval_errors))],
        }

    def normalize(state: Phase2State) -> dict:
        papers = [to_paper_record(item) for item in state.get("candidate_papers", [])]
        return {"normalised_papers": [paper.model_dump(mode="json") for paper in papers], "events": [_event("normalize", "Normalised paper metadata.", count=len(papers))]}

    def deduplicate(state: Phase2State) -> dict:
        papers = deduplicate_papers(_papers(state.get("normalised_papers", [])))
        return {"deduplicated_papers": [paper.model_dump(mode="json") for paper in papers], "events": [_event("deduplicate", "Applied DOI/title deduplication.", count=len(papers))]}

    def fetch_fulltext(state: Phase2State) -> dict:
        papers = _papers(state.get("deduplicated_papers", []))
        pdf_dir = _output_dir(state) / "pdf"
        def fetch_one(paper: PaperRecord) -> FullTextRecord:
            return get_document_evidence(
                paper,
                pdf_dir,
                fetch_pdf=state.get("fetch_fulltext", False),
                download_timeout_seconds=options.pdf_download_timeout_seconds,
            )
        # Parallelise independent network-bound downloads while preserving
        # deterministic input order and per-paper failure isolation.
        worker_count = max(1, min(options.pdf_download_workers, len(papers) or 1))
        with ThreadPoolExecutor(max_workers=worker_count) as executor:
            documents = list(executor.map(fetch_one, papers))
        write_json(_output_dir(state) / "fulltext_records.json", [document.model_dump(mode="json") for document in documents])
        documents_by_id = {document.paper_id: document for document in documents}
        priority_cards = []
        for paper in papers:
            is_priority = (paper.decision or "").lower() == "borderline" and (paper.total_score or 0) >= 7 and paper.evidence_available == "title_only"
            if is_priority:
                priority_cards.append(extract_evidence_card(paper, documents_by_id[paper.paper_id]))
        if priority_cards:
            write_json(_output_dir(state) / "priority_evidence_cards.json", [card.model_dump(mode="json") for card in priority_cards])
            priority_papers = [paper for paper in papers if (paper.decision or "").lower() == "borderline" and (paper.total_score or 0) >= 7 and paper.evidence_available == "title_only"]
            _write_rescreen_queue(_output_dir(state) / "priority_rescreen_queue.csv", priority_papers, "phase1_priority_borderline", documents_by_id)
        supplemental_papers = [paper for paper in papers if paper.decision is None and "supplemental" in paper.retrieval_stages]
        if supplemental_papers and state.get("refinement_round", 0) > 0:
            round_number = state["refinement_round"]
            supplemental_cards = [extract_evidence_card(paper, documents_by_id[paper.paper_id]) for paper in supplemental_papers]
            write_json(_output_dir(state) / f"supplemental_evidence_cards_round_{round_number}.json", [card.model_dump(mode="json") for card in supplemental_cards])
            _write_rescreen_queue(_output_dir(state) / f"supplemental_screening_queue_round_{round_number}.csv", supplemental_papers, f"supplemental_round_{round_number}", documents_by_id)
        source_counts = {source: sum(document.evidence_source == source for document in documents) for source in ("fulltext", "abstract", "unavailable")}
        return {"documents": [document.model_dump(mode="json") for document in documents], "events": [_event("fetch_fulltext", "Built full-text/abstract evidence records.", priority_evidence_cards=len(priority_cards), **source_counts)]}

    def screen(state: Phase2State) -> dict:
        papers = _papers(state.get("deduplicated_papers", []))
        documents = {document.paper_id: document for document in _documents(state.get("documents", []))}
        selected: list[PaperRecord] = []
        pending = 0
        errors: list[dict] = []
        assessments = {item["paper_id"]: ScreeningReassessment.model_validate(item) for item in state.get("screening_reassessments", [])}
        for paper in papers:
            if (paper.decision or "").lower() == "include":
                selected.append(paper)
                continue
            is_priority = (paper.decision or "").lower() == "borderline" and (paper.total_score or 0) >= 7 and paper.evidence_available == "title_only"
            is_supplemental = paper.decision is None
            document = documents.get(paper.paper_id, FullTextRecord(paper_id=paper.paper_id, evidence_source="unavailable"))
            if (is_priority or is_supplemental) and (document.evidence_source != "unavailable" or paper.paper_id in assessments):
                assessment = assessments.get(paper.paper_id)
                if assessment is not None or options.evidence_rescreener is not None:
                    if assessment is None:
                        try:
                            raw_assessment = options.evidence_rescreener(paper, document)
                            if isinstance(raw_assessment, str):
                                assessment = ScreeningReassessment(
                                    paper_id=paper.paper_id, decision=raw_assessment, evidence_source=document.evidence_source,
                                    assessment_mode="callback",
                                )
                            else:
                                assessment = ScreeningReassessment.model_validate(raw_assessment)
                                if assessment.paper_id != paper.paper_id:
                                    raise ValueError("Re-screening response paper_id does not match the requested paper.")
                            assessments[paper.paper_id] = assessment
                        except Exception as error:
                            if options.fallback_evidence_rescreener is None:
                                pending += 1
                                errors.append(_event("screen", str(error), paper_id=paper.paper_id, stage="evidence_rescreen"))
                                continue
                            try:
                                raw_assessment = options.fallback_evidence_rescreener(paper, document)
                                assessment = ScreeningReassessment.model_validate(raw_assessment)
                                assessments[paper.paper_id] = assessment
                                errors.append(_event("screen", str(error), paper_id=paper.paper_id, stage="evidence_rescreen", fallback="rule_based"))
                            except Exception as fallback_error:
                                pending += 1
                                errors.append(_event("screen", str(fallback_error), paper_id=paper.paper_id, stage="evidence_rescreen_fallback"))
                                continue
                    outcome = assessment.decision
                    if outcome == "Include":
                        selected.append(paper.model_copy(update={"decision": "Include", "evidence_available": "title_and_abstract"}))
                    else:
                        pending += 1
                else:
                    pending += 1
        assessment_rows = [assessment.model_dump(mode="json") for assessment in sorted(assessments.values(), key=lambda item: item.paper_id)]
        if assessment_rows:
            write_json(_output_dir(state) / "screening_v2_reassessments.json", assessment_rows)
        return {
            "selected_papers": [paper.model_dump(mode="json") for paper in deduplicate_papers(selected)],
            "screening_reassessments": assessment_rows,
            "errors": errors,
            "events": [_event("screen", "Kept frozen Includes and applied explicit evidence-aware screening to newly retrieved papers.", selected=len(selected), pending_priority=pending)],
        }

    def extract(state: Phase2State) -> dict:
        papers = _papers(state.get("selected_papers", []))
        docs = {document.paper_id: document for document in _documents(state.get("documents", []))}
        cards: list[EvidenceCard] = []
        errors: list[dict] = []
        extractor = options.evidence_extractor or extract_evidence_card
        for paper in papers:
            document = docs.get(paper.paper_id, FullTextRecord(paper_id=paper.paper_id, evidence_source="unavailable"))
            try:
                cards.append(extractor(paper, document))
            except Exception as error:
                # Keep the workflow grounded and resumable if one LLM request fails.
                cards.append(extract_evidence_card(paper, document))
                errors.append(_event("extract", str(error), paper_id=paper.paper_id, fallback="extractive"))
        write_json(_output_dir(state) / "evidence_cards.json", [card.model_dump(mode="json") for card in cards])
        return {"evidence_cards": [card.model_dump(mode="json") for card in cards], "errors": errors, "events": [_event("extract", "Created grounded evidence cards.", count=len(cards))]}

    def discover_themes(state: Phase2State) -> dict:
        cards = _cards(state.get("evidence_cards", []))
        errors: list[dict] = []
        organised_assignments: list[ThemeAssignment] = []
        if options.theme_organizer is not None and cards:
            try:
                themes, organised_assignments = options.theme_organizer(state.get("topic", ""), cards)
            except Exception as error:
                themes = discover_card_themes(cards, state.get("topic", ""))
                errors.append(_event("discover_themes", str(error), fallback="deterministic"))
        else:
            themes = discover_card_themes(cards, state.get("topic", ""))
        write_json(_output_dir(state) / "themes.json", [theme.model_dump(mode="json") for theme in themes])
        if organised_assignments:
            write_json(_output_dir(state) / "theme_organisation.json", {
                "mode": "llm_structured", "themes": [theme.model_dump(mode="json") for theme in themes],
                "assignments": [assignment.model_dump(mode="json") for assignment in organised_assignments],
            })
        return {
            "themes": [theme.model_dump(mode="json") for theme in themes],
            "organised_assignments": [assignment.model_dump(mode="json") for assignment in organised_assignments],
            "errors": errors,
            "events": [_event("discover_themes", "Discovered evidence-card themes.", count=len(themes), mode="llm_structured" if organised_assignments else "deterministic")],
        }

    def assign_themes(state: Phase2State) -> dict:
        cards, themes = _cards(state.get("evidence_cards", [])), _themes(state.get("themes", []))
        proposed = _assignments(state.get("organised_assignments", []))
        assignments = proposed if proposed else (assign_cards_to_themes(cards, themes) if themes else [])
        # A catalogue category can be detectable in one card yet lose all
        # primary assignments when another analytical role is more specific.
        # Remove such empty headings before outline generation instead of
        # publishing a zero-paper literature-review section.
        active_theme_ids = {assignment.primary_theme_id for assignment in assignments}
        themes = [theme for theme in themes if theme.theme_id in active_theme_ids]
        assignments = [assignment.model_copy(update={
            "secondary_theme_ids": [theme_id for theme_id in assignment.secondary_theme_ids if theme_id in active_theme_ids],
        }) for assignment in assignments]
        validation_errors = validate_assignments(cards, themes, assignments) if themes else ["No themes available."]
        write_json(_output_dir(state) / "themes.json", [theme.model_dump(mode="json") for theme in themes])
        write_json(_output_dir(state) / "paper_theme_assignments.json", [assignment.model_dump(mode="json") for assignment in assignments])
        csv_path = _output_dir(state) / "paper_theme_assignments.csv"
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["paper_id", "primary_theme_id", "secondary_theme_ids", "reason", "confidence"])
            writer.writeheader()
            for assignment in assignments:
                row = assignment.model_dump(mode="json")
                row["secondary_theme_ids"] = "; ".join(row["secondary_theme_ids"])
                writer.writerow(row)
        return {
            "assignments": [assignment.model_dump(mode="json") for assignment in assignments],
            "errors": [_event("assign_themes", error) for error in validation_errors],
            "events": [_event("assign_themes", "Assigned every evidence card to a primary theme.", count=len(assignments))],
        }

    def build_synthesis(state: Phase2State) -> dict:
        synthesis = build_theme_synthesis(_cards(state.get("evidence_cards", [])), _assignments(state.get("assignments", [])))
        write_json(_output_dir(state) / "theme_synthesis.json", [item.model_dump(mode="json") for item in synthesis])
        return {"synthesis": [item.model_dump(mode="json") for item in synthesis], "events": [_event("build_synthesis", "Built supporting-paper-linked theme synthesis.", count=len(synthesis))]}

    def generate_review(state: Phase2State) -> dict:
        papers, cards, themes = _papers(state.get("selected_papers", [])), _cards(state.get("evidence_cards", [])), _themes(state.get("themes", []))
        assignments = _assignments(state.get("assignments", []))
        synthesis = [ThemeSynthesis.model_validate(item) for item in state.get("synthesis", [])]
        outline = make_outline(state["topic"], themes, assignments)
        try:
            review = (options.review_writer or render_review)(state["topic"], papers, cards, outline, synthesis)
            review = attach_verified_references(review, papers)
            if options.review_writer is not None:
                (_output_dir(state) / "review_model_candidate.md").write_text(review, encoding="utf-8", newline="\n")
            # A local/smaller model can return an explanatory preamble instead
            # of the requested draft. Never publish an uncited response: keep
            # the deterministic, source-linked writer as an automatic fallback.
            candidate_audit = audit_review_citations(review, papers)
            structure = audit_review_structure(review, outline)
            if options.review_writer is not None:
                write_json(_output_dir(state) / "review_model_candidate_audit.json", {"citation": candidate_audit, "structure": structure})
            if papers and (not candidate_audit["pass"] or candidate_audit["citation_count"] == 0 or not structure["pass"]):
                raise ValueError("LLM review contains no valid internal paper citations or lacks the required academic-review structure.")
            errors: list[dict] = []
        except Exception as error:
            review = render_review(state["topic"], papers, cards, outline, synthesis)
            errors = [_event("generate_review", str(error), fallback="deterministic")]
        return {"review_outline": outline.model_dump(mode="json"), "review_text": review, "errors": errors, "events": [_event("generate_review", "Generated citation-constrained review draft.")]}

    def audit_citations(state: Phase2State) -> dict:
        papers = _papers(state.get("selected_papers", []))
        outline = ReviewOutline.model_validate(state["review_outline"])
        audit = write_review_bundle(_output_dir(state), outline, state.get("review_text", ""), papers)
        return {"citation_audit": audit, "events": [_event("audit_citations", "Audited internal citations.", pass_=audit["pass"])]}

    def analyze_gaps(state: Phase2State) -> dict:
        gaps = analyse_gaps(_papers(state.get("selected_papers", [])), _cards(state.get("evidence_cards", [])), _themes(state.get("themes", [])), _assignments(state.get("assignments", [])), state.get("topic", ""))
        write_json(_output_dir(state) / "coverage_gaps.json", [gap.model_dump(mode="json") for gap in gaps])
        return {"coverage_gaps": [gap.model_dump(mode="json") for gap in gaps], "events": [_event("analyze_gaps", "Completed rule-first coverage-gap analysis.", count=len(gaps))]}

    def generate_supplemental_queries_node(state: Phase2State) -> dict:
        if options.initial_retriever is not None:
            existing = [str(item.get("query", "")) for item in state.get("initial_queries", [])]
        else:
            path = Path(state["phase1_output_dir"]) / "followup_queries_v1.json"
            saved = read_json(path).get("queries", []) if path.exists() else []
            existing = [str(item.get("query", "")) for item in saved]
        gaps = [CoverageGap.model_validate(item) for item in state.get("coverage_gaps", [])]
        queries = generate_supplemental_queries(gaps, existing)
        round_number = state.get("refinement_round", 0) + 1
        write_json(_output_dir(state) / f"supplemental_queries_round_{round_number}.json", [query.model_dump(mode="json") for query in queries])
        return {"supplemental_queries": [query.model_dump(mode="json") for query in queries], "refinement_round": round_number, "events": [_event("generate_supplemental_queries", "Generated parent-gap-linked supplemental queries.", count=len(queries), round=round_number)]}

    graph = StateGraph(Phase2State)
    graph.add_node("parse_topic", parse_topic)
    graph.add_node("generate_queries", generate_queries)
    graph.add_node("retrieve", retrieve)
    graph.add_node("normalize", normalize)
    graph.add_node("deduplicate", deduplicate)
    graph.add_node("fetch_fulltext", fetch_fulltext)
    graph.add_node("screen", screen)
    graph.add_node("extract", extract)
    graph.add_node("discover_themes", discover_themes)
    graph.add_node("assign_themes", assign_themes)
    graph.add_node("build_synthesis", build_synthesis)
    graph.add_node("generate_review", generate_review)
    graph.add_node("audit_citations", audit_citations)
    graph.add_node("analyze_gaps", analyze_gaps)
    graph.add_node("generate_supplemental_queries", generate_supplemental_queries_node)
    graph.add_edge(START, "parse_topic")
    graph.add_edge("parse_topic", "generate_queries")
    graph.add_edge("generate_queries", "retrieve")
    graph.add_edge("retrieve", "normalize")
    graph.add_edge("normalize", "deduplicate")
    graph.add_edge("deduplicate", "fetch_fulltext")
    graph.add_edge("fetch_fulltext", "screen")
    graph.add_edge("screen", "extract")
    graph.add_edge("extract", "discover_themes")
    graph.add_edge("discover_themes", "assign_themes")
    graph.add_edge("assign_themes", "build_synthesis")
    graph.add_edge("build_synthesis", "generate_review")
    graph.add_edge("generate_review", "audit_citations")
    graph.add_edge("audit_citations", "analyze_gaps")
    graph.add_conditional_edges("analyze_gaps", route_after_gap_analysis, {"supplement": "generate_supplemental_queries", "end": END})
    graph.add_edge("generate_supplemental_queries", "retrieve")
    return graph.compile()


def run_phase2(options: WorkflowOptions | None = None, topic: str | None = None) -> dict:
    """Run the graph and save a final state snapshot for reproducible handoff."""

    options = options or WorkflowOptions()
    phase1_dir = options.phase1_output_dir
    if topic is None and options.initial_retriever is None:
        topic, _ = load_phase1_papers(phase1_dir, include_priority_borderline=False)
    if not (topic or "").strip():
        raise ValueError("A non-empty topic is required for a new-topic workflow run.")
    lock_path = _acquire_run_lock(options.output_dir)
    bounded_rounds = max(0, min(options.max_refinement_rounds, 2))
    # One full pass has 14 nodes; the default LangGraph limit (25) is smaller
    # than a valid initial pass plus one empty supplemental pass.  This is a
    # guardrail, not a loop-control mechanism: route_after_gap_analysis still
    # determines termination.
    try:
        result = create_phase2_graph(options).invoke(
            {
                "topic": topic,
                "phase1_output_dir": str(phase1_dir),
                "output_dir": str(options.output_dir),
                "fetch_fulltext": options.fetch_fulltext,
                "max_refinement_rounds": bounded_rounds,
                "refinement_round": 0,
                "initial_queries": [],
                "organised_assignments": [],
                "screening_reassessments": options.manual_reassessments,
                "events": [], "errors": [], "no_new_papers": False,
            },
            {"recursion_limit": 14 * (bounded_rounds + 1) + 10},
        )
        write_json(options.output_dir / "phase2_run_state.json", result)
        return result
    finally:
        lock_path.unlink(missing_ok=True)
