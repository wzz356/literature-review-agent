from src.phase2.extraction import extract_evidence_card, merge_partial_extractions
from src.phase2.schemas import DocumentChunk, EvidenceCard, FullTextRecord, PaperRecord, SupportingSpan


def test_extractive_card_keeps_only_source_sentences():
    paper = PaperRecord(paper_id="P1", title="A livestream supply-chain study")
    record = FullTextRecord(
        paper_id="P1", evidence_source="fulltext",
        chunks=[DocumentChunk(
            paper_id="P1", chunk_id="P1:c1", section="abstract", page_start=1, page_end=1,
            text=("This study investigates livestream supply-chain coordination. "
                  "We use a survey method and data from 120 retailers. "
                  "Results show that information sharing improves coordination. "
                  "A limitation is the single-country sample."),
        )],
    )
    card = extract_evidence_card(paper, record)
    assert card.research_question and "investigates" in card.research_question
    assert card.main_findings and "Results show" in card.main_findings[0]
    assert card.limitations and "limitation" in card.limitations[0].lower()
    assert all(span.text in record.chunks[0].text or span.section == "metadata" for span in card.supporting_spans)


def test_merge_flags_conflicting_partial_extractions():
    base = dict(paper_id="P1", title="Paper", evidence_source="abstract")
    first = EvidenceCard(**base, method="We use a survey.", supporting_spans=[SupportingSpan(field="method", text="We use a survey.")])
    second = EvidenceCard(**base, method="We use a simulation.", supporting_spans=[SupportingSpan(field="method", text="We use a simulation.")])
    merged = merge_partial_extractions([first, second])
    assert merged.confidence == "low"
    assert any(field.startswith("conflicting_partial_fields") for field in merged.missing_fields)


def test_extractive_card_keeps_a_grounded_finding_when_abstract_uses_no_result_keyword():
    paper = PaperRecord(paper_id="P2", title="An operations study")
    record = FullTextRecord(
        paper_id="P2", evidence_source="abstract",
        chunks=[DocumentChunk(
            paper_id="P2", chunk_id="P2:abstract", section="abstract",
            text="This paper maps operational mechanisms in livestream retailing. The analysis contributes a reusable decision framework.",
        )],
    )

    card = extract_evidence_card(paper, record)

    assert card.main_findings == ["The analysis contributes a reusable decision framework."]
    assert any(span.field == "main_finding" and span.text == card.main_findings[0] for span in card.supporting_spans)
