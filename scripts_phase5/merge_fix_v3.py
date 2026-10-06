#!/usr/bin/env python3
"""
Merge the registry-fallback re-run (scripts_phase5/rerun_gpu_evidence_v3.sh) into the canonical output folders.
Only the regenerated (case x backbone) answers are replaced; raw CSV rows are swapped for the same keys and the
per-backbone summaries are recomputed with the generator's own aggregation.

Run (local, after rsync of outputs/fix_v3_{g30,g84,nm}):  python scripts_phase5/merge_fix_v3.py
"""
from __future__ import annotations

import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
JOBS = [  # (fix out-root, canonical gens dir, canonical raw csv, canonical summary csv)
    ("outputs/fix_v3_g30", "outputs/backbone_gens", "outputs/tables/backbone_ablation_raw.csv",
     "outputs/tables/backbone_ablation_summary.csv"),
    ("outputs/fix_v3_g84", "outputs/phase4/n100_expansion/gens", "outputs/phase4/n100_expansion/backbone_ablation_n100_raw.csv",
     "outputs/phase4/n100_expansion/backbone_ablation_n100_summary.csv"),
    ("outputs/fix_v3_nm", "outputs/nucmed_v2_oracle/gens", "outputs/nucmed_v2_oracle/backbone_ablation_n100_raw.csv",
     "outputs/nucmed_v2_oracle/backbone_ablation_n100_summary.csv"),
]


def summarize(df: pd.DataFrame) -> pd.DataFrame:   # same aggregation as run_backbone_ablation_n100.py
    return df.groupby("backbone").agg(
        n=("case_id", "count"), parse_ok_rate=("parse_ok", "mean"), mean_latency=("latency_sec", "mean"),
        median_latency=("latency_sec", "median"), mean_answer_chars=("answer_chars", "mean"),
        leak_rate=("cross_trial_leak_n", lambda s: float((s > 0).mean())),
        commit_rate=("decision", lambda s: float(s.isin(["likely_match", "unlikely_match"]).mean())),
        abstain_rate=("decision", lambda s: float(s.isin(["possible_match_insufficient_evidence", "cannot_determine"]).mean())),
        parse_fail_rate=("decision", lambda s: float((s == "parse_fail").mean())),
    ).reset_index()


def main() -> int:
    for fix, gens, raw_p, summ_p in JOBS:
        fix, gens, raw_p, summ_p = (ROOT / x for x in (fix, gens, raw_p, summ_p))
        n = 0
        for d in (fix / "gens").iterdir():
            for f in d.glob("*.json"):
                (gens / d.name).mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, gens / d.name / f.name)
                n += 1
        raw, new = pd.read_csv(raw_p), pd.read_csv(fix / "backbone_ablation_n100_raw.csv")
        key = lambda df: df["case_id"].astype(str) + "|" + df["backbone"].astype(str)
        assert set(key(new)) <= set(key(raw)), f"{fix.name}: regenerated keys not in the canonical raw CSV"
        merged = pd.concat([raw[~key(raw).isin(set(key(new)))], new[raw.columns]], ignore_index=True)
        assert len(merged) == len(raw), (fix.name, len(merged), len(raw))
        merged.to_csv(raw_p, index=False)
        summarize(merged).to_csv(summ_p, index=False)
        print(f"[merge] {fix.name}: {n} answers copied, {len(new)} raw rows replaced, {len(merged)} rows total")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
