"""
Evidence for the generator: the selected trial's title, summary and COMPLETE eligibility section, then detailed
description chunks while room remains.

Replaces `passages.sort_values("passage_id").head(6)`, which sorted passage ids alphabetically
(detailed_description < eligibility < summary < title), so description chunks filled the six slots and the
eligibility section was cut or dropped (complete eligibility for only 65 of 112 trials in the n=114 audit).

Registry fallback (2026-10-06): the passage file drops any section shorter than ~80 cleaned characters
(180,622 titles, 2,362 summaries, 2,077 descriptions, 2,944 eligibility sections of 375,580 trials). When a section
has no passage, its registry text from trec_ct_docs.parquet is added as one passage (`<doc>::<section>::registry`).

Run:  python scripts/trial_evidence.py   (self-test)
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

SECTION_ORDER = {"title": 0, "summary": 1, "eligibility": 2, "detailed_description": 3}
MAX_CHARS = 16000   # descriptions are added only while the total stays under this; eligibility is never cut


def load_registry(doc_ids, path: Path) -> pd.DataFrame:
    """Registry text (trec_ct_docs.parquet) for the given trials, indexed by doc_id."""
    cols = ["doc_id", *SECTION_ORDER]
    return pd.read_parquet(path, columns=cols, filters=[("doc_id", "in", sorted({str(d) for d in doc_ids}))]
                           ).set_index("doc_id")


def _clean(text) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()


def select_trial_evidence(ps: pd.DataFrame, max_chars: int = MAX_CHARS, registry: pd.Series | None = None
                          ) -> pd.DataFrame:
    """All passages of ONE trial -> ordered evidence rows (title, summary, all eligibility, descriptions).

    `registry` (one row of load_registry) fills sections that have no passage. Raises if the registry has
    eligibility text but the evidence still has none.
    """
    if registry is not None:
        have = set(ps["section"]) if len(ps) else set()
        doc = registry.name
        extra = [{"passage_id": f"{doc}::{s}::registry", "doc_id": doc, "section": s, "passage_text": _clean(registry[s])}
                 for s in SECTION_ORDER if s not in have and _clean(registry.get(s))]
        if extra:
            ps = pd.concat([ps, pd.DataFrame(extra)], ignore_index=True)
    if len(ps) == 0:
        return ps
    idx = ps["passage_id"].str.rsplit("::", n=1).str[-1]
    ps = ps.assign(_sec=ps["section"].map(SECTION_ORDER).fillna(9),
                   _idx=pd.to_numeric(idx, errors="coerce").fillna(0).astype(int))
    ps = ps.sort_values(["_sec", "_idx"])
    keep, total = [], 0
    for i, r in ps.iterrows():
        n = len(str(r["passage_text"]))
        if r["section"] == "detailed_description" and total + n > max_chars:
            break
        keep.append(i)
        total += n
    out = ps.loc[keep].drop(columns=["_sec", "_idx"])
    if registry is not None and _clean(registry.get("eligibility")) and not (out["section"] == "eligibility").any():
        raise ValueError(f"{registry.name}: registry has eligibility but evidence has none")
    return out


if __name__ == "__main__":
    rows = ([("title", 0, "T")] + [("detailed_description", i, "D" * 5000) for i in range(4)]
            + [("eligibility", i, f"E{i}") for i in (0, 1, 2, 10, 11)] + [("summary", 0, "S")])
    df = pd.DataFrame([{"passage_id": f"NCT1::{s}::{i}", "section": s, "passage_text": t} for s, i, t in rows])
    out = select_trial_evidence(df, max_chars=12000)
    assert out["passage_text"].tolist()[:7] == ["T", "S", "E0", "E1", "E2", "E10", "E11"], out
    assert (out["section"] == "detailed_description").sum() == 2          # 2 x 5000 fit, the third would not
    # registry fallback: no title / eligibility passages -> filled from the registry, in order
    reg = pd.Series({"title": "Short title", "summary": "x", "eligibility": "Inclusion Criteria:\r\n - Speaking English",
                     "detailed_description": ""}, name="NCT2")
    only_sum = pd.DataFrame([{"passage_id": "NCT2::summary::0", "doc_id": "NCT2", "section": "summary", "passage_text": "S"}])
    out2 = select_trial_evidence(only_sum, registry=reg)
    assert out2["section"].tolist() == ["title", "summary", "eligibility"], out2
    assert out2["passage_text"].tolist()[2] == "Inclusion Criteria: - Speaking English"
    root = Path(__file__).resolve().parents[1] / "data" / "processed"
    if (root / "trec_ct_docs.parquet").exists():   # real trials that were missing sections
        R = load_registry(["NCT02411734", "NCT03829631"], root / "trec_ct_docs.parquet")
        P = pd.read_parquet(root / "trial_evidence_passages.parquet",
                            filters=[("doc_id", "in", ["NCT02411734", "NCT03829631"])])
        for d in R.index:
            ev = select_trial_evidence(P[P.doc_id == d], registry=R.loc[d])
            assert {"title", "eligibility"} <= set(ev["section"]), (d, ev["section"].tolist())
    print("[selftest] PASS")
