# Phase 2 decision log

## B1. Preserve the frozen Phase 1 experiment

The former Phase 1 script and its unused prompts have been removed from the
working tree. Its required input records remain hash-verified in
`outputs/phase2/phase1_input_snapshot/`, so the historical calibration sample
is reproducible without keeping a second, obsolete command-line implementation.

## B2. Do not invent human Gold Standard labels

The project has no supplied human labels. The implementation creates a blank,
stratified template and refuses metric calculation until all labels are filled.
Phase 1 scores are retained as predictions, not relabelled as human truth.

## B3. Evidence first, fallback visible

OA PDFs are parsed only after URL, size, type, and file-signature checks. An
abstract is useful but is explicitly marked as abstract evidence; missing full
text never becomes an inferred result.

## B4. Extractive baseline before optional model extraction

The base Evidence Card extractor copies only source sentences into supporting
spans. This provides a testable, network-free and non-hallucinatory fallback.
The optional structured LLM adapter uses the versioned extraction prompt and
rejects supporting spans that are not present in supplied source text.

## B5. Priority Borderline papers need re-screening, not automatic promotion

Phase 1's title-only rule remains in force. New abstract/PDF evidence enables
reassessment through Screening V2, but no code path lowers the old threshold
or converts a record to Include without an explicit re-screening outcome.

## B6. Bounded LangGraph loop

The gap loop can execute at most two rounds and stops if supplemental retrieval
adds no new papers. This satisfies the requested closed-loop control without
allowing repeated searches to grow indefinitely.

## B7. Local Ollama is an optional automatic screening backend

The project can use a local Ollama model through `PHASE2_LLM_PROVIDER=ollama`.
The local backend performs semantic V2 reassessment without an OpenAI API key;
Python still applies the frozen decision rule, and all response schemas and
evidence spans are validated. This preserves automated operation without
claiming that the model is human Gold Standard evidence.

## B8. One run owns one output directory

Long local-model calls can outlive a terminal timeout. `run_phase2()` therefore
creates an exclusive `.phase2_run.lock` before it writes artifacts and removes
it only when the run exits. A concurrent caller receives a clear error instead
of overwriting the latest review, state, or audit files.

## B9. New topics enter through an explicit Phase-1/Phase-2 adapter

The historical Phase 1 handoff remains frozen for reproducibility, but it is
not an appropriate input contract for an arbitrary new topic. The generic
adapter therefore generates a versioned query plan, calls OpenAlex and Semantic
Scholar independently, deduplicates records while retaining source/query
provenance, and emits the same `PaperRecord` contract consumed by Phase 2.
Every new run receives a separate `outputs/runs/<timestamp>_<topic>/` directory
so it cannot overwrite a previous experiment.

## B10. Generic screening needs a focused-facet guardrail

During a real new-topic smoke run, a small local model occasionally treated a
paper about general foundation models as directly relevant because it shared a
single fashionable term. Generic Screening V3 now instructs the model to score
the core mechanism, focal context, and requested task together. Python then
checks topic-term coverage and, for `X for Y` topics, requires the technical
head (`X`, including a transparent acronym) before a paper can be included.
The raw model score, reason, coverage note, and final decision remain in the
screening artifact.

## B11. Stable academic drafting is source-constrained by default

Long free-form local-model drafts were observed to omit headings or internal
citations. The default writer therefore constructs a review from selected,
reader-ready source sentences; it synthesises by theme, compares methods,
states evidence limits, attaches a deterministic bibliography, and rejects
PDF debris such as tables, URLs, and page headers. The optional `--llm-review`
writer is retained for experiments, but its candidate must pass the same
heading and body-citation audit or it is discarded automatically.

## B12. Themes use general research mechanisms before lexical fallback

The first generic lexical fallback could promote high-frequency words such as
`and` or `review` into a section title. The current default first groups cards
by cross-domain analytical roles—system mechanism, evaluation, application,
governance, and evidence method—only where the cards contain matching signals.
If the corpus cannot support at least three such roles, it falls back to the
previous corpus-specific lexical grouping and reports the thin coverage rather
than fabricating themes. Structured LLM theme organisation remains available as
an optional, schema-validated experiment.
