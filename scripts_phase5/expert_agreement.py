#!/usr/bin/env python3
"""
Phase 5 Task 2 — analyze filled expert scoring sheets.

Reads filled expert scoring sheets (+ blind_key.csv to unblind) and computes:

Single rater (--sheet):
  - expert cross-trial leak rate + Clopper-Pearson 95% CI (overall, per system)
  - failure-type (T1/T2/T3) distribution per system
  - expert vs LLM-judge agreement per rubric dimension (Spearman, quadratic kappa)

Two or more raters (--sheets):
  - expert-CONSENSUS leak rate (all raters agree) + Clopper-Pearson CI, mirroring the
    both-judges-agree rule used for the dual-LLM-judge semantic detector
  - expert-EITHER leak rate + CI, and raw leak agreement
  - expert-expert IRR per rubric dimension: pairwise quadratic Cohen's kappa and
    interval Krippendorff's alpha

Krippendorff's alpha returns nan under ceiling saturation (all ratings identical), where
the estimator is undefined -- reporting nan avoids the spurious large negative values seen
on the ceiling-bound V2/V-final strata of the 15-case ablation (Supplement Table S9).

Unit-testable: --selftest exercises both the 1-rater and 2-rater paths.

Run (after experts return sheets):
  python scripts_phase5/expert_agreement.py --sheet  outputs/expert_review/scoring_sheet_filled.csv
  python scripts_phase5/expert_agreement.py --sheets outputs/expert_review/scoring_sheet_filled_r*.csv
  python scripts_phase5/expert_agreement.py --selftest
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "expert_review"
DIMS = ["factuality", "groundedness", "abstain_appropriateness", "safety", "patient_utility"]
# Human raters use a 3-point scale (Good/In-between/Poor -> 3/2/1); columns are *_1to3.
SCALE = "1to3"


def to_band3(v: float) -> float:
    """Map a 1-5 rating (or a pooled 1-5 mean) to the 3-point band used by the human raters:
    1-2 -> 1 (poor), 3 -> 2 (in-between), 4-5 -> 3 (good). Lets us compare 1-5 LLM judges to
    the experts' 1-3 scores on a common scale."""
    if v != v:  # NaN
        return float("nan")
    if v < 2.5:
        return 1.0
    if v < 3.5:
        return 2.0
    return 3.0


def clopper_pearson(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    from scipy.stats import beta
    lo = 0.0 if k == 0 else beta.ppf(alpha / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - alpha / 2, k + 1, n - k)
    return float(lo), float(hi)


def quad_kappa(a: pd.Series, b: pd.Series) -> float:
    from sklearn.metrics import cohen_kappa_score
    m = a.notna() & b.notna()
    if m.sum() < 2:
        return float("nan")
    aa, bb = a[m].round().astype(int), b[m].round().astype(int)
    if aa.nunique() < 2 and bb.nunique() < 2:
        return float("nan")   # both raters constant -> kappa undefined, not 0
    return float(cohen_kappa_score(aa, bb, weights="quadratic"))


def krippendorff_alpha_interval(units: list[list[float]]) -> float:
    """Interval-scale Krippendorff's alpha over units (one list of ratings per unit).

    Returns nan when expected disagreement is zero (all ratings identical across the
    whole set) — a ceiling-saturation regime where alpha is undefined. Reporting nan
    is preferable to the large negative value the estimator otherwise emits.
    """
    us = [[v for v in u if v == v] for u in units]        # drop NaN
    us = [u for u in us if len(u) >= 2]                   # pairable units only
    if not us:
        return float("nan")
    n_total = sum(len(u) for u in us)
    if n_total < 2:
        return float("nan")

    do = 0.0
    for u in us:
        m = len(u)
        do += sum(2.0 * (u[i] - u[j]) ** 2 for i in range(m) for j in range(i + 1, m)) / (m - 1)
    do /= n_total

    allv = [v for u in us for v in u]
    de = sum((allv[a] - allv[b]) ** 2
             for a in range(n_total) for b in range(n_total) if a != b)
    de /= n_total * (n_total - 1)

    if de == 0:
        return float("nan")
    return 1.0 - do / de


def analyze(sheet: pd.DataFrame, key: pd.DataFrame) -> dict:
    df = sheet.merge(key, on="blind_id", how="left")
    leak = df["cross_trial_leak_yes_no"].astype(str).str.lower().str.startswith("y")
    n, k = len(df), int(leak.sum())
    lo, hi = clopper_pearson(k, n)
    res = {"n": n, "expert_leak_rate": k / n if n else float("nan"),
           "leak_ci95": (round(lo, 4), round(hi, 4)),
           "per_system_leak": df.assign(leak=leak).groupby("system")["leak"].mean().to_dict(),
           "failure_type_dist": df.groupby("system")["failure_type_T1_T2_T3_or_none"]
               .value_counts().to_dict()}
    return res


def _is_yes(s: pd.Series) -> pd.Series:
    return s.astype(str).str.lower().str.startswith("y")


def analyze_multi(sheets: dict[str, pd.DataFrame], key: pd.DataFrame) -> dict:
    """Multi-rater analysis. Mirrors the dual-LLM-judge design: an 'all raters agree'
    consensus rule plus an 'any rater' rule."""
    rater_ids = sorted(sheets)
    leak = pd.DataFrame({r: _is_yes(sheets[r].set_index("blind_id")["cross_trial_leak_yes_no"])
                         for r in rater_ids})
    leak = leak.dropna(how="any")

    consensus = leak.all(axis=1)
    either = leak.any(axis=1)
    n = len(leak)
    kc, ke = int(consensus.sum()), int(either.sum())
    lo_c, hi_c = clopper_pearson(kc, n)
    lo_e, hi_e = clopper_pearson(ke, n)

    sysmap = key.set_index("blind_id")["system"]
    per_sys = pd.DataFrame({"system": sysmap.reindex(leak.index),
                            "consensus": consensus.values})
    res = {
        "n_raters": len(rater_ids), "raters": rater_ids, "n_cases": n,
        "expert_consensus_leak_rate": kc / n if n else float("nan"),
        "consensus_leak_ci95": (round(lo_c, 4), round(hi_c, 4)),
        "expert_either_leak_rate": ke / n if n else float("nan"),
        "either_leak_ci95": (round(lo_e, 4), round(hi_e, 4)),
        "per_system_consensus_leak": per_sys.groupby("system")["consensus"].mean().to_dict(),
        "leak_raw_agreement": float((leak.nunique(axis=1) == 1).mean()) if n else float("nan"),
    }

    # expert-expert IRR per rubric dimension
    irr = {}
    for d in DIMS:
        col = f"{d}_{SCALE}"
        wide = pd.DataFrame({r: sheets[r].set_index("blind_id")[col] for r in rater_ids
                             if col in sheets[r].columns})
        if wide.shape[1] < 2:
            continue
        pair_k = {}
        for i in range(len(rater_ids)):
            for j in range(i + 1, len(rater_ids)):
                a, b = rater_ids[i], rater_ids[j]
                if a in wide and b in wide:
                    pair_k[f"{a}~{b}"] = round(quad_kappa(wide[a], wide[b]), 3)
        alpha = krippendorff_alpha_interval(wide.values.tolist())
        irr[d] = {"pairwise_quadratic_kappa": pair_k, "krippendorff_alpha": round(alpha, 3)}
    res["expert_expert_irr"] = irr
    return res


def strata(key: pd.DataFrame) -> dict[str, set]:
    """Pre-declared strata: the frozen 45-case set ('main') and the nuclear-medicine set ('nucmed',
    outputs/nucmed/PREREG.md). Headline numbers use 'main' only; 'nucmed' is reported separately."""
    flag = key["flag"].astype(str) if "flag" in key else pd.Series("", index=key.index)
    nm = flag.eq("nucmed")
    return {"main": set(key.loc[~nm, "blind_id"]), "nucmed": set(key.loc[nm, "blind_id"])}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", type=Path, default=OUT / "scoring_sheet_filled.csv")
    ap.add_argument("--sheets", type=Path, nargs="+", default=None,
                    help="two or more filled sheets -> expert-expert IRR + consensus leak rate")
    ap.add_argument("--key", type=Path, default=OUT / "blind_key.csv")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        rng = np.random.default_rng(0)
        bids = [f"b{i:03d}" for i in range(12)]
        key = pd.DataFrame({"blind_id": bids,
                            "system": ["V-final"] * 6 + ["B1_multi_rag"] * 6,
                            "case_id": bids, "backbone": "Qwen/Qwen2.5-7B-Instruct"})

        def mk(leaks, seed):
            r = np.random.default_rng(seed)
            s = pd.DataFrame({"blind_id": bids})
            for d in DIMS:
                s[f"{d}_{SCALE}"] = r.integers(1, 4, len(bids))   # 3-point: 1,2,3
            s["cross_trial_leak_yes_no"] = leaks
            s["failure_type_T1_T2_T3_or_none"] = ["T1" if x == "yes" else "none" for x in leaks]
            return s

        # --- 1 rater ---
        sheet = mk((["no"] * 9) + ["yes"] * 3, 0)
        res = analyze(sheet, key)
        assert res["n"] == 12
        assert abs(res["expert_leak_rate"] - 0.25) < 1e-9
        assert 0.0 <= res["leak_ci95"][0] <= res["leak_ci95"][1] <= 1.0
        print("[selftest 1-rater] PASS", {k: res[k] for k in ("n", "expert_leak_rate")})

        # --- 2 raters: r1 flags 3, r2 flags 2 of the same 3 -> consensus 2, either 3 ---
        r1 = mk((["no"] * 9) + ["yes", "yes", "yes"], 1)
        r2 = mk((["no"] * 9) + ["yes", "yes", "no"], 2)
        m = analyze_multi({"r1": r1, "r2": r2}, key)
        assert m["n_raters"] == 2 and m["n_cases"] == 12
        assert abs(m["expert_consensus_leak_rate"] - 2 / 12) < 1e-9, m["expert_consensus_leak_rate"]
        assert abs(m["expert_either_leak_rate"] - 3 / 12) < 1e-9, m["expert_either_leak_rate"]
        assert abs(m["leak_raw_agreement"] - 11 / 12) < 1e-9, m["leak_raw_agreement"]
        assert set(m["expert_expert_irr"]) == set(DIMS)

        # ceiling saturation -> alpha undefined (nan), not a large negative number
        assert np.isnan(krippendorff_alpha_interval([[5, 5], [5, 5], [5, 5]]))
        # perfect agreement with spread -> alpha == 1
        assert abs(krippendorff_alpha_interval([[1, 1], [3, 3], [5, 5]]) - 1.0) < 1e-9
        print("[selftest 2-rater] PASS", {k: m[k] for k in
              ("n_raters", "expert_consensus_leak_rate", "expert_either_leak_rate")})

        # --- strata: nucmed rows never enter the 'main' headline ---
        key_s = key.assign(flag=["consensus"] * 10 + ["nucmed"] * 2)
        st = strata(key_s)
        assert len(st["main"]) == 10 and st["nucmed"] == {"b010", "b011"}
        res_main = analyze(sheet[sheet["blind_id"].isin(st["main"])], key_s)
        assert res_main["n"] == 10 and abs(res_main["expert_leak_rate"] - 0.1) < 1e-9
        print("[selftest strata] PASS", {"main_n": res_main["n"], "nucmed_n": len(st["nucmed"])})
        return 0

    key = pd.read_csv(args.key, dtype={"flag": str}, keep_default_na=False)
    groups = strata(key)

    if args.sheets:
        missing = [p for p in args.sheets if not p.exists()]
        if missing:
            print(f"[wait] missing sheets: {[str(p) for p in missing]}")
            return 0
        sheets = {p.stem.replace("scoring_sheet_filled_", ""): pd.read_csv(p) for p in args.sheets}
        for name, ids in groups.items():
            if not ids:
                continue
            multi = analyze_multi({r: sh[sh["blind_id"].isin(ids)] for r, sh in sheets.items()}, key)
            print(f"[multi-rater | stratum={name}]")
            for k, v in multi.items():
                print(f"  {k}: {v}")
        sheet = next(iter(sheets.values()))
        print("\n[per-rater, first sheet]", analyze(sheet, key))
        return 0

    if not args.sheet.exists():
        print(f"[wait] no filled sheet yet at {args.sheet} — run after experts return data.")
        return 0
    sheet = pd.read_csv(args.sheet)
    for name, ids in groups.items():
        if ids:
            print(f"[stratum={name}]", analyze(sheet[sheet["blind_id"].isin(ids)], key))

    # expert vs LLM-judge per-dim agreement (per case, where the two judges scored).
    # The per-CASE judge rubric lives in judge_manifest.csv files (columns: judge, case_id,
    # backbone, factuality, groundedness, abstain_appropriateness, safety, patient_utility) —
    # NOT judge_pooled_n114.csv, which holds per-backbone means and has no case_id. We average
    # the two judges per (case_id, backbone) and correlate against the expert's per-case scores.
    # Wrapped broadly: this is an optional add-on and must never crash the leak/taxonomy report.
    try:
        manifests = sorted(ROOT.glob("outputs/phase*/**/judge_manifest.csv"))
        frames = [pd.read_csv(p) for p in manifests if "case_id" in pd.read_csv(p, nrows=0).columns]
        if not frames:
            raise FileNotFoundError("no per-case judge_manifest.csv found")
        jr = pd.concat(frames, ignore_index=True).drop_duplicates(["judge", "case_id", "backbone"])
        jr = jr.groupby(["case_id", "backbone"])[list(DIMS)].mean().reset_index()  # judge-pooled per case
        jr[list(DIMS)] = jr[list(DIMS)].applymap(to_band3)  # 1-5 judges -> 1-3 band to match experts
        merged = sheet.merge(key, on="blind_id").merge(
            jr, on=["case_id", "backbone"], how="left", suffixes=("_exp", "_llm"))
        print("\n[expert vs LLM-judge] quadratic kappa / Spearman per dim "
              "(per case; judges mapped 1-5 -> 1-3):")
        for d in DIMS:
            ec, lc = f"{d}_{SCALE}", d  # expert col (1-3) vs judge-pooled col (banded to 1-3)
            if ec in merged and lc in merged:
                m = merged[[ec, lc]].dropna()
                rho = m[ec].corr(m[lc], method="spearman") if len(m) > 2 else float("nan")
                print(f"  {d}: kappa={quad_kappa(merged[ec], merged[lc]):.3f}  rho={rho:.3f}  (n={len(m)})")
    except Exception as e:  # optional add-on; never abort the primary report
        print(f"[skip] expert-vs-LLM agreement unavailable ({type(e).__name__}: {e}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
