from pathlib import Path

import pytest

from src.phase2.calibration import evaluate_gold_labels
from src.phase2.data import build_gold_template, load_all_screening_results, load_phase1_papers, to_paper_record


ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "outputs" / "phase2" / "phase1_input_snapshot"


def test_handoff_loads_confirmed_and_priority_papers():
    topic, papers = load_phase1_papers(SNAPSHOT)
    assert topic == "livestream e-commerce supply chain management"
    assert len(papers) == 16
    assert sum(paper.decision == "Include" for paper in papers) == 11
    assert sum(paper.decision == "Borderline" for paper in papers) == 5


def test_gold_template_is_blank_and_stratified_input_is_available(tmp_path):
    destination = tmp_path / "screening_gold.csv"
    count = build_gold_template(load_all_screening_results(SNAPSHOT), destination, sample_size=30)
    rows = destination.read_text(encoding="utf-8-sig").splitlines()
    assert count == 30
    assert len(rows) == 31
    assert all(row.endswith(",,,") for row in rows[1:])
    with pytest.raises(ValueError, match="blank/invalid human labels"):
        evaluate_gold_labels(destination, tmp_path / "metrics.json")


def test_normalisation_preserves_recovered_raw_provenance():
    record = to_paper_record({
        "paper_id": "P1", "title": "Paper", "raw": {"oa_pdf_url": "https://example.org/paper.pdf"},
    })
    assert record.raw["oa_pdf_url"] == "https://example.org/paper.pdf"
