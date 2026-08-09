"""Export a generated Markdown literature review to a Word (.docx) document.

Personnel C delivery utility — converts a run directory's ``review_v1.md`` (or any
Markdown file using the same subset) into a Word document for submission or
further editing. Does not touch the pipeline; purely a post-hoc export.

Supported Markdown subset (everything the review writer emits):
  - ATX headings: ``#`` .. ``####`` -> Word Heading 1..4
  - paragraphs separated by blank lines
  - inline ``**bold**`` and ``*italic``
  - bullet lists (``- ``) and numbered lists (``1. ``)
  - horizontal rules (``---``) are rendered as a thin separator paragraph

The output is styled as an academic paper: A4 with 2.54 cm margins, Times New
Roman 12 pt body (宋体 for CJK), 1.5 line spacing, justified paragraphs with
first-line indent, black bold headings, hanging indents for reference lists,
and centred page numbers in the footer.

Citations are renumbered for the Word version only: the internal ``[Pxxx]``
traceability keys are mapped to sequential numeric citations ``[1]``, ``[2]``
... following the order of the reference list (GB/T 7714 style); multi-key
groups are sorted ascending. The Markdown source keeps its ``[Pxxx]`` keys so
the citation audit remains reproducible.

Usage:
    python export_review_docx.py <input.md> [-o OUTPUT.docx]

Default output path: the input path with the extension changed to ``.docx``.
Requires ``python-docx`` (see requirements.txt).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
except ImportError:  # pragma: no cover - friendly CLI failure
    sys.exit("python-docx is not installed; run: pip install python-docx")

_HEADING_RE = re.compile(r"^(#{1,4})\s+(.*)$")
_BULLET_RE = re.compile(r"^\s*[-*]\s+(.*)$")
_NUMBERED_RE = re.compile(r"^\s*\d+\.\s+(.*)$")
_RULE_RE = re.compile(r"^\s*(?:---|\*\*\*|___)\s*$")
_INLINE_RE = re.compile(r"(\*\*.+?\*\*|\*.+?\*)")
# Control characters (e.g. form feeds from PDF-extracted evidence spans) are not
# XML-compatible and would make python-docx raise; replace them with a space.
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def _sanitize(text: str) -> str:
    return _CONTROL_RE.sub(" ", text)


_PKEY_GROUP_RE = re.compile(r"\[((?:P\d{3})(?:\s*,\s*P\d{3})*)\]")
_REF_ENTRY_RE = re.compile(r"^(\s*[-*]\s+)\[(P\d{3})\]")
_PKEY_RE = re.compile(r"P\d{3}")


def renumber_citations(text: str) -> str:
    """Map internal [Pxxx] keys to sequential [n] citations for the Word export.

    Numbering follows the order of entries in the reference list; keys absent
    from the list fall back to order of first appearance in the text.
    """
    order: list[str] = []
    for line in text.splitlines():
        entry = _REF_ENTRY_RE.match(line)
        if entry and entry.group(2) not in order:
            order.append(entry.group(2))
    if not order:
        for group in _PKEY_GROUP_RE.finditer(text):
            for key in _PKEY_RE.findall(group.group(1)):
                if key not in order:
                    order.append(key)
    mapping = {key: index + 1 for index, key in enumerate(order)}

    def replace_group(match: re.Match) -> str:
        numbers = sorted(mapping[key] for key in _PKEY_RE.findall(match.group(1)) if key in mapping)
        if not numbers:
            return match.group(0)
        return "[" + ", ".join(str(number) for number in numbers) + "]"

    def replace_entry(match: re.Match) -> str:
        return f"{match.group(1)}[{mapping[match.group(2)]}]"

    lines = [_REF_ENTRY_RE.sub(replace_entry, line) for line in text.splitlines()]
    return _PKEY_GROUP_RE.sub(replace_group, "\n".join(lines))


def _add_inline(paragraph, text: str) -> None:
    """Add text to a paragraph, honouring **bold** and *italic* spans."""
    for chunk in _INLINE_RE.split(_sanitize(text)):
        if not chunk:
            continue
        if chunk.startswith("**") and chunk.endswith("**") and len(chunk) > 4:
            paragraph.add_run(chunk[2:-2]).bold = True
        elif chunk.startswith("*") and chunk.endswith("*") and len(chunk) > 2:
            paragraph.add_run(chunk[1:-1]).italic = True
        else:
            paragraph.add_run(chunk)


_ASCII_FONT = "Times New Roman"
_EAST_ASIA_FONT = "宋体"
_BLACK = RGBColor(0, 0, 0)


def _style_font(style, size_pt: float, bold: bool) -> None:
    """Force a style to the academic font set (heading styles default to blue Calibri)."""
    font = style.font
    font.name = _ASCII_FONT
    font.size = Pt(size_pt)
    font.bold = bold
    font.color.rgb = _BLACK
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), _ASCII_FONT)
    rfonts.set(qn("w:hAnsi"), _ASCII_FONT)
    rfonts.set(qn("w:eastAsia"), _EAST_ASIA_FONT)


def _add_page_number(document) -> None:
    """Centred PAGE field in the footer."""
    footer_paragraph = document.sections[0].footer.paragraphs[0]
    footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer_paragraph._p.append(field)


def apply_academic_style(document) -> None:
    """Apply academic-paper formatting to every style the converter emits."""
    section = document.sections[0]
    section.page_width, section.page_height = Cm(21.0), Cm(29.7)  # A4
    for side in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(section, side, Cm(2.54))

    normal = document.styles["Normal"]
    _style_font(normal, 12, bold=False)
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.first_line_indent = Cm(0.74)  # two-character indent
    pf.space_before, pf.space_after = Pt(0), Pt(0)

    headings = {"Heading 1": (16, True), "Heading 2": (14, True),
                "Heading 3": (12, True), "Heading 4": (12, True)}
    for name, (size, bold) in headings.items():
        style = document.styles[name]
        _style_font(style, size, bold)
        hpf = style.paragraph_format
        hpf.first_line_indent = Cm(0)
        hpf.space_before, hpf.space_after = Pt(12), Pt(6)
        hpf.line_spacing = 1.5
    # Level 1 is the review title: centred.
    document.styles["Heading 1"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for name in ("List Bullet", "List Number"):
        style = document.styles[name]
        _style_font(style, 12, bold=False)
        lpf = style.paragraph_format
        lpf.line_spacing = 1.5
        # Hanging indent so wrapped reference entries align after the marker.
        lpf.left_indent = Cm(0.74)
        lpf.first_line_indent = Cm(-0.74)
        lpf.space_before, lpf.space_after = Pt(0), Pt(0)

    _add_page_number(document)


def markdown_to_docx(md_path: Path, docx_path: Path) -> Path:
    """Convert ``md_path`` to a Word document at ``docx_path``; return the path."""
    # Sanitize before splitlines: \x0b/\x0c are treated as line breaks by
    # str.splitlines() and would fragment paragraphs.
    text = renumber_citations(_sanitize(md_path.read_text(encoding="utf-8")))
    document = Document()

    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if not line.strip():
            continue

        heading = _HEADING_RE.match(line)
        if heading:
            level = len(heading.group(1))
            # python-docx supports Heading 1..9; our subset only emits 1..4.
            document.add_heading(_sanitize(heading.group(2).strip()), level=level)
            continue

        if _RULE_RE.match(line):
            document.add_paragraph("―" * 20)
            continue

        bullet = _BULLET_RE.match(line)
        if bullet:
            _add_inline(document.add_paragraph(style="List Bullet"), bullet.group(1))
            continue

        numbered = _NUMBERED_RE.match(line)
        if numbered:
            _add_inline(document.add_paragraph(style="List Number"), numbered.group(1))
            continue

        _add_inline(document.add_paragraph(), line)

    apply_academic_style(document)
    docx_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(docx_path)
    return docx_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export a Markdown review to Word (.docx).")
    parser.add_argument("input", type=Path, help="Markdown file, e.g. outputs/runs/<run>/review_v1.md")
    parser.add_argument("-o", "--output", type=Path, default=None,
                        help="Output .docx path (default: same name/location as input)")
    args = parser.parse_args(argv)

    if not args.input.is_file():
        parser.error(f"input file not found: {args.input}")
    output = args.output or args.input.with_suffix(".docx")
    result = markdown_to_docx(args.input, output)
    print(f"Word document written: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
