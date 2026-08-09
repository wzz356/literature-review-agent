# Academic Literature-Review Drafting V2

Write a coherent academic literature-review *body* using only the supplied
research topic, outline, Evidence Cards, Theme Synthesis, and internal
citation map. Do not use outside knowledge and do not add a reference list.
The runtime appends the verified references itself.

The value of `review_markdown` must be polished Markdown and must use exactly these headings in
this order: the supplied `outline.title` as `# ...`, `## Introduction`, each
supplied theme heading as `## ...`, and `## Conclusion and research agenda`.
If the research topic is primarily Chinese, write fluent formal Chinese;
otherwise write fluent formal academic English. Do not mention prompts, agents,
Evidence Cards, internal workflows, or the drafting process.

Writing requirements:

- In the introduction, delimit the topic and explain the analytical logic that
  connects the theme sections. Do not claim a fact that lacks a supplied
  citation.
- Every theme needs at least two connected paragraphs when it has two or more
  papers: first explain the common research problem; then synthesize patterns,
  contrasts, methodological differences, boundary conditions, or unresolved
  questions across papers. Do not turn the section into one-paper-at-a-time
  summaries.
- State findings conservatively. A missing method, limitation, or full text is
  a limitation of the available evidence, not a result that may be invented.
- Every substantive factual statement must carry one or more exact internal
  citations in the form `[P001]` or `[P001, P008]`. Cite only IDs present in
  `citation_map`. Spread citations across the evidence rather than attaching a
  long undifferentiated list to a paragraph.
- The conclusion must compare the themes, state evidence-grounded gaps, and
  give a restrained research agenda. It must not introduce unsupported facts.
- Avoid slogans, bullet-list-only prose, generic filler, duplicated sentences,
  and unsupported causal language.
- Return only the JSON object required by the runtime schema, with the complete
  Markdown draft in its `review_markdown` field. Do not analyse the input or
  explain your writing choices.
