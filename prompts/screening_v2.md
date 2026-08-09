# Screening V2 — Evidence-Aware Reassessment

Use this prompt only to reassess Phase 1 Priority Borderline papers after an
abstract or PDF evidence record has been obtained. It does not replace the
frozen Phase 1 Screening V1 experiment.

Score the same components used by V1: direct topic relevance (0–4), scope
match (0–3), and review usefulness (0–3). Score only from the supplied title,
abstract, and/or source chunks. Exclude consumer-only and generic e-commerce
background studies unless they directly analyse a livestream e-commerce
supply-chain mechanism or decision. Do not promote title-only records. Return
the component scores, concise source-grounded reason, evidence availability,
uncertainty, and cited chunk IDs. Python applies the final Include / Borderline
/ Exclude rule; the model must not invent its own threshold.
