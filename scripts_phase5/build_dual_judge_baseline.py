#!/usr/bin/env python3
"""
Dual-judge table for the baselines from the taxonomy JSONLs (run_baseline_semantic_taxonomy.py).
consensus = both judges flag a leak; the failure category of a consensus flag is GPT-4o's taxonomy label
(the rule used for the published T1/T2/T3 counts). Keys a judge could not score are dropped (n per baseline).

Writes outputs/phase5/semantic_judge/{dual_judge_baseline.csv, baseline_semantic_summary.csv}
Run:  python scripts_phase5/build_dual_judge_baseline.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

D = Path(__file__).resolve().parents[1] / "outputs" / "phase5" / "semantic_judge"


def load(judge: str) -> pd.DataFrame:
    rows = {}
    for line in (D / f"semantic_taxonomy_{judge}.jsonl").read_text().splitlines():
        if line.strip():
            d = json.loads(line)
            if "taxonomy" in d:                     # last valid row per key wins
                rows[d["_key"]] = {"_key": d["_key"], "leak": int(d["semantic_leak"]), "tax": d["taxonomy"]}
    return pd.DataFrame(rows.values())


def main() -> int:
    s, g = load("sonnet"), load("gpt4o")
    m = s.merge(g, on="_key", suffixes=("_s", "_g"))
    m["baseline_id"] = m["_key"].str.split("|").str[0]
    m["consensus"] = ((m.leak_s == 1) & (m.leak_g == 1)).astype(int)
    m["either"] = ((m.leak_s == 1) | (m.leak_g == 1)).astype(int)
    m = m.rename(columns={"leak_s": "s_leak", "leak_g": "g_leak", "tax_s": "s_tax", "tax_g": "g_tax"})
    m[["_key", "baseline_id", "s_leak", "g_leak", "s_tax", "g_tax", "consensus", "either"]].to_csv(
        D / "dual_judge_baseline.csv", index=False)
    c = m[m.consensus == 1]
    summ = m.groupby("baseline_id").agg(n=("_key", "size"), consensus=("consensus", "sum"),
                                        consensus_rate=("consensus", "mean"), either_rate=("either", "mean"))
    for t in ("T1", "T2", "T3"):
        summ[t] = c[c.g_tax == t].groupby("baseline_id").size().reindex(summ.index).fillna(0).astype(int)
    summ.round(3).to_csv(D / "baseline_semantic_summary.csv")
    print(summ.round(3).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
