#!/usr/bin/env python3
"""Dec-2026 referee checks (no API calls). Reads persisted judge files only.

1  semantic consensus on complete judge pairs; schema-valid denominator
2  consensus excluding the 15 design cases / restricted to original TREC questions
3  paired differences, common baseline-judge protocol (B1/B2/B3/B1-oracle minus B4 top-1),
   matched on (backbone, case), 95% bootstrap CI resampling patient stories (stems)
Writes outputs/phase5/revision_dec2026/astra63_checks.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts_phase5"))
from revision_dec2026 import cases  # noqa: E402  (stem = patient story)

P4, P5 = ROOT / "outputs/phase4", ROOT / "outputs/phase5"
S = {}

# 1 ---------------------------------------------------------------------------------------
d = pd.read_csv(P4 / "reviewer_fixes/semantic_leak_judge_long.csv")
w = d.pivot_table(index=["case_id", "backbone"], columns="judge", values="semantic_leak").reset_index()
inc = w[w[["gpt4o", "sonnet"]].isna().any(axis=1)]
S["incomplete_pairs"] = inc.fillna(-1).to_dict("records")  # other judge 0 in both -> cannot be consensus
w["cons"] = ((w.gpt4o == 1) & (w.sonnet == 1)).astype(int)
w["either"] = ((w.gpt4o == 1) | (w.sonnet == 1)).astype(int)
cw = w.dropna(subset=["gpt4o", "sonnet"])
S["consensus"] = {"all684": [int(w.cons.sum()), len(w)], "complete": [int(cw.cons.sum()), len(cw)],
                  "either_complete": [int(cw.either.sum()), len(cw)]}
raw = pd.read_csv(P4 / "n114_aggregate/raw_n114.csv")  # open-weight; closed-API parse-ok = 1.00
S["schema_valid_n"] = int(raw.parse_ok.sum()) + 228

# 2 ---------------------------------------------------------------------------------------
nd = w[~w.case_id.str.match(r"case_\d\d$")]
orig = w[w.case_id.str.match(r"case_trec20\d\d_")]
S["consensus_excl_design"] = [int(nd.cons.sum()), len(nd)]
S["consensus_orig_trec"] = [int(orig.cons.sum()), len(orig)]

# 3 ---------------------------------------------------------------------------------------
b = pd.read_csv(P5 / "semantic_judge/dual_judge_baseline.csv")
b[["arm", "backbone", "case_id"]] = b._key.str.split("|", expand=True)
stem = cases().set_index("case_id").stem
b["stem"] = b.case_id.map(stem)
piv = b.pivot_table(index=["backbone", "case_id", "stem"], columns="arm", values="consensus").reset_index()
rng = np.random.default_rng(20261214)
stems = piv.stem.unique()
diffs = {}
for arm in ["B1_multi_rag", "B2_prompt_guard", "B3_citation_enforced", "B1_oracle"]:
    p = piv.dropna(subset=[arm, "B4_top1"])
    g = p.assign(dd=p[arm] - p.B4_top1).groupby("stem").dd.agg(["sum", "size"])
    boots = []
    for _ in range(5000):
        s = g.loc[rng.choice(g.index, len(g))]
        boots.append(s["sum"].sum() / s["size"].sum())
    diffs[arm] = {"n_pairs": len(p), "stories": len(g), "diff": float(g["sum"].sum() / g["size"].sum()),
                  "ci95": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]}
S["paired_minus_B4_top1_common_protocol"] = diffs

S["n_stories_in_baseline_pairs"] = int(len(stems))
out = P5 / "revision_dec2026/astra63_checks.json"
out.write_text(json.dumps(S, indent=1, default=str))
print(json.dumps(S, indent=1, default=str))
