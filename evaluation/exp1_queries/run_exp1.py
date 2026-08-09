"""Experiment 1 (M4): query-generation strategy comparison.

Variants for the topic 'digital twin applications in supply chain resilience':
  A free     — one prompt, five freely generated queries
  B facet    — facet decomposition prompt, eight queries with facet labels
  C feedback — B plus one feedback round: initial hit counts are returned to
               the model, which revises/adds up to three queries

Retrieval is OpenAlex-only (Semantic Scholar remains rate-limited; disclosed),
per-page 10, no global cap. Metrics: unique papers after dedup, internal query
redundancy (mean pairwise token Jaccard), top-10 relevance rate (deterministic
term-group proxy, disclosed), facet coverage.
Prompts are versioned files under evaluation/exp1_queries/prompts/ (plan §3.3).
"""
from __future__ import annotations

import csv
import json
import sys
import time
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from _common import TOPIC, call_llm, extract_json, write_json
from src.phase2.retrieval import OPENALEX_URL, _openalex_params, reconstruct_abstract

EXP_DIR = Path(__file__).resolve().parent
PROMPT_DIR = EXP_DIR / "prompts"
PER_PAGE = 10

FACETS = {
    "core_technology": ["digital twin", "digital-twin"],
    "application_domain": ["supply chain", "logistics"],
    "resilience_outcome": ["resilien", "viability", "robust", "disruption", "risk"],
    "method": ["simulation", "optimization", "machine learning", "framework", "model"],
    "evaluation": ["case study", "empirical", "experiment", "survey", "assessment", "evaluation"],
}


def load_prompt(name: str) -> str:
    return (PROMPT_DIR / name).read_text(encoding="utf-8")


def generate_queries(prompt_file: str, extra_input: str = "") -> list[dict]:
    raw = call_llm(load_prompt(prompt_file), f"TOPIC: {TOPIC}\n{extra_input}", max_tokens=1500)
    parsed = extract_json(raw)
    queries = parsed.get("queries", []) if isinstance(parsed, dict) else []
    return [q for q in queries if isinstance(q, dict) and str(q.get("query", "")).strip()], raw


def openalex_search(query: str, per_page: int = PER_PAGE) -> list[dict]:
    with httpx.Client(timeout=30.0, trust_env=False, headers={"User-Agent": "literature-review-agent/exp1"}) as client:
        response = client.get(OPENALEX_URL, params=_openalex_params(search=query, **{"per-page": per_page}))
        response.raise_for_status()
        out = []
        for work in response.json().get("results", []):
            title = work.get("title") or ""
            if not title:
                continue
            out.append({
                "doi": (work.get("doi") or "").replace("https://doi.org/", "").lower() or None,
                "title": title,
                "year": work.get("publication_year"),
                "citation_count": work.get("cited_by_count", 0),
                "abstract": reconstruct_abstract(work.get("abstract_inverted_index")) or "",
            })
        return out


def dedupe(papers: list[dict]) -> list[dict]:
    seen, out = set(), []
    for p in papers:
        key = p["doi"] or " ".join("".join(ch for ch in p["title"].lower() if ch.isalnum() or ch == " ").split())
        if key and key not in seen:
            seen.add(key)
            out.append(p)
    return out


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def query_redundancy(queries: list[dict]) -> float:
    token_sets = [{w for w in "".join(c if c.isalnum() else " " for c in q["query"].lower()).split() if len(w) > 2} for q in queries]
    pairs = [jaccard(token_sets[i], token_sets[j]) for i in range(len(token_sets)) for j in range(i + 1, len(token_sets))]
    return round(sum(pairs) / len(pairs), 3) if pairs else 0.0


def facet_coverage(queries: list[dict]) -> float:
    blob = " ".join(q["query"].lower() for q in queries)
    hits = sum(1 for terms in FACETS.values() if any(t in blob for t in terms))
    return round(hits / len(FACETS), 3)


def relevance_proxy(paper: dict) -> bool:
    """Deterministic disclosed proxy: core-tech term AND domain term AND outcome term."""
    text = (paper["title"] + " " + paper["abstract"]).lower()
    return all(any(t in text for t in FACETS[k]) for k in ("core_technology", "application_domain", "resilience_outcome"))


def run_retrieval(queries: list[dict]) -> tuple[list[dict], list[dict]]:
    pool, errors = [], []
    for i, q in enumerate(queries):
        try:
            papers = openalex_search(q["query"])
            for p in papers:
                p["query_id"] = q.get("query_id", f"Q{i + 1}")
            pool.extend(papers)
        except Exception as error:
            errors.append({"query": q["query"], "error": str(error)[:200]})
        time.sleep(0.4)  # polite pacing against the shared API
    unique = dedupe(pool)
    unique.sort(key=lambda p: (bool(p["abstract"]), p["citation_count"], p["year"] or 0), reverse=True)
    return unique, errors


def main() -> None:
    write_json(EXP_DIR / "experiment_config.json", {
        "experiment": "exp1_queries", "topic": TOPIC,
        "variants": ["A_free", "B_facet", "C_feedback"],
        "backend": "deepseek (project .env)", "retrieval": "OpenAlex only, per-page 10 (S2 rate-limited)",
        "relevance_metric": "deterministic term-group proxy (core tech AND domain AND outcome), not LLM judgment",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    })

    queries_a, raw_a = generate_queries("query_generation_free_v1.md")
    queries_b, raw_b = generate_queries("query_generation_facet_v1.md")
    # C: feedback round over B — run B with 3 per page just for counts.
    counts = []
    for q in queries_b:
        try:
            counts.append({"query": q["query"], "hits_preview": len(openalex_search(q["query"], per_page=3))})
        except Exception:
            counts.append({"query": q["query"], "hits_preview": "error"})
        time.sleep(0.4)
    queries_c_new, raw_c = generate_queries(
        "query_generation_feedback_v1.md",
        "First-round hit previews:\n" + json.dumps(counts, ensure_ascii=False),
    )
    queries_c = queries_b + queries_c_new[:3]
    write_json(EXP_DIR / "raw_outputs" / "llm_raw.json",
               {"A_raw": raw_a, "B_raw": raw_b, "C_feedback_raw": raw_c, "B_hit_previews": counts})

    rows = []
    for variant, queries in (("A_free", queries_a), ("B_facet", queries_b), ("C_feedback", queries_c)):
        unique, errors = run_retrieval(queries)
        top10 = unique[:10]
        write_json(EXP_DIR / "raw_outputs" / f"{variant}.json",
                   {"queries": queries, "unique_count": len(unique), "errors": errors, "papers": unique})
        rows.append({
            "variant": variant, "query_count": len(queries),
            "unique_papers": len(unique),
            "query_redundancy_jaccard": query_redundancy(queries),
            "top10_relevance_rate": round(sum(relevance_proxy(p) for p in top10) / max(len(top10), 1), 3),
            "facet_coverage": facet_coverage(queries),
            "retrieval_errors": len(errors),
        })
        print(variant, rows[-1], flush=True)

    with open(EXP_DIR / "metrics.csv", "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print("done")


if __name__ == "__main__":
    main()
