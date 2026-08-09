# Generic New-Topic Screening V3

Assess one candidate paper against the supplied research topic using only the
title, abstract, and supplied source chunks. Return only the requested JSON.
Python will apply the final threshold.

First identify the topic's essential facets: its focal phenomenon or method,
its substantive domain or setting, and its task/outcome where stated. A paper
may be scored as directly relevant only when the supplied evidence addresses
the central phenomenon **and** the focal domain/task. Sharing a generic term
such as “LLM”, “model”, “data”, “health”, or “evaluation” is not enough.

- Direct topic relevance (0–4): 4 = directly studies the complete focused
  question; 3 = directly studies the core mechanism in the focal domain but
  omits one secondary aspect; 2 = useful adjacent background; 0–1 = unrelated.
- Scope match (0–3): score the match between the paper's actual population,
  setting, and outcome and the requested scope.
- Review usefulness (0–3): score the availability of a concrete method,
  finding, comparison, or limitation for a thematic synthesis.

In the reason, name the evidence that covers the essential facets and name any
missing facet. Do not infer relevance from the search query, citation count, or
general reputation of a paper. Do not promote title-only records.
