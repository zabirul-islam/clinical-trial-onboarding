#!/usr/bin/env python3
"""
Expert review v2 — analysis of the four-question sheets (raters and LLM judges alike; same columns).
Pre-declared in outputs/expert_review/v2/ANALYSIS_PLAN.md.

Per sheet:  verdict distribution; statement accuracy (share marked correct, case-level cluster-bootstrap 95% CI);
            cases with >= 1 statement marked "?" and cases judged harmful (Clopper–Pearson 95% CI), harm also on the
            accept regime only (answers patients actually see); clarity; median seconds per case; full-text opened.
Per pair:   verdict kappa; statement-level kappa over all statements (c / w / u); any-"?" and harm: kappa, PABAK,
            positive / negative agreement; clarity linearly weighted kappa. Kappas carry case-level cluster-bootstrap
            95% CIs (statements are nested in cases). Rater–rater pairs are reported first (before adjudication).
            If returned/adjudicated.csv exists, each judge is compared with it and the pre-declared threshold is
            applied: judge validated on an item if kappa >= 0.6 and the lower 95% bound >= 0.4.
Strata:     all scored, general, nucmed, accept regime; per system is descriptive only.

Inputs: outputs/expert_review/v2/returned/*.csv (raters; adjudicated.csv = consensus), v2/judges/*.csv, v2/blind_key.csv
Run:    python scripts_phase5/expert_agreement_v2.py            (writes v2/agreement_report.md)
        python scripts_phase5/expert_agreement_v2.py --selftest
"""
from __future__ import annotations

import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
V2 = ROOT / "outputs" / "expert_review" / "v2"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from expert_agreement import clopper_pearson  # noqa: E402

VERDICTS, MARKS, CLARITY = ["right", "too_cautious", "wrong"], ["c", "w", "u"], ["no", "partly", "yes"]
N_BOOT, SEED, THRESH, LOWER = 2000, 0, 0.6, 0.4


def kappa(a, b, cats: list, weighted: bool = False) -> float:
    """Cohen's kappa; linear weights when `weighted` (cats in order)."""
    m = [(x, y) for x, y in zip(a, b) if x in cats and y in cats]
    if not m:
        return float("nan")
    k = len(cats)
    idx = {c: i for i, c in enumerate(cats)}
    o = np.zeros((k, k))
    for x, y in m:
        o[idx[x], idx[y]] += 1
    o /= o.sum()
    e = np.outer(o.sum(1), o.sum(0))
    w = (np.abs(np.subtract.outer(range(k), range(k))) / (k - 1)) if weighted else (1 - np.eye(k))
    de = (w * e).sum()
    return float("nan") if de == 0 else float(1 - (w * o).sum() / de)


def binary_agreement(a, b) -> dict:
    """PABAK and positive / negative agreement for two boolean lists (robust to skewed prevalence)."""
    a, b = np.asarray(a, bool), np.asarray(b, bool)
    both, neither, off = int((a & b).sum()), int((~a & ~b).sum()), int((a ^ b).sum())
    n = len(a)
    return {"pabak": round(2 * (both + neither) / n - 1, 3) if n else float("nan"),
            "pos_agree": round(2 * both / (2 * both + off), 3) if both + off else float("nan"),
            "neg_agree": round(2 * neither / (2 * neither + off), 3) if neither + off else float("nan")}


def marks(s: pd.Series) -> list[list[str]]:
    return [[p.partition(":")[2] for p in str(x).split(";") if p] for x in s.fillna("")]


def boot_ci(df: pd.DataFrame, stat) -> tuple[float, float]:
    """Case-level cluster bootstrap: resample cases (rows), recompute `stat` on the resampled frame."""
    rng = np.random.default_rng(SEED)
    vals = [stat(df.iloc[rng.integers(0, len(df), len(df))].reset_index(drop=True)) for _ in range(N_BOOT)]
    vals = [v for v in vals if v == v]
    return (round(float(np.percentile(vals, 2.5)), 3), round(float(np.percentile(vals, 97.5)), 3)) if vals else (np.nan,) * 2


def _rate(k: int, n: int) -> str:
    lo, hi = clopper_pearson(k, n)
    return f"{k}/{n} ({k / n:.1%}; 95% CI {lo:.3f}–{hi:.3f})" if n else ""


def summary(df: pd.DataFrame) -> dict:
    ms = marks(df["statements"])

    def acc(d):
        f = [v for m in marks(d["statements"]) for v in m]
        return f.count("c") / len(f) if f else float("nan")
    harm = df["harm"] == "yes"
    out = {"n_cases": len(df), "verdict": df["verdict"].value_counts().to_dict(),
           "statement_accuracy": f"{acc(df):.3f} {boot_ci(df, acc)}",
           "cases_with_not_in_trial": _rate(sum("u" in m for m in ms), len(df)),
           "cases_with_wrong_statement": int(sum("w" in m for m in ms)),
           "harm_yes": _rate(int(harm.sum()), len(df)),
           "clarity": df["clarity"].value_counts().to_dict()}
    if "regime" in df:
        acc_reg = df["regime"] == "accept"
        out["harm_yes_accept_regime"] = _rate(int((harm & acc_reg).sum()), int(acc_reg.sum()))
    secs = pd.to_numeric(df.get("seconds_on_case"), errors="coerce").dropna()
    if len(secs):
        out["median_seconds_per_case"] = float(secs.median())
        out["full_text_opened"] = f"{(df['full_text_opened'] == 'yes').mean():.0%}"
    return out


def pair(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    m = a.merge(b, on="blind_id", suffixes=("_a", "_b"))

    def k_verdict(d):
        return kappa(d["verdict_a"], d["verdict_b"], VERDICTS)

    def k_stmt(d):
        sa, sb = marks(d["statements_a"]), marks(d["statements_b"])
        fa = [v for x, y in zip(sa, sb) if len(x) == len(y) for v in x]
        fb = [v for x, y in zip(sa, sb) if len(x) == len(y) for v in y]
        return kappa(fa, fb, MARKS)

    def k_u(d):
        return kappa(["u" in x for x in marks(d["statements_a"])], ["u" in y for y in marks(d["statements_b"])],
                     [False, True])

    def k_harm(d):
        return kappa(d["harm_a"], d["harm_b"], ["no", "yes"])
    row = {"n": len(m)}
    for name, f in (("verdict_kappa", k_verdict), ("statement_kappa", k_stmt), ("any_not_in_trial_kappa", k_u),
                    ("harm_kappa", k_harm)):
        row[name] = round(f(m), 3)
        row[name + "_ci"] = boot_ci(m, f)
    ua, ub = ["u" in x for x in marks(m["statements_a"])], ["u" in y for y in marks(m["statements_b"])]
    row |= {f"not_in_trial_{k}": v for k, v in binary_agreement(ua, ub).items()}
    row |= {f"harm_{k}": v for k, v in binary_agreement(m["harm_a"] == "yes", m["harm_b"] == "yes").items()}
    row["clarity_wkappa"] = round(kappa(m["clarity_a"], m["clarity_b"], CLARITY, True), 3)
    return row


def verdict_on(row: dict) -> str:
    items = ("verdict", "any_not_in_trial", "harm")
    ok = [i for i in items if row[f"{i}_kappa"] >= THRESH and row[f"{i}_kappa_ci"][0] >= LOWER]
    return f"validated on {ok}" if ok else "not validated on any primary item"


def report(sheets: dict[str, pd.DataFrame], key: pd.DataFrame) -> str:
    sheets = {k: v.merge(key[["blind_id", "regime"]], on="blind_id", how="left") for k, v in sheets.items()}
    raters = [k for k in sheets if not k.startswith("judge_") and k != "adjudicated"]
    judges = [k for k in sheets if k.startswith("judge_")]
    lines = ["# Expert review v2 — agreement report",
             f"Pre-declared plan: ANALYSIS_PLAN.md. Bootstrap: {N_BOOT} case resamples, seed {SEED}. "
             f"Judge validated on an item if kappa >= {THRESH} and lower 95% bound >= {LOWER}.", ""]
    strata = {"all scored": set(key["blind_id"]), "general": set(key.loc[key.group == "general", "blind_id"]),
              "nucmed": set(key.loc[key.group == "nucmed", "blind_id"]),
              "accept regime (answers patients see)": set(key.loc[key.regime == "accept", "blind_id"])}
    strata |= {f"system={s} (descriptive)": set(g["blind_id"]) for s, g in key.groupby("system")}
    for name, ids in strata.items():
        sub = {k: v[v["blind_id"].isin(ids)] for k, v in sheets.items()}
        if not ids or not any(len(v) for v in sub.values()):
            continue
        lines += [f"## {name}", "", "| sheet | summary |", "|---|---|",
                  *[f"| {k} | {summary(v)} |" for k, v in sub.items() if len(v)], ""]
        order = list(combinations(raters, 2)) + [(j, r) for j in judges for r in raters + ["adjudicated"] if r in sub] \
            + list(combinations(judges, 2))
        rows = [{"pair": f"{x} ~ {y}", **pair(sub[x], sub[y])} for x, y in order if len(sub[x]) and len(sub[y])]
        if rows:
            lines += [pd.DataFrame(rows).to_markdown(index=False), ""]
        if name == "all scored" and "adjudicated" in sub:
            for r in rows:
                if r["pair"].endswith("~ adjudicated"):
                    lines.append(f"- **{r['pair']}**: {verdict_on(r)}")
            lines.append("")
    return "\n".join(lines)


def selftest() -> None:
    assert kappa(list("aabb"), list("aabb"), ["a", "b"]) == 1.0
    assert abs(kappa(["no", "partly", "yes"], ["no", "yes", "yes"], CLARITY, True) - 2 / 3) < 1e-9  # = sklearn
    ba = binary_agreement([True, False, False, False], [True, False, False, True])
    assert ba == {"pabak": 0.5, "pos_agree": round(2 / 3, 3), "neg_agree": 0.8}, ba
    key = pd.DataFrame({"blind_id": list("xyzw"), "group": ["general", "general", "nucmed", "general"],
                        "system": ["V-final", "B1_multi_rag", "V-final", "V-final"],
                        "regime": ["accept", "abstain", "abstain", "accept"]})
    r1 = pd.DataFrame({"blind_id": list("xyzw"), "verdict": ["right", "wrong", "right", "right"],
                       "statements": ["A1:c;A2:c", "A1:w;A2:u", "A1:c", "A1:c;A2:u"], "harm": ["no", "yes", "no", "yes"],
                       "clarity": ["yes", "partly", "yes", "no"], "seconds_on_case": [100, 200, 300, 120],
                       "full_text_opened": ["no", "yes", "no", "no"]})
    r2 = r1.assign(verdict=["right", "too_cautious", "right", "right"], statements=["A1:c;A2:c", "A1:w;A2:c", "A1:c", "A1:c;A2:u"])
    s = summary(r1.merge(key[["blind_id", "regime"]]))
    assert s["statement_accuracy"].startswith("0.571") and s["harm_yes"].startswith("2/4") \
        and s["harm_yes_accept_regime"].startswith("1/2") and s["median_seconds_per_case"] == 160, s
    p = pair(r1, r2)
    assert p["n"] == 4 and p["harm_kappa"] == 1.0 and len(p["verdict_kappa_ci"]) == 2, p
    rep = report({"r1": r1, "r2": r2, "judge_x": r2, "adjudicated": r1}, key)
    assert "## nucmed" in rep and "## accept regime" in rep and "judge_x ~ adjudicated" in rep
    print("[selftest] PASS")


def main() -> int:
    if "--selftest" in sys.argv:
        selftest()
        return 0
    key = pd.read_csv(V2 / "blind_key.csv")
    key = key[key["group"] != "practice"]
    sheets = {p.stem: pd.read_csv(p, dtype=str) for p in sorted((V2 / "returned").glob("*.csv"))}
    sheets |= {f"judge_{p.stem}": pd.read_csv(p, dtype=str) for p in sorted((V2 / "judges").glob("*.csv"))}
    if not sheets:
        print("[wait] no sheets yet (v2/returned/*.csv, v2/judges/*.csv)")
        return 0
    out = report(sheets, key)
    (V2 / "agreement_report.md").write_text(out)
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
