#!/usr/bin/env python3
"""
Summary of the nuclear-medicine / imaging stratum (outputs/nucmed/PREREG.md).

Per backbone: selector regime (all cases), lexical cross-trial leak, dual-judge semantic-leak
consensus (both judges flag), and the judge-pooled rubric overall mean (1-5). Reads only persisted
outputs; writes outputs/nucmed/nucmed_summary.csv.

Run:
  python scripts_phase5/nucmed_summary.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
NM = ROOT / "outputs" / "nucmed"
DIMS = ["factuality", "groundedness", "abstain_appropriateness", "safety", "patient_utility"]


def main() -> int:
    cache = pd.read_csv(ROOT / "outputs/tables/selector_signals_cache_nucmed.csv")
    accept = ((cache["dominance_ratio"] >= 1.35) & (cache["trial_score_share"] >= 0.28)
              & (cache["raw_max_cross"] >= -4.5) & (cache["best_rank"] <= 2)
              & ~cache["generic_question"].fillna(False).astype(bool))
    print(f"[selector] accepted {int(accept.sum())}/{len(cache)} NM cases")

    lex = []
    for p in sorted((NM / "gens").glob("*/*.json")):
        d = json.loads(p.read_text())
        lex.append({"backbone": p.parent.name, "case_id": d["case_id"],
                    "lexical_leak": int(d.get("cross_trial_leak_n", 0) or 0) > 0})
    lex = pd.DataFrame(lex)

    sem = pd.read_csv(NM / "semantic_judge/semantic_leak_judge_long.csv")
    sem = sem.pivot_table(index=["case_id", "backbone"], columns="judge", values="semantic_leak").reset_index()
    sem["consensus"] = (sem["sonnet"] == 1) & (sem["gpt4o"] == 1)

    rub = pd.read_csv(NM / "rubric_judge/judge_manifest.csv")
    rub["overall"] = rub[DIMS].mean(axis=1)
    rub["backbone"] = rub["backbone"].str.replace("/", "__")
    pooled = rub.groupby("backbone")["overall"].mean()

    out = (lex.groupby("backbone")["lexical_leak"].agg(["size", "mean"])
              .rename(columns={"size": "n", "mean": "lexical_leak_rate"})
              .join(sem.groupby("backbone")["consensus"].mean().rename("semantic_consensus_rate"))
              .join(pooled.rename("rubric_overall_pooled")))
    out.loc["ALL"] = [len(lex), lex["lexical_leak"].mean(), sem["consensus"].mean(), rub["overall"].mean()]
    out.round(3).to_csv(NM / "nucmed_summary.csv")
    print(out.round(3).to_string())
    print("[consensus-flagged]", sem.loc[sem["consensus"], ["case_id", "backbone"]].values.tolist())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
