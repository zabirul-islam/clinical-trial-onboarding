"""
Evidence for the generator: the selected trial's title, summary and COMPLETE eligibility section, then detailed
description chunks while room remains.

Replaces `passages.sort_values("passage_id").head(6)`, which sorted passage ids alphabetically
(detailed_description < eligibility < summary < title), so description chunks filled the six slots and the
eligibility section was cut or dropped (complete eligibility for only 65 of 112 trials in the n=114 audit).

Run:  python scripts/trial_evidence.py   (self-test)
"""
from __future__ import annotations

import pandas as pd

SECTION_ORDER = {"title": 0, "summary": 1, "eligibility": 2, "detailed_description": 3}
MAX_CHARS = 16000   # descriptions are added only while the total stays under this; eligibility is never cut


def select_trial_evidence(ps: pd.DataFrame, max_chars: int = MAX_CHARS) -> pd.DataFrame:
    """All passages of ONE trial -> ordered evidence rows (title, summary, all eligibility, descriptions)."""
    ps = ps.assign(_sec=ps["section"].map(SECTION_ORDER).fillna(9),
                   _idx=ps["passage_id"].str.rsplit("::", n=1).str[-1].astype(int))
    ps = ps.sort_values(["_sec", "_idx"])
    keep, total = [], 0
    for i, r in ps.iterrows():
        n = len(str(r["passage_text"]))
        if r["section"] == "detailed_description" and total + n > max_chars:
            break
        keep.append(i)
        total += n
    return ps.loc[keep].drop(columns=["_sec", "_idx"])


if __name__ == "__main__":
    rows = ([("title", 0, "T")] + [("detailed_description", i, "D" * 5000) for i in range(4)]
            + [("eligibility", i, f"E{i}") for i in (0, 1, 2, 10, 11)] + [("summary", 0, "S")])
    df = pd.DataFrame([{"passage_id": f"NCT1::{s}::{i}", "section": s, "passage_text": t} for s, i, t in rows])
    out = select_trial_evidence(df, max_chars=12000)
    assert out["passage_text"].tolist()[:7] == ["T", "S", "E0", "E1", "E2", "E10", "E11"], out
    assert (out["section"] == "detailed_description").sum() == 2          # 2 x 5000 fit, the third would not
    print("[selftest] PASS")
