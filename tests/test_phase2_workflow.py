from pathlib import Path

import pytest

from src.phase2.schemas import PaperRecord
from src.phase2.workflow import WorkflowOptions, _acquire_run_lock, create_phase2_graph, route_after_gap_analysis, run_phase2


ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "outputs" / "phase2" / "phase1_input_snapshot"


def test_gap_route_respects_new_paper_and_round_limits():
    assert route_after_gap_analysis({"coverage_gaps": [{}], "refinement_round": 0, "max_refinement_rounds": 1, "no_new_papers": False}) == "supplement"
    assert route_after_gap_analysis({"coverage_gaps": [{}], "refinement_round": 1, "max_refinement_rounds": 1, "no_new_papers": False}) == "end"
    assert route_after_gap_analysis({"coverage_gaps": [{}], "refinement_round": 0, "max_refinement_rounds": 1, "no_new_papers": True}) == "end"


def test_graph_exports_and_runs_offline_against_frozen_handoff(tmp_path):
    options = WorkflowOptions(phase1_output_dir=SNAPSHOT, output_dir=tmp_path / "phase2", max_refinement_rounds=0)
    graph = create_phase2_graph(options)
    assert "analyze_gaps" in graph.get_graph().draw_mermaid()
    result = run_phase2(options)
    assert len(result["selected_papers"]) == 11
    assert len(result["evidence_cards"]) == 11
    assert result["citation_audit"]["pass"]
    assert (tmp_path / "phase2" / "review_v1.md").exists()
    assert (tmp_path / "phase2" / "phase2_run_state.json").exists()


def test_one_empty_supplemental_round_terminates_cleanly(tmp_path):
    options = WorkflowOptions(phase1_output_dir=SNAPSHOT, output_dir=tmp_path / "phase2", max_refinement_rounds=1)
    result = run_phase2(options)
    assert result["refinement_round"] == 1
    assert result["no_new_papers"] is True
    assert any(event["node"] == "retrieve" and event["message"].startswith("Supplemental queries") for event in result["events"])


def test_supplemental_paper_runs_through_screen_and_evidence_pipeline(tmp_path):
    calls = []

    def retriever(queries):
        calls.extend(queries)
        return [PaperRecord(
            paper_id="supplemental:1", title="Supplemental livestream supply-chain coordination study",
            year=2025,
            abstract=("This study investigates livestream supply-chain coordination. "
                      "We use a simulation model. Results show a coordination effect."),
            source="openalex", retrieval_stages=["supplemental"],
        )]

    options = WorkflowOptions(
        phase1_output_dir=SNAPSHOT, output_dir=tmp_path / "phase2", max_refinement_rounds=1,
        supplemental_retriever=retriever, evidence_rescreener=lambda paper, document: "Include",
    )
    result = run_phase2(options)
    assert calls
    assert len(result["selected_papers"]) == 12
    assert any(card["paper_id"] == "supplemental:1" for card in result["evidence_cards"])
    assert result["screening_reassessments"][0]["paper_id"] == "supplemental:1"
    assert (tmp_path / "phase2" / "screening_v2_reassessments.json").exists()


def test_uncited_llm_review_falls_back_to_deterministic_draft(tmp_path):
    options = WorkflowOptions(
        phase1_output_dir=SNAPSHOT,
        output_dir=tmp_path / "phase2",
        max_refinement_rounds=0,
        review_writer=lambda *_: "This is an uncited model preamble rather than a review.",
    )

    result = run_phase2(options)

    assert result["review_text"].startswith("# Literature review:")
    assert any(
        error["node"] == "generate_review"
        and error["fallback"] == "deterministic"
        and "no valid internal paper citations" in error["message"]
        for error in result["errors"]
    )


def test_run_lock_prevents_overwriting_an_active_output_directory(tmp_path):
    output_dir = tmp_path / "phase2"
    lock = _acquire_run_lock(output_dir)

    with pytest.raises(RuntimeError, match="already owns"):
        _acquire_run_lock(output_dir)

    lock.unlink()
    _acquire_run_lock(output_dir).unlink()
