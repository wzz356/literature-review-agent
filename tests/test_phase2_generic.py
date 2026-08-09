from pathlib import Path

from src.phase2.gaps import analyse_gaps
from src.phase2.review import audit_citations
from src.phase2.schemas import EvidenceCard, PaperRecord
from src.phase2.workflow import WorkflowOptions, run_phase2


def _paper(number: int) -> PaperRecord:
    return PaperRecord(
        paper_id=f"generic:{number}",
        title=f"Graph neural networks for molecular property prediction {number}",
        authors=["Author"], year=2020 + number,
        abstract=(
            "This study investigates graph neural networks for molecular property prediction in drug discovery. "
            "We use a benchmark dataset and a comparative experiment. "
            "Results show that graph representations improve prediction performance under several evaluation settings. "
            "A limitation is the restricted benchmark coverage."
        ),
        source="openalex", evidence_available="title_and_abstract", retrieval_stages=["initial"],
        raw={"citation_count": number},
    )


def test_new_topic_runs_without_a_frozen_phase1_handoff(tmp_path):
    queries = [{
        "query_id": "IQ01", "query": "graph neural networks drug discovery", "query_type": "broad",
        "facet": "core concept", "purpose": "test", "generator": "test",
    }]
    options = WorkflowOptions(
        phase1_output_dir=tmp_path / "not-used",
        output_dir=tmp_path / "run",
        initial_query_generator=lambda topic: queries,
        initial_retriever=lambda topic, plan: [_paper(number) for number in range(1, 5)],
        evidence_rescreener=lambda paper, document: "Include",
        max_refinement_rounds=0,
    )

    result = run_phase2(options, topic="graph neural networks for drug discovery")

    assert len(result["candidate_papers"]) == 4
    assert len(result["selected_papers"]) == 4
    assert (tmp_path / "run" / "initial_queries.json").exists()
    assert (tmp_path / "run" / "initial_retrieval.json").exists()
    assert (tmp_path / "run" / "review_quality_audit.json").exists()
    assert result["citation_audit"]["pass"]
    assert result["citation_audit"]["structure"]["pass"]
    assert "## Conclusion and research agenda" in result["review_text"]


def test_generic_gap_queries_use_the_current_topic_not_livestream_defaults():
    papers = [_paper(1)]
    card = EvidenceCard(paper_id="generic:1", title=papers[0].title, evidence_source="abstract")
    gaps = analyse_gaps(papers, [card], [], [], topic="graph neural networks for drug discovery")

    assert gaps
    assert all("livestream" not in gap.recommended_search_direction.lower() for gap in gaps)
    assert any("graph neural networks" in gap.recommended_search_direction.lower() for gap in gaps)


def test_citation_audit_does_not_count_bibliography_labels_as_body_citations():
    paper = _paper(1)
    review = "# Draft\n\n## References\n\n- [P001] Author (2021). A paper.\n"

    audit = audit_citations(review, [paper])

    assert audit["citation_count"] == 0
    assert audit["uncited_retained_paper_ids"] == ["P001"]
