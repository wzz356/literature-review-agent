"""Citation-constrained academic review drafting and structural auditing."""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

from .data import write_json
from .schemas import EvidenceCard, PaperRecord, ReviewOutline, ReviewThemeSection, ThemeAssignment, ThemeDefinition, ThemeSynthesis


def display_ids(papers: list[PaperRecord]) -> dict[str, str]:
    return {paper.paper_id: f"P{number:03d}" for number, paper in enumerate(sorted(papers, key=lambda item: item.paper_id), start=1)}


def make_outline(topic: str, themes: list[ThemeDefinition], assignments: list[ThemeAssignment]) -> ReviewOutline:
    by_theme: dict[str, list[str]] = defaultdict(list)
    for assignment in assignments:
        by_theme[assignment.primary_theme_id].append(assignment.paper_id)
    sections = [ReviewThemeSection(
        theme_id=theme.theme_id,
        heading=theme.name,
        key_points=[theme.description, theme.distinction],
        paper_ids=by_theme[theme.theme_id],
    ) for theme in themes]
    return ReviewOutline(
        title=f"Literature review: {topic}",
        introduction_points=["Scope and retained-paper basis", "Theme-led analytical structure", "Evidence qualifications"],
        theme_sections=sections,
        conclusion_points=["Cross-theme synthesis", "Evidence-bounded gaps", "Research agenda"],
    )


def _citation(ids: list[str], labels: dict[str, str]) -> str:
    values = [labels[item] for item in ids if item in labels]
    return "[" + ", ".join(values) + "]" if values else ""


def _is_chinese(topic: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", topic))


def _compact(text: str, limit: int = 360) -> str:
    value = " ".join(text.split())
    return value if len(value) <= limit else value[: limit - 1].rstrip() + "…"


def _usable_source_sentence(text: str | None) -> bool:
    """Reject PDF debris before it reaches a reader-facing review paragraph."""

    if not text:
        return False
    value = " ".join(text.split())
    if not 45 <= len(value) <= 360:
        return False
    lower = value.lower()
    prohibited = ("http://", "https://", "table ", "figure ", "introduction ", "copyright", "[1]", "[2]")
    if any(token in lower for token in prohibited):
        return False
    if re.search(r"\[\d{1,3}\]", value):
        return False
    alpha = sum(char.isalpha() for char in value)
    return alpha / max(1, len(value)) >= 0.45


def _first_usable(values: list[str | None]) -> str | None:
    for value in values:
        if _usable_source_sentence(value):
            return _compact(value or "", 360)
    return None


def _core_topic_signals(topic: str) -> set[str]:
    """Return the central technical phrase signals for reader-facing quotes."""

    head = re.split(r"\s+for\s+", topic, maxsplit=1, flags=re.I)[0]
    words = re.findall(r"[A-Za-z][A-Za-z0-9-]{2,}", head.lower().replace("-", " "))
    signals = {word for word in words if word not in {"and", "the", "with", "using"}}
    acronym = "".join(word[0] for word in words)
    if len(acronym) >= 3:
        signals.add(acronym)
    return signals


def _on_topic(value: str | None, signals: set[str]) -> bool:
    if not value or not signals:
        return True
    lower = value.lower()
    return any(re.search(rf"\b{re.escape(signal)}\b", lower) for signal in signals)


def _representative_findings(cards: list[EvidenceCard], labels: dict[str, str], topic: str) -> list[str]:
    output = []
    signals = _core_topic_signals(topic)
    for card in cards:
        candidates = [value for value in [*card.main_findings, card.research_question] if _on_topic(value, signals)]
        finding = _first_usable(candidates)
        if finding:
            output.append(f"{finding} {_citation([card.paper_id], labels)}")
    return output


def _representative_methods(cards: list[EvidenceCard], labels: dict[str, str], topic: str) -> list[str]:
    output = []
    signals = _core_topic_signals(topic)
    for card in cards:
        candidates = [value for value in [card.method, card.data_or_sample] if _on_topic(value, signals)]
        method = _first_usable(candidates)
        if method:
            output.append(f"{method} {_citation([card.paper_id], labels)}")
    return output


def _reference_lines(papers: list[PaperRecord], labels: dict[str, str]) -> list[str]:
    lines: list[str] = []
    for paper in sorted(papers, key=lambda item: labels[item.paper_id]):
        author_text = ", ".join(paper.authors) or "Unknown author"
        venue_text = f". {paper.venue}" if paper.venue else ""
        year_text = str(paper.year) if paper.year else "n.d."
        doi_text = f" https://doi.org/{paper.doi}" if paper.doi else ""
        lines.append(f"- [{labels[paper.paper_id]}] {author_text} ({year_text}). {paper.title}{venue_text}.{doi_text}")
    return lines


def attach_verified_references(review_body: str, papers: list[PaperRecord]) -> str:
    """Append one canonical bibliography and remove any model-made reference list."""

    body = re.split(r"^##\s+References\s*$", review_body.strip(), maxsplit=1, flags=re.M)[0].rstrip()
    labels = display_ids(papers)
    return "\n".join([body, "", "## References", "", *_reference_lines(papers, labels)]) + "\n"


def _body_before_references(review_text: str) -> str:
    return re.split(r"^##\s+References\s*$", review_text, maxsplit=1, flags=re.M)[0]


def audit_review_structure(review_text: str, outline: ReviewOutline) -> dict:
    """Check that a draft reads like a review rather than a loose model reply."""

    body = _body_before_references(review_text)
    expected = [f"# {outline.title}", "## Introduction", *[f"## {section.heading}" for section in outline.theme_sections], "## Conclusion and research agenda"]
    missing = [heading for heading in expected if heading not in body]
    issues = []
    if missing:
        issues.append("Missing required headings: " + "; ".join(missing))
    if "## References" not in review_text:
        issues.append("Missing verified reference section.")
    for section in outline.theme_sections:
        marker = f"## {section.heading}"
        start = body.find(marker)
        if start < 0:
            continue
        next_positions = [body.find(f"## {next_section.heading}", start + len(marker)) for next_section in outline.theme_sections]
        next_positions += [body.find("## Conclusion and research agenda", start + len(marker))]
        end_candidates = [position for position in next_positions if position >= 0]
        section_text = body[start:min(end_candidates) if end_candidates else len(body)]
        if len(section_text.split()) < 55 and len(section_text) < 180:
            issues.append(f"Theme section is too short for synthesis: {section.heading}")
        if len(section.paper_ids) >= 2 and len(re.findall(r"\[P\d{3}(?:,\s*P\d{3})*\]", section_text)) < 2:
            issues.append(f"Theme section lacks distributed citations: {section.heading}")
    return {"pass": not issues, "issues": issues, "missing_headings": missing}


def render_review(topic: str, papers: list[PaperRecord], cards: list[EvidenceCard], outline: ReviewOutline, syntheses: list[ThemeSynthesis]) -> str:
    """Render a conservative but readable academic fallback draft.

    The local-model writer normally supplies richer prose.  This fallback is
    deliberately source-bounded, theme-led, and grammatical so a temporary
    model failure does not publish the old per-paper technical template.
    """

    labels = display_ids(papers)
    cards_by_id = {card.paper_id: card for card in cards}
    syntheses_by_theme = {item.theme_id: item for item in syntheses}
    chinese = _is_chinese(topic)
    if chinese:
        lines = [
            f"# {outline.title}", "", "## Introduction", "",
            f"本文基于 {len(papers)} 篇经筛选文献，对“{topic}”开展主题式综述。分析不按作者逐篇罗列，而是围绕文献在研究问题、证据与方法上的共同机制组织讨论；下文同时标注证据不足之处，以避免将检索结果误作确定结论。", "",
        ]
    else:
        lines = [
            f"# {outline.title}", "", "## Introduction", "",
            f"This review synthesises {len(papers)} retained studies on **{topic}**. Rather than reproducing paper-by-paper summaries, it organises the corpus around recurring research mechanisms, compares the available findings and methods, and keeps evidence limitations visible throughout.", "",
        ]
    for section in outline.theme_sections:
        section_cards = [cards_by_id[paper_id] for paper_id in section.paper_ids if paper_id in cards_by_id]
        study_word = "study" if len(section_cards) == 1 else "studies"
        citations = _citation([card.paper_id for card in section_cards], labels)
        findings = _representative_findings(section_cards, labels, topic)
        synthesis = syntheses_by_theme.get(section.theme_id)
        lines.extend([f"## {section.heading}", ""])
        if chinese:
            lines.extend([
                f"该主题由 {len(section_cards)} 篇文献构成，围绕“{section.heading}”讨论同一类研究问题。文献之间的共同性来自其研究机制，而非仅仅来自相同的检索词；因此，结论仍需结合具体场景与材料范围理解。 {citations}", "",
                (f"就可直接追溯的发现而言，相关研究呈现出相互补充的证据：{'；'.join(findings[:3])}" if findings else "现有记录中缺少足够完整、可读的结果性证据，因而本节仅保留主题范围，不据此作出实质性归纳。"), "",
            ])
            methods = _representative_methods(section_cards, labels, topic)
            if methods:
                lines.extend([f"方法层面，相关研究采用的路径并不完全一致：{'；'.join(methods[:3])}。这种差异提示比较结论时应区分研究设计和证据来源，而不宜直接将结果等同。", ""])
            if synthesis and synthesis.limitations:
                lines.extend([f"证据边界：{synthesis.limitations[0].text} {_citation(synthesis.limitations[0].supporting_paper_ids, labels)}", ""])
        else:
            lines.extend([
                f"This stream comprises {len(section_cards)} {study_word} addressing **{section.heading.lower()}**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. {citations}", "",
                (f"The directly traceable records provide complementary observations rather than one uniform result: {'; '.join(findings[:3])}" if findings else "The retained records do not contain enough complete, reader-ready result statements to justify a substantive synthesis beyond this thematic scope."), "",
            ])
            methods = _representative_methods(section_cards, labels, topic)
            if methods:
                lines.extend([f"The methodological record also warrants comparison: {'; '.join(methods[:3])} These differences caution against treating apparently similar findings as directly interchangeable.", ""])
            if synthesis and synthesis.limitations:
                lines.extend([f"Evidence qualification: {synthesis.limitations[0].text} {_citation(synthesis.limitations[0].supporting_paper_ids, labels)}", ""])
    if chinese:
        lines.extend([
            "## Conclusion and research agenda", "",
            "综合各主题可以看出，现有研究已从多个机制讨论该议题，但不同主题之间的证据密度、方法信息与全文可得性并不均衡。后续研究应优先补足证据薄弱主题，并在可比较的研究设计下检验不同场景中的差异；这些建议仅基于本次保留文献的覆盖情况，而非对领域作超出证据范围的预测。", "",
        ])
    else:
        lines.extend([
            "## Conclusion and research agenda", "",
            "Across the themes, the corpus documents several routes into the topic but provides uneven depth of evidence, methodological detail, and full-text availability. The most defensible agenda is therefore to strengthen thin themes and compare mechanisms across compatible designs, rather than infer a single general effect from heterogeneous studies.", "",
        ])
    return attach_verified_references("\n".join(lines), papers)


def make_bibtex(papers: list[PaperRecord]) -> str:
    labels = display_ids(papers)
    entries: list[str] = []
    for paper in sorted(papers, key=lambda item: labels[item.paper_id]):
        key = labels[paper.paper_id].lower()
        fields = {"title": paper.title, "author": " and ".join(paper.authors), "year": str(paper.year or "")}
        if paper.venue:
            fields["journal"] = paper.venue
        if paper.doi:
            fields["doi"] = paper.doi
        rendered = ",\n  ".join(f"{name} = {{{value}}}" for name, value in fields.items() if value)
        entries.append(f"@article{{{key},\n  {rendered}\n}}")
    return "\n\n".join(entries) + "\n"


def audit_citations(review_text: str, papers: list[PaperRecord]) -> dict:
    """Audit citations in the review body, never counting bibliography labels."""

    labels = display_ids(papers)
    allowed = set(labels.values())
    cited = re.findall(r"\[([^\]]+)\]", _body_before_references(review_text))
    citation_ids = [item.strip() for group in cited for item in group.split(",") if re.fullmatch(r"P\d{3}", item.strip())]
    invalid = sorted(set(citation_ids) - allowed)
    uncited = sorted(allowed - set(citation_ids))
    return {
        "citation_count": len(citation_ids),
        "unique_citation_ids": sorted(set(citation_ids)),
        "invalid_citation_ids": invalid,
        "uncited_retained_paper_ids": uncited,
        "citation_validity_rate": 1.0 if not citation_ids else (len(citation_ids) - len(invalid)) / len(citation_ids),
        "pass": not invalid,
    }


def write_review_bundle(output_dir: Path, outline: ReviewOutline, review_text: str, papers: list[PaperRecord]) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    review_text = attach_verified_references(review_text, papers)
    write_json(output_dir / "review_outline.json", outline.model_dump(mode="json"))
    (output_dir / "review_v1.md").write_text(review_text, encoding="utf-8", newline="\n")
    (output_dir / "references.bib").write_text(make_bibtex(papers), encoding="utf-8", newline="\n")
    audit = audit_citations(review_text, papers)
    structure = audit_review_structure(review_text, outline)
    audit["structure"] = structure
    write_json(output_dir / "citation_audit.json", audit)
    write_json(output_dir / "review_quality_audit.json", structure)
    return audit
