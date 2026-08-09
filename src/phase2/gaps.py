"""Rule-first coverage-gap detection and duplicate-safe supplemental queries."""

from __future__ import annotations

from collections import Counter, defaultdict

from .data import normalise_title
from .schemas import CoverageGap, EvidenceCard, PaperRecord, SupplementalQuery, ThemeAssignment, ThemeDefinition


def analyse_gaps(
    papers: list[PaperRecord], cards: list[EvidenceCard], themes: list[ThemeDefinition], assignments: list[ThemeAssignment], topic: str = "",
) -> list[CoverageGap]:
    counts = Counter(assignment.primary_theme_id for assignment in assignments)
    cards_by_id = {card.paper_id: card for card in cards}
    gaps: list[CoverageGap] = []
    for theme in themes:
        paper_ids = [assignment.paper_id for assignment in assignments if assignment.primary_theme_id == theme.theme_id]
        if len(paper_ids) < 3:
            gaps.append(CoverageGap(
                gap_id=f"gap:thin:{theme.theme_id}", gap_type="thin_theme", affected_theme_ids=[theme.theme_id], severity="high" if len(paper_ids) < 2 else "medium",
                description=f"Theme '{theme.name}' has {len(paper_ids)} primary paper(s); the plan requires at least three for reliable synthesis.",
                recommended_search_direction=f"{topic} {theme.name} empirical or analytical study".strip(),
            ))
        weak_evidence = [paper_id for paper_id in paper_ids if cards_by_id[paper_id].evidence_source != "fulltext"]
        if paper_ids and len(weak_evidence) / len(paper_ids) >= 0.5:
            gaps.append(CoverageGap(
                gap_id=f"gap:evidence:{theme.theme_id}", gap_type="missing_evidence", affected_theme_ids=[theme.theme_id], severity="high",
                description=f"{len(weak_evidence)}/{len(paper_ids)} papers in '{theme.name}' lack parsed full text.",
                recommended_search_direction=f"open access PDF {topic} {theme.name}".strip(),
            ))
        methods = [cards_by_id[paper_id].method for paper_id in paper_ids if cards_by_id[paper_id].method]
        if paper_ids and len(methods) <= 1:
            gaps.append(CoverageGap(
                gap_id=f"gap:methods:{theme.theme_id}", gap_type="limited_methods", affected_theme_ids=[theme.theme_id], severity="medium",
                description=f"Theme '{theme.name}' has at most one extractable method statement.",
                recommended_search_direction=f"{topic} {theme.name} method model survey case study".strip(),
            ))
    recent = [paper for paper in papers if paper.year and paper.year >= 2023]
    if len(recent) < 3:
        gaps.append(CoverageGap(
            gap_id="gap:recent", gap_type="insufficient_recent_work", affected_theme_ids=[theme.theme_id for theme in themes], severity="medium",
            description=f"Only {len(recent)} retained papers are dated 2023 or later.",
            recommended_search_direction=f"{topic} 2023 2024 2025".strip(),
        ))
    return gaps


def generate_supplemental_queries(gaps: list[CoverageGap], existing_queries: list[str], maximum: int = 4) -> list[SupplementalQuery]:
    """Map high-priority gaps to new, normalised queries with parent IDs."""

    seen = {normalise_title(query) for query in existing_queries}
    output: list[SupplementalQuery] = []
    for gap in sorted(gaps, key=lambda item: ({"high": 0, "medium": 1, "low": 2}[item.severity], item.gap_id)):
        query = gap.recommended_search_direction
        key = normalise_title(query)
        if key in seen:
            continue
        seen.add(key)
        output.append(SupplementalQuery(
            query_id=f"SQ{len(output) + 1:02d}", query=query, parent_gap_id=gap.gap_id,
            purpose=f"Address {gap.gap_type}: {gap.description}",
        ))
        if len(output) >= maximum:
            break
    return output
