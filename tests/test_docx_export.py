"""Tests for the Markdown -> Word export utility (Personnel C)."""
from pathlib import Path

import pytest

docx = pytest.importorskip("docx", reason="python-docx not installed")

from export_review_docx import markdown_to_docx

SAMPLE_MD = """# Review title

## A theme

A paragraph with **bold text** and *italic text* in it.

- [P001] First reference entry.
- [P002] Second reference entry.

1. Numbered item one.

---

Closing paragraph.
"""


def test_markdown_to_docx_structure(tmp_path: Path):
    md = tmp_path / "review_v1.md"
    md.write_text(SAMPLE_MD, encoding="utf-8")
    out = markdown_to_docx(md, tmp_path / "review_v1.docx")

    document = docx.Document(out)
    by_style = {}
    for paragraph in document.paragraphs:
        by_style.setdefault(paragraph.style.name, []).append(paragraph.text)

    assert by_style["Heading 1"] == ["Review title"]
    assert by_style["Heading 2"] == ["A theme"]
    assert by_style["List Bullet"] == ["[P001] First reference entry.", "[P002] Second reference entry."]
    assert by_style["List Number"] == ["Numbered item one."]

    normal = document.paragraphs[2]
    bold_runs = [run.text for run in normal.runs if run.bold]
    italic_runs = [run.text for run in normal.runs if run.italic]
    assert bold_runs == ["bold text"]
    assert italic_runs == ["italic text"]


def test_control_characters_are_sanitized(tmp_path: Path):
    md = tmp_path / "r.md"
    md.write_text("# T\n\nEvidence with form feed\x0cand vertical tab\x0binside.\n", encoding="utf-8")
    out = markdown_to_docx(md, tmp_path / "r.docx")
    text = docx.Document(out).paragraphs[1].text
    assert "\x0c" not in text and "\x0b" not in text
    assert "form feed and vertical tab" in text


def test_cli_default_output_path(tmp_path: Path):
    from export_review_docx import main

    md = tmp_path / "review_v1.md"
    md.write_text("# T\n\nBody.\n", encoding="utf-8")
    assert main([str(md)]) == 0
    assert (tmp_path / "review_v1.docx").is_file()
