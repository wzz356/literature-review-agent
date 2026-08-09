"""Topic-independent, evidence-card-only theme discovery and synthesis."""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict

from .schemas import EvidenceCard, SynthesisClaim, ThemeAssignment, ThemeDefinition, ThemeSynthesis


_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9-]{2,}|[\u4e00-\u9fff]{2,}")
_STOP_WORDS = {
    "about", "across", "among", "analysis", "and", "approach", "based", "between", "could", "data", "findings",
    "for", "from", "generation", "have", "into", "large", "language", "method", "methods", "model", "models", "paper", "research", "results", "show", "study",
    "that", "the", "their", "these", "this", "using", "with", "影响", "分析", "方法", "数据", "模型",
    "研究", "结果", "通过", "进行", "以及", "相关", "文献", "问题",
}
_MECHANISM_CATALOG = {
    "system_design": {
        "name": "System design and core mechanisms",
        "signals": ("architecture", "component", "framework", "mechanism", "pipeline", "retrieval", "rag", "workflow"),
    },
    "evaluation": {
        "name": "Evaluation, benchmarking, and performance",
        "signals": ("accuracy", "benchmark", "evaluation", "metric", "performance", "test", "validation"),
    },
    "application": {
        "name": "Application contexts and task adaptation",
        "signals": ("application", "clinical", "deployment", "healthcare", "patient", "practice", "setting", "task"),
    },
    "governance": {
        "name": "Safety, privacy, and governance",
        "signals": ("bias", "ethics", "governance", "harm", "privacy", "regulation", "risk", "safety", "trust"),
    },
    "methodology": {
        "name": "Research methods and evidence bases",
        "signals": ("case study", "dataset", "experiment", "interview", "review", "sample", "survey"),
    },
}


def card_text(card: EvidenceCard) -> str:
    return " ".join([
        card.title, card.research_question or "", card.method or "", card.data_or_sample or "", *card.main_findings,
    ]).lower()


def _tokens(text: str) -> set[str]:
    return {token.lower() for token in _TOKEN_RE.findall(text) if token.lower() not in _STOP_WORDS}


def _topic_tokens(topic: str) -> set[str]:
    return _tokens(topic)


def _seed_terms(cards: list[EvidenceCard], topic: str) -> list[str]:
    """Find repeated content words without imposing a domain-specific catalog."""

    topic_terms = _topic_tokens(topic)
    frequencies: Counter[str] = Counter()
    title_frequencies: Counter[str] = Counter()
    for card in cards:
        values = _tokens(card_text(card)) - topic_terms
        frequencies.update(values)
        title_frequencies.update(_tokens(card.title) - topic_terms)
    minimum = 2 if len(cards) >= 4 else 1
    ranked = sorted(
        (term for term, count in frequencies.items() if count >= minimum),
        key=lambda term: (title_frequencies[term], frequencies[term], len(term), term),
        reverse=True,
    )
    return ranked[:6]


def _theme_id(term: str, used: set[str]) -> str:
    base = re.sub(r"[^a-z0-9]+", "_", term.lower()).strip("_") or "context"
    candidate = f"theme_{base}"
    number = 2
    while candidate in used:
        candidate = f"theme_{base}_{number}"
        number += 1
    used.add(candidate)
    return candidate


def _title_case(term: str) -> str:
    return term if re.search(r"[\u4e00-\u9fff]", term) else term.replace("-", " ").title()


def _catalog_themes(cards: list[EvidenceCard]) -> list[ThemeDefinition]:
    """Use cross-domain research mechanisms before raw word-frequency themes.

    The catalog is deliberately about analytical roles (design, evaluation,
    application, governance, method), not about any particular research
    domain.  It prevents high-frequency glue words or a paper type such as
    "review" from becoming the title of a literature-review section.
    """

    matches: dict[str, list[EvidenceCard]] = defaultdict(list)
    for card in cards:
        text = card_text(card)
        ranked = sorted(
            ((theme_id, sum(signal in text for signal in spec["signals"])) for theme_id, spec in _MECHANISM_CATALOG.items()),
            key=lambda item: (item[1], item[0]), reverse=True,
        )
        if ranked[0][1] > 0:
            matches[ranked[0][0]].append(card)
    if len(matches) < 3:
        return []
    themes = []
    for theme_id, cards_in_theme in sorted(matches.items(), key=lambda item: (-len(item[1]), item[0])):
        spec = _MECHANISM_CATALOG[theme_id]
        themes.append(ThemeDefinition(
            theme_id=f"theme_{theme_id}", name=spec["name"],
            description=f"Studies grouped by a shared analytical role in the corpus. Signals: {', '.join(spec['signals'])}.",
            inclusion_rule=f"Assign when the evidence card directly addresses one or more of: {', '.join(spec['signals'])}.",
            exclusion_rule="Do not assign solely because the paper shares a broad topic word or appears in the same search result.",
            representative_paper_ids=[card.paper_id for card in cards_in_theme[:3]],
            distinction="This cross-domain theme identifies an evidence-backed research role rather than a generic high-frequency word.",
        ))
    return themes


def discover_themes(cards: list[EvidenceCard], topic: str = "") -> list[ThemeDefinition]:
    """Discover up to six lexical evidence themes for the current topic.

    The function intentionally does not carry a livestream-commerce taxonomy.
    If a small or homogeneous corpus cannot support three defensible themes, it
    returns fewer themes and lets the gap-analysis node record that limitation
    instead of inventing categories merely to meet a target count.
    """

    if not cards:
        return []
    catalog_themes = _catalog_themes(cards)
    if catalog_themes:
        return catalog_themes
    target_count = min(6, max(1, min(len(cards), max(3, round(math.sqrt(len(cards)))))))
    seeds = _seed_terms(cards, topic)
    if not seeds:
        seeds = ["contextual evidence"]
    seeds = seeds[:target_count]
    grouped: dict[str, list[str]] = defaultdict(list)
    for card in cards:
        tokens = _tokens(card_text(card))
        ranked = sorted(seeds, key=lambda seed: (seed in tokens, sum(seed in finding.lower() for finding in card.main_findings), seed), reverse=True)
        grouped[ranked[0]].append(card.paper_id)
    # Empty seed categories are not themes.  If the corpus is too homogeneous,
    # make that visible as one broader theme rather than arbitrary partitions.
    used: set[str] = set()
    themes: list[ThemeDefinition] = []
    for term, paper_ids in sorted(grouped.items(), key=lambda item: (-len(item[1]), item[0])):
        label = _title_case(term)
        themes.append(ThemeDefinition(
            theme_id=_theme_id(term, used),
            name=f"{label}: research mechanisms and evidence",
            description=f"Studies whose extracted questions, methods, or findings repeatedly foreground '{label}'.",
            inclusion_rule=f"Assign when the evidence card explicitly contains the recurring concept '{term}' in its title, question, method, or finding.",
            exclusion_rule="Do not assign solely because a paper was returned by the same database query.",
            representative_paper_ids=paper_ids[:3],
            distinction="This theme is induced from repeated evidence-card language for the current topic, not from a fixed domain taxonomy.",
        ))
    return themes


def _theme_terms(theme: ThemeDefinition) -> list[str]:
    signals = re.search(r"Signals:\s*(.+?)\.", theme.description)
    if signals:
        return [value.strip().lower() for value in signals.group(1).split(",") if value.strip()]
    match = re.search(r"'(.*?)'", theme.description)
    if match:
        return [match.group(1).lower()]
    return [theme.name.lower().split(":", 1)[0]]


def assign_themes(cards: list[EvidenceCard], themes: list[ThemeDefinition]) -> list[ThemeAssignment]:
    if not themes:
        return []
    assignments: list[ThemeAssignment] = []
    for card in cards:
        text = card_text(card)
        scored = sorted(
            ((theme, sum(text.count(term) for term in _theme_terms(theme))) for theme in themes),
            key=lambda item: (item[1], item[0].theme_id), reverse=True,
        )
        primary, score = scored[0]
        secondary = [theme.theme_id for theme, value in scored[1:] if value > 0]
        terms = _theme_terms(primary)
        matched = [term for term in terms if term in text]
        evidence = "title/question/finding" if matched else "corpus-level contextual fit"
        assignments.append(ThemeAssignment(
            paper_id=card.paper_id,
            primary_theme_id=primary.theme_id,
            secondary_theme_ids=secondary,
            reason=f"Assigned through {evidence} around the analytical signals: {', '.join(matched or terms[:1])}.",
            confidence="high" if score >= 2 and card.evidence_source == "fulltext" else "medium" if score else "low",
        ))
    return assignments


def validate_assignments(cards: list[EvidenceCard], themes: list[ThemeDefinition], assignments: list[ThemeAssignment]) -> list[str]:
    ids = {theme.theme_id for theme in themes}
    by_paper = {assignment.paper_id: assignment for assignment in assignments}
    errors = []
    for card in cards:
        assignment = by_paper.get(card.paper_id)
        if assignment is None:
            errors.append(f"Missing primary theme for {card.paper_id}")
        elif assignment.primary_theme_id not in ids or not set(assignment.secondary_theme_ids).issubset(ids):
            errors.append(f"Invalid theme ID for {card.paper_id}")
    return errors


def build_synthesis(cards: list[EvidenceCard], assignments: list[ThemeAssignment]) -> list[ThemeSynthesis]:
    cards_by_id = {card.paper_id: card for card in cards}
    grouped: dict[str, list[EvidenceCard]] = defaultdict(list)
    for assignment in assignments:
        if assignment.paper_id in cards_by_id:
            grouped[assignment.primary_theme_id].append(cards_by_id[assignment.paper_id])
    output: list[ThemeSynthesis] = []
    for theme_id, theme_cards in grouped.items():
        ids = [card.paper_id for card in theme_cards]
        method_ids = [card.paper_id for card in theme_cards if card.method]
        finding_ids = [card.paper_id for card in theme_cards if card.main_findings]
        incomplete_ids = [card.paper_id for card in theme_cards if card.missing_fields or card.evidence_source != "fulltext"]
        output.append(ThemeSynthesis(
            theme_id=theme_id,
            consensus=[SynthesisClaim(
                text="The grouped studies address a shared mechanism, but substantive consensus must be read from the cited findings rather than inferred from retrieval membership.",
                supporting_paper_ids=finding_ids or ids,
            )] if len(ids) >= 2 else [],
            disagreements=[SynthesisClaim(
                text="The available findings should be compared for differences in focal setting, outcome, and stated boundary conditions; the corpus does not justify collapsing them into a single effect.",
                supporting_paper_ids=finding_ids,
            )] if len(finding_ids) >= 2 else [],
            method_differences=[SynthesisClaim(
                text="Method statements are retained to support comparison of how this mechanism has been investigated.",
                supporting_paper_ids=method_ids,
            )] if method_ids else [],
            evolution=[],
            limitations=[SynthesisClaim(
                text="Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison.",
                supporting_paper_ids=incomplete_ids,
            )] if incomplete_ids else [],
            research_gaps=[SynthesisClaim(
                text="This theme has fewer than three primary studies and needs targeted supplementary retrieval before strong generalisation.",
                supporting_paper_ids=ids,
            )] if len(ids) < 3 else [],
        ))
    return sorted(output, key=lambda item: item.theme_id)
