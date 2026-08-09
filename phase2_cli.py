"""Command-line entry point for the generic literature-review workflow."""

from __future__ import annotations

import argparse
import re
from datetime import datetime
from pathlib import Path

from src.phase2.calibration import evaluate_gold_labels
from src.phase2.data import build_gold_template, freeze_phase1_input_snapshot, load_all_screening_results, load_phase1_papers
from src.phase2.intake import make_rule_based_rescreener, retrieve_initial_candidates
from src.phase2.llm import make_evidence_aware_rescreener, make_generic_evidence_rescreener, make_llm_evidence_extractor, make_llm_query_generator, make_llm_review_writer, make_llm_theme_organizer
from src.phase2.manual_review import load_manual_reassessments
from src.phase2.retrieval import openalex_supplemental_retriever
from src.phase2.workflow import WorkflowOptions, create_phase2_graph, run_phase2


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run or evaluate the Phase 2 literature-review workflow.")
    parser.add_argument("--phase1-output-dir", type=Path, default=Path("outputs/phase2/phase1_input_snapshot"), help="Directory containing the retained frozen Phase 1 input snapshot.")
    parser.add_argument("--output-dir", type=Path, help="Directory for new artifacts. New-topic runs otherwise receive a unique outputs/runs/ directory.")
    parser.add_argument("--freeze-phase1-input", action="store_true", help="Create/update the retained Phase 1 input snapshot before old outputs are cleaned up.")
    parser.add_argument("--snapshot-source-dir", type=Path, default=Path("outputs"), help="Source directory used only with --freeze-phase1-input (default: outputs).")
    parser.add_argument("--topic", help="A new research topic. With --run, starts an end-to-end generic workflow instead of loading the frozen handoff.")
    parser.add_argument("--run", action="store_true", help="Run the LangGraph workflow. Without --topic it uses the frozen Phase 1 handoff for reproducibility.")
    parser.add_argument("--fetch-fulltext", action="store_true", help="Attempt OA-PDF retrieval; otherwise use cached PDFs or abstracts only.")
    parser.add_argument("--max-refinement-rounds", type=int, choices=range(0, 3), default=1, metavar="{0,1,2}", help="Bound the gap/retrieval loop (default: 1).")
    parser.add_argument("--recover-priority-metadata", action="store_true", help="Look up the five Priority Borderline DOIs in public OpenAlex before PDF retrieval.")
    parser.add_argument("--recover-fulltext-metadata", action="store_true", help="Look up all retained DOIs in public OpenAlex before attempting OA PDFs.")
    parser.add_argument("--retrieve-supplements", action="store_true", help="Execute bounded supplemental OpenAlex queries (uses OPENALEX_API_KEY when configured).")
    parser.add_argument("--rescreen-evidence", action="store_true", help="Use Screening V2 for recovered priority/supplemental papers (requires a configured OpenAI or local Ollama backend).")
    parser.add_argument("--manual-rescreen-csv", type=Path, action="append", default=[], help="Completed manual Screening V2 queue CSV; may be supplied more than once.")
    parser.add_argument("--llm-evidence", action="store_true", help="Use structured LLM Evidence Cards with span validation (requires a configured OpenAI or local Ollama backend).")
    parser.add_argument("--llm-themes", action="store_true", help="Use structured LLM theme discovery; the evidence-driven cross-domain organiser remains the stable default.")
    parser.add_argument("--llm-review", action="store_true", help="Use source-constrained LLM review drafting; citations are still audited (requires a configured OpenAI or local Ollama backend).")
    parser.add_argument("--offline-baseline", action="store_true", help="For a new topic, skip local/cloud LLM calls and use deterministic queries, screening, extraction, and academic drafting.")
    parser.add_argument("--prepare-gold", action="store_true", help="Create a blank, stratified human-screening Gold Standard CSV.")
    parser.add_argument("--gold-csv", type=Path, help="Gold CSV to evaluate; default is outputs/phase2/screening_gold.csv.")
    parser.add_argument("--sample-size", type=int, default=36, help="Gold-template sample size (default: 36).")
    parser.add_argument("--evaluate-gold", action="store_true", help="Calculate strategy metrics after human labels are filled in.")
    parser.add_argument("--export-mermaid", action="store_true", help="Export the compiled LangGraph architecture as Mermaid text.")
    return parser.parse_args()


def _safe_run_directory(topic: str) -> Path:
    slug = re.sub(r"[^\w\u4e00-\u9fff-]+", "-", topic.lower()).strip("-")[:48] or "topic"
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return Path("outputs") / "runs" / f"{stamp}_{slug}"


def main() -> None:
    args = parse_args()
    generic_run = bool(args.topic and args.run)
    output_dir: Path = args.output_dir or (_safe_run_directory(args.topic) if generic_run else Path("outputs/phase2"))
    gold_csv = args.gold_csv or output_dir / "screening_gold.csv"
    did_work = False
    if args.freeze_phase1_input:
        manifest = freeze_phase1_input_snapshot(args.snapshot_source_dir, args.phase1_output_dir)
        print(f"Created Phase 1 input snapshot with {len(manifest['files'])} files: {args.phase1_output_dir}")
        did_work = True
    if args.prepare_gold:
        count = build_gold_template(load_all_screening_results(args.phase1_output_dir), gold_csv, args.sample_size)
        print(f"Created blank human-label template with {count} papers: {gold_csv}")
        did_work = True
    if args.evaluate_gold:
        report = evaluate_gold_labels(gold_csv, output_dir / "screening_strategy_metrics.json")
        print(f"Evaluated {report['label_count']} human labels: {output_dir / 'screening_strategy_metrics.json'}")
        did_work = True
    run_topic = args.topic or load_phase1_papers(args.phase1_output_dir, include_priority_borderline=False)[0]
    use_semantic_llm = generic_run and not args.offline_baseline
    if generic_run:
        rescreener = make_generic_evidence_rescreener(run_topic) if use_semantic_llm else make_rule_based_rescreener(run_topic)
    else:
        rescreener = make_evidence_aware_rescreener(run_topic) if args.rescreen_evidence else None
    # Structured card extraction is available on demand.  The extractive
    # baseline is the default for a new topic because it is faster and every
    # retained sentence remains directly traceable; semantic query planning,
    # screening, and review drafting still run automatically when configured.
    evidence_extractor = make_llm_evidence_extractor() if args.llm_evidence else None
    # The local model remains useful for query planning and semantic screening.
    # Its long free-form review response is opt-in because the source-grounded
    # academic writer below is the stable default and never emits a malformed
    # or uncited model essay.
    review_writer = make_llm_review_writer() if args.llm_review else None
    options = WorkflowOptions(
        phase1_output_dir=args.phase1_output_dir,
        output_dir=output_dir,
        fetch_fulltext=args.fetch_fulltext or generic_run,
        max_refinement_rounds=args.max_refinement_rounds,
        initial_query_generator=make_llm_query_generator() if use_semantic_llm else None,
        initial_retriever=retrieve_initial_candidates if generic_run else None,
        supplemental_retriever=openalex_supplemental_retriever if (args.retrieve_supplements or generic_run) else None,
        recover_priority_metadata=args.recover_priority_metadata,
        recover_fulltext_metadata=args.recover_fulltext_metadata or generic_run,
        evidence_rescreener=rescreener,
        fallback_evidence_rescreener=make_rule_based_rescreener(run_topic) if generic_run else None,
        evidence_extractor=evidence_extractor,
        theme_organizer=make_llm_theme_organizer() if args.llm_themes else None,
        review_writer=review_writer,
        manual_reassessments=[item.model_dump(mode="json") for item in load_manual_reassessments(args.manual_rescreen_csv)],
    )
    if args.export_mermaid or generic_run:
        output_dir.mkdir(parents=True, exist_ok=True)
        mermaid_path = output_dir / "phase2_workflow.mmd"
        mermaid_path.write_text(create_phase2_graph(options).get_graph().draw_mermaid(), encoding="utf-8", newline="\n")
        print(f"Exported workflow: {mermaid_path}")
        did_work = True
    if args.run:
        result = run_phase2(options, topic=args.topic)
        print(f"Phase 2 completed: {len(result.get('selected_papers', []))} retained papers, {len(result.get('evidence_cards', []))} evidence cards, {len(result.get('coverage_gaps', []))} gaps.")
        print(f"Artifacts: {output_dir}")
        did_work = True
    if not did_work:
        raise SystemExit("Choose at least one action, e.g. --prepare-gold, --run, or --export-mermaid.")


if __name__ == "__main__":
    main()
