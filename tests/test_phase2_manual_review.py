import csv

import pytest

from src.phase2.manual_review import load_manual_reassessments


FIELDS = [
    "paper_id", "evidence_source", "direct_topic_relevance", "scope_match",
    "review_usefulness", "screening_decision", "screening_reason", "reviewer",
]


def write_queue(path, row):
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerow(row)


def test_completed_manual_rescreen_is_validated_and_loaded(tmp_path):
    path = tmp_path / "queue.csv"
    write_queue(path, {
        "paper_id": "P1", "evidence_source": "abstract", "direct_topic_relevance": "3",
        "scope_match": "2", "review_usefulness": "2", "screening_decision": "Include",
        "screening_reason": "Direct mechanism and usable abstract.", "reviewer": "reviewer-a",
    })
    assessments = load_manual_reassessments([path])
    assert assessments[0].total_score == 7
    assert assessments[0].decision == "Include"
    assert assessments[0].assessment_mode == "manual"


def test_manual_rescreen_cannot_override_frozen_threshold(tmp_path):
    path = tmp_path / "queue.csv"
    write_queue(path, {
        "paper_id": "P1", "evidence_source": "abstract", "direct_topic_relevance": "1",
        "scope_match": "3", "review_usefulness": "3", "screening_decision": "Include",
        "screening_reason": "Invalid override.", "reviewer": "reviewer-a",
    })
    with pytest.raises(ValueError, match="conflicts with the frozen rule"):
        load_manual_reassessments([path])
