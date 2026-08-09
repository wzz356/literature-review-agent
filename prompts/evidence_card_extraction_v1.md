# Evidence Card Extraction V1

Read only the supplied document chunks and return valid JSON conforming to the
`EvidenceCard` schema. Do not infer facts not stated by the authors.

- Extract research question from introduction/abstract; method and sample from
  method sections; findings from results/discussion; limitations from explicit
  limitations/conclusion statements.
- Every non-empty substantive field must include one or more verbatim
  `SupportingSpan` records with field, section, page, and chunk ID.
- If a field is not reported, put its name in `missing_fields`; never fill it
  with system knowledge or a plausible guess.
- Preserve `evidence_source` exactly as supplied (`fulltext`, `abstract`, or
  `unavailable`) and lower confidence when evidence is incomplete.
- A statement about relevance to the review topic must be grounded in title or
  source text and must not be presented as an author finding.
