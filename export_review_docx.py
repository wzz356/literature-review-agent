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


def markdown_to_docx(md_path: Path, docx_path: Path) -> Path:
    """Convert ``md_path`` to a Word document at ``docx_path``; return the path."""
    # Sanitize before splitlines: \x0b/\x0c are treated as line breaks by
    # str.splitlines() and would fragment paragraphs.
    text = _sanitize(md_path.read_text(encoding="utf-8"))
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
