#!/usr/bin/env python3
"""
Patient-voice retrieval check. The deployed BM25 stage (scripts/retrieve_grounding_evidence.py) tokenizes with
`[a-z0-9]+` and keeps stop-words and pronouns. First-person patient vignettes ("I am ...", "my PSA ...") then match
trial records that happen to be written in the first person (e.g. NCT03985540, "i" x10, "my" x7) rather than the
trial the patient needs. This script compares, on the SAME corpus and BM25 parameters:
  deployed   : tokenizer as deployed
  stopwords  : same tokens minus English stop-words and pronouns
on (i) the 12 nuclear-medicine v2 vignettes (first person; known intended trial): rank of the intended trial and
how often NCT03985540 enters the top 20; and (ii) TREC CT 2021 topics (third person; graded qrels): Recall@100 of
relevant (eligible or excluded) trials, i.e. whether the fix changes benchmark retrieval.
Retrieval only — no generation, no API.

Writes outputs/phase5/retrieval_voice/{nm_ranks.csv, trec_recall.csv, summary.md}
Run (server, ~2 GB RAM):  python scripts_phase5/retrieval_voice_experiment.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from rank_bm25 import BM25Okapi

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
OUT = ROOT / "outputs" / "phase5" / "retrieval_voice"
STOP = set("""a about above after again against all am an and any are as at be because been before being below
between both but by can did do does doing down during each few for from further had has have having he her here hers
herself him himself his how i if in into is it its itself just me more most my myself no nor not now of off on once
only or other our ours ourselves out over own same she should so some such than that the their theirs them
themselves then there these they this those through to too under until up very was we were what when where which
while who whom why will with would you your yours yourself yourselves""".split())


def tok(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", str(text).lower())


def tok_stop(text: str) -> list[str]:
    return [w for w in tok(text) if w not in STOP]


def ranks(bm: BM25Okapi, doc_ids: np.ndarray, query_tokens: list[str], k: int = 1000) -> list[str]:
    s = bm.get_scores(query_tokens)
    top = np.argpartition(-s, k)[:k]
    return list(doc_ids[top[np.argsort(-s[top])]])


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    corpus = pd.read_parquet(DATA / "retrieval_corpus.parquet", columns=["doc_id", "text_all"])
    doc_ids = corpus["doc_id"].astype(str).to_numpy()
    texts = corpus["text_all"].astype(str).tolist()
    nm = json.loads((DATA / "onboarding_eval_cases_nucmed_v2.json").read_text())
    topics = pd.read_csv(DATA / "trec_ct2021_topics_full.csv")
    qrels = pd.read_csv(DATA / "trec_ct2021_qrels_full.csv")
    rel = qrels[qrels.relevance > 0].groupby("query_id")["doc_id"].apply(set).to_dict()
    nm_rows, trec_rows = [], []
    for name, fn in (("deployed", tok), ("stopwords", tok_stop)):
        print(f"[index] {name}")
        bm = BM25Okapi([fn(t) for t in texts])
        for c in nm:
            r = ranks(bm, doc_ids, fn(c["question"]))   # full question, as the pipeline sends it
            nm_rows.append({"tokenizer": name, "case_id": c["case_id"], "gold": c["gold_nct"],
                            "gold_rank": r.index(c["gold_nct"]) + 1 if c["gold_nct"] in r else None,
                            "gold_in_top20": c["gold_nct"] in r[:20], "NCT03985540_in_top20": "NCT03985540" in r[:20]})
        for _, t in topics.iterrows():
            if t.query_id not in rel:
                continue
            r = set(ranks(bm, doc_ids, fn(t.text), k=100))
            trec_rows.append({"tokenizer": name, "query_id": t.query_id,
                              "recall_at_100": len(r & rel[t.query_id]) / len(rel[t.query_id])})
    nmd, trd = pd.DataFrame(nm_rows), pd.DataFrame(trec_rows)
    nmd.to_csv(OUT / "nm_ranks.csv", index=False)
    trd.to_csv(OUT / "trec_recall.csv", index=False)
    summ = nmd.groupby("tokenizer").agg(gold_in_top20=("gold_in_top20", "sum"),
                                         offtopic_in_top20=("NCT03985540_in_top20", "sum"),
                                         median_gold_rank=("gold_rank", "median"))
    summ["trec2021_recall_at_100"] = trd.groupby("tokenizer")["recall_at_100"].mean().round(3)
    (OUT / "summary.md").write_text("# Patient-voice retrieval check\n\n" + summ.to_markdown() + "\n")
    print(summ.to_markdown())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
