"""Phase 1 handoff loading, safe normalisation, and audit-file helpers."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

from .schemas import PaperRecord


PHASE1_SNAPSHOT_FILES = (
    "phase1_handoff.json",
    "screening_included_v1.json",
    "screening_results_v1.json",
    "followup_queries_v1.json",
)


def read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def freeze_phase1_input_snapshot(source_dir: Path, snapshot_dir: Path) -> dict:
    """Copy only the Phase 1 artifacts required by the current Phase 2 CLI.

    The manifest records SHA-256 hashes so cleanup of the old top-level output
    directory does not sacrifice reproducibility of the newest workflow.
    """

    snapshot_dir.mkdir(parents=True, exist_ok=True)
    manifest_files = []
    for filename in PHASE1_SNAPSHOT_FILES:
        source = source_dir / filename
        if not source.exists():
            raise FileNotFoundError(f"Cannot create snapshot; missing required Phase 1 artifact: {source}")
        destination = snapshot_dir / filename
        shutil.copy2(source, destination)
        manifest_files.append({
            "name": filename,
            "bytes": destination.stat().st_size,
            "sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
        })
    manifest = {
        "purpose": "Frozen Phase 1 inputs required for the retained Phase 2 workflow.",
        "source_directory": str(source_dir),
        "files": manifest_files,
    }
    write_json(snapshot_dir / "manifest.json", manifest)
    return manifest


def normalise_doi(value: str | None) -> str | None:
    if not value:
        return None
    value = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", value.strip(), flags=re.I)
    value = re.sub(r"^doi:\s*", "", value, flags=re.I).strip().lower()
    return value or None


def normalise_title(value: str | None) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", (value or "").lower())).strip()


def stable_paper_id(raw: dict[str, Any]) -> str:
    for key in ("paper_id", "doi", "id", "paperId"):
        value = raw.get(key)
        if value:
            return str(value).strip().lower()
    title_hash = hashlib.sha256(normalise_title(raw.get("title")).encode("utf-8")).hexdigest()[:16]
    return f"title:{title_hash}"


def to_paper_record(raw: dict[str, Any]) -> PaperRecord:
    """Map frozen Phase 1 records without discarding provenance fields."""

    authors = raw.get("authors") or []
    names = [item.get("name", "") if isinstance(item, dict) else str(item) for item in authors]
    known = {
        "paper_id", "title", "authors", "year", "abstract", "venue", "doi", "url", "source",
        "decision", "total_score", "evidence_available", "matched_queries", "retrieval_stages",
    }
    # Graph nodes serialise PaperRecord objects between steps.  Preserve that
    # existing provenance at the same level instead of creating ``raw.raw``;
    # PDF URLs recovered from OpenAlex must remain discoverable downstream.
    inherited_raw = raw.get("raw") if isinstance(raw.get("raw"), dict) else {}
    extra_raw = {key: value for key, value in raw.items() if key not in known | {"raw"}}
    return PaperRecord(
        paper_id=stable_paper_id(raw),
        title=(raw.get("title") or "Untitled paper").strip(),
        authors=[name.strip() for name in names if name and name.strip()],
        year=raw.get("year"),
        abstract=raw.get("abstract") or None,
        venue=raw.get("venue") or None,
        doi=normalise_doi(raw.get("doi")),
        url=raw.get("url") or None,
        source=raw.get("source") or None,
        decision=raw.get("decision") or None,
        total_score=raw.get("total_score"),
        evidence_available=raw.get("evidence_available") or None,
        matched_queries=list(raw.get("matched_queries") or []),
        retrieval_stages=list(raw.get("retrieval_stages") or []),
        raw={**inherited_raw, **extra_raw},
    )


def papers_from_payload(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("papers", "results", "confirmed_include", "priority_borderline_title_only"):
            if isinstance(payload.get(key), list):
                return payload[key]
    return []


def load_phase1_papers(phase1_output_dir: Path, include_priority_borderline: bool = True) -> tuple[str, list[PaperRecord]]:
    """Load confirmed papers and, optionally, the five papers needing evidence recovery.

    Priority-borderline records stay clearly marked as ``Borderline``.  Later
    nodes never silently promote them to final review papers.
    """

    handoff_path = phase1_output_dir / "phase1_handoff.json"
    if not handoff_path.exists():
        raise FileNotFoundError(f"Missing Phase 1 handoff: {handoff_path}")
    handoff = read_json(handoff_path)
    topic = str(handoff.get("research_topic") or "").strip()
    included = papers_from_payload(read_json(phase1_output_dir / "screening_included_v1.json"))
    records = [to_paper_record(paper) for paper in included]
    if include_priority_borderline:
        priority = handoff.get("priority_borderline_title_only") or []
        # The handoff's compact priority list intentionally omits the repeated
        # ``decision`` field.  Restore its documented status at this boundary
        # so Phase 2 can recover evidence without silently promoting it.
        priority_records = []
        for paper in priority:
            enriched = dict(paper)
            enriched.setdefault("decision", "Borderline")
            enriched.setdefault("evidence_available", "title_only")
            priority_records.append(to_paper_record(enriched))
        records.extend(priority_records)
    return topic, deduplicate_papers(records)


def load_all_screening_results(phase1_output_dir: Path) -> list[PaperRecord]:
    return [to_paper_record(item) for item in papers_from_payload(read_json(phase1_output_dir / "screening_results_v1.json"))]


def deduplicate_papers(papers: Iterable[PaperRecord]) -> list[PaperRecord]:
    """Merge same DOI/title records while retaining the richest representation."""

    selected: dict[str, PaperRecord] = {}
    seen_titles: dict[str, str] = {}
    for paper in papers:
        key = f"doi:{paper.doi}" if paper.doi else f"id:{paper.paper_id}"
        title_key = normalise_title(paper.title)
        if key not in selected and title_key in seen_titles:
            key = seen_titles[title_key]
        previous = selected.get(key)
        if previous is None or len(paper.abstract or "") > len(previous.abstract or ""):
            selected[key] = paper
        seen_titles[title_key] = key
    return list(selected.values())


def build_gold_template(papers: list[PaperRecord], destination: Path, sample_size: int = 36) -> int:
    """Produce a deterministic, stratified *blank* human-annotation template."""

    if sample_size < 1:
        raise ValueError("sample_size must be positive")
    strata: dict[str, list[PaperRecord]] = defaultdict(list)
    for paper in papers:
        score = paper.total_score if paper.total_score is not None else -1
        evidence = "abstract" if paper.abstract else "title_only"
        strata[f"{paper.decision or 'Unknown'}|{score // 2}|{evidence}"].append(paper)

    ordered = [paper for group in sorted(strata.values(), key=lambda rows: rows[0].paper_id) for paper in sorted(group, key=lambda p: p.paper_id)]
    sample = ordered[:min(sample_size, len(ordered))]
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=[
            "paper_id", "title", "year", "source", "phase1_decision", "phase1_total_score",
            "evidence_available", "human_label", "human_reason", "confidence", "notes",
        ])
        writer.writeheader()
        for paper in sample:
            writer.writerow({
                "paper_id": paper.paper_id,
                "title": paper.title,
                "year": paper.year or "",
                "source": paper.source or "",
                "phase1_decision": paper.decision or "",
                "phase1_total_score": paper.total_score if paper.total_score is not None else "",
                "evidence_available": paper.evidence_available or ("title_and_abstract" if paper.abstract else "title_only"),
                "human_label": "",
                "human_reason": "",
                "confidence": "",
                "notes": "",
            })
    return len(sample)
