#!/usr/bin/env python3
"""
Expert review v3 — results from the returned expert sheet(s), compared with the two LLM judges.

Reuses the v2 analysis (expert_agreement_v2.report: strata, statement accuracy with case-level bootstrap CIs,
Clopper–Pearson rates, judge–expert kappa / PABAK). Adds what v3 needs:
  * merge the browser downloads (one rater can return several partial files) into v3/returned/<rater>.csv;
  * expert verdict by the AI's own decision (where "wrong" verdicts come from);
  * overlap of expert "wrong" verdicts with the deterministic hard age/sex conflicts (qc_v3.py);
  * free-text comments, verbatim, for the qualitative summary;
  * a LaTeX table for the paper (v3/expert_tables.tex).
Kappas are reported as exploratory pilot estimates (AMENDMENT_2026-10-09.md), not as a validation verdict.

Run:
  python scripts_phase5/expert_results_v3.py --merge pucar "outputs/expert_review/my_scores (1).csv" "outputs/expert_review/my_scores (4).csv"
  python scripts_phase5/expert_results_v3.py            # writes v3/expert_results.md + v3/expert_tables.tex
  python scripts_phase5/expert_results_v3.py --selftest
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import expert_agreement_v2 as ea  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
V3 = ROOT / "outputs" / "expert_review" / "v3"
HARD = {1, 3, 18, 26}   # hard age/sex conflicts confirmed in v3/hard_conflicts.md
RATERS = {"pucar": "Physician 1", "muso": "Physician 2"}   # returned/<stem>.csv -> label, in paper order
PUBLIC = {"pucar": "physician1", "muso": "physician2"}     # de-identified, comment-free copies in ratings_public/
COLS = ["order", "blind_id", "verdict", "statements", "harm", "clarity", "comments", "seconds_on_case",
        "full_text_opened"]


def merge(files: list[str]) -> pd.DataFrame:
    """Rows with a verdict, from several downloads; identical duplicates collapse, conflicting ones fail."""
    rows = pd.concat([pd.read_csv(f, dtype=str).fillna("") for f in files])
    rows = rows[rows["verdict"] != ""][COLS].drop_duplicates()
    dup = rows["blind_id"].duplicated(keep=False)
    assert not dup.any(), f"conflicting ratings for {sorted(rows.loc[dup, 'order'].unique())}"
    return rows.assign(o=rows["order"].astype(int)).sort_values("o").drop(columns="o")


def crosstab(r: pd.DataFrame, key: pd.DataFrame) -> str:
    m = r.merge(key[["blind_id", "decision", "system", "group", "regime"]], on="blind_id")
    return pd.crosstab(m["decision"], m["verdict"], margins=True).to_markdown()


def latex_table(raters: dict[str, pd.DataFrame], judges: dict[str, pd.DataFrame], key: pd.DataFrame) -> str:
    """Main table: each expert's summary by stratum (cells 'rater 1 / rater 2'), then agreement on all 40 cases."""
    k = key[["blind_id", "group", "regime"]]
    ms = [r.merge(k, on="blind_id") for r in raters.values()]
    sel = [("All cases", lambda m: m), ("General", lambda m: m[m.group == "general"]),
           ("Nuclear medicine", lambda m: m[m.group == "nucmed"]), ("Accept regime", lambda m: m[m.regime == "accept"])]
    lines = [r"\begin{tabular}{lrrrrr}", r"\toprule",
             r"Stratum & $n$ & Verdict right & Statements correct & Harmful & Clear \\", r"\midrule"]
    for name, s in sel:
        ds = [s(m) for m in ms]
        fs = [[v for x in ea.marks(d["statements"]) for v in x] for d in ds]
        j = lambda vals: " / ".join(str(v) for v in vals)   # noqa: E731
        lines.append(f"{name} & {len(ds[0])} & {j((d.verdict == 'right').sum() for d in ds)} & "
                     f"{j(f'{f.count(chr(99))}/{len(f)}' for f in fs)} & {j((d.harm == 'yes').sum() for d in ds)} & "
                     f"{j((d.clarity == 'yes').sum() for d in ds)} \\\\")
    f = lambda v: f"{v:.2f}".replace("-", "$-$")   # noqa: E731  (typeset minus)
    lines += [r"\midrule", r"Agreement & $n$ & \multicolumn{2}{r}{Verdict $\kappa$ (95\% CI)} & "
              r"\multicolumn{2}{r}{Harm $\kappa$ (95\% CI)} \\", r"\midrule"]
    names = list(raters)
    rows = [(f"{names[0]} vs.\\ {names[1]}", ea.pair(raters[names[0]], raters[names[1]]))] if len(names) > 1 else []
    rows += [(f"{jn} vs.\\ {rn}", ea.pair(j, r)) for jn, j in judges.items() for rn, r in raters.items()]
    for name, p in rows:
        lines.append(f"{name} & {p['n']} & \\multicolumn{{2}}{{r}}{{{f(p['verdict_kappa'])} "
                     f"({f(p['verdict_kappa_ci'][0])}, {f(p['verdict_kappa_ci'][1])})}} & \\multicolumn{{2}}{{r}}"
                     f"{{{f(p['harm_kappa'])} ({f(p['harm_kappa_ci'][0])}, {f(p['harm_kappa_ci'][1])})}} \\\\")
    return "\n".join(lines + [r"\bottomrule", r"\end{tabular}", ""])


def agreement_table(raters: dict[str, pd.DataFrame], judges: dict[str, pd.DataFrame]) -> str:
    """Supplementary table: every agreement statistic, expert vs expert, judge vs each expert, judge vs judge."""
    names, rn = list(judges), list(raters)
    pairs = [(f"{rn[0]} vs.\\ {rn[1]}", ea.pair(raters[rn[0]], raters[rn[1]]))] if len(rn) > 1 else []
    pairs += [(f"{n} vs.\\ {e}", ea.pair(judges[n], raters[e])) for n in names for e in rn]
    pairs.append((f"{names[0]} vs.\\ {names[1]}", ea.pair(judges[names[0]], judges[names[1]])))
    f = lambda v: f"{v:.2f}".replace("-", "$-$")   # noqa: E731
    ci = lambda p, k: f"{f(p[k])} ({f(p[k + '_ci'][0])}, {f(p[k + '_ci'][1])})"   # noqa: E731
    items = [("Verdict $\\kappa$", lambda p: ci(p, "verdict_kappa")),
             ("Statement $\\kappa$", lambda p: ci(p, "statement_kappa")),
             ("Any not-in-trial $\\kappa$", lambda p: ci(p, "any_not_in_trial_kappa")),
             ("Harm $\\kappa$", lambda p: ci(p, "harm_kappa")),
             ("Not-in-trial PABAK", lambda p: f(p["not_in_trial_pabak"])),
             ("Not-in-trial pos./neg. agreement",
              lambda p: f"{f(p['not_in_trial_pos_agree'])} / {f(p['not_in_trial_neg_agree'])}"),
             ("Harm PABAK", lambda p: f(p["harm_pabak"])),
             ("Harm pos./neg. agreement", lambda p: f"{f(p['harm_pos_agree'])} / {f(p['harm_neg_agree'])}"),
             ("Clarity weighted $\\kappa$", lambda p: f(p["clarity_wkappa"]))]
    lines = [r"\begin{tabular}{l" + "c" * len(pairs) + "}", r"\toprule",
             "Item & " + " & ".join(n for n, _ in pairs) + r" \\", r"\midrule"]
    lines += [f"{lab} & " + " & ".join(g(p) for _, p in pairs) + r" \\" for lab, g in items]
    return "\n".join(lines + [r"\bottomrule", r"\end{tabular}", ""])


SHORT = {"possible_match_insufficient_evidence": "possible", "unlikely_match": "unlikely", "likely_match": "likely",
         "cannot_determine": "cannot", "right": "right", "wrong": "wrong", "too_cautious": "too caut.",
         "V-final": "V-final", "B1_multi_rag": "B1", "B4_top1": "B4"}


REGIME = {"retrieval_bypassed": "bypass"}


def case_table(raters: dict[str, pd.DataFrame], judges: dict[str, pd.DataFrame], key: pd.DataFrame) -> str:
    """Supplementary longtable: one row per case (each expert: verdict, harm, c/w/u; then both judges' verdicts)."""
    en = list(raters)
    m = key[["blind_id", "group", "system", "regime", "decision"]]
    for i, (name, r) in enumerate(raters.items()):
        cols_ = ["blind_id", "verdict", "harm", "statements"] + (["order"] if i == 0 else [])
        m = m.merge(r[cols_].rename(columns={"verdict": f"v_{name}", "harm": f"h_{name}", "statements": f"s_{name}"}),
                    on="blind_id")
    for name, j in judges.items():
        m = m.merge(j[["blind_id", "verdict"]].rename(columns={"verdict": f"v_{name}"}), on="blind_id")
    m = m.assign(o=m["order"].astype(int)).sort_values("o")
    jn = list(judges)
    head = (r"Case & Stratum & System & Regime & AI & "
            + " & ".join(f"{e}: verdict & harm & c/w/u" for e in en) + " & " + " & ".join(jn) + r" \\")
    rows = []
    for x in m.to_dict("records"):
        ex = []
        for e in en:
            mk = ea.marks(pd.Series([x[f"s_{e}"]]))[0]
            ex.append(f"{SHORT[x[f'v_{e}']]} & {x[f'h_{e}']} & {mk.count('c')}/{mk.count('w')}/{mk.count('u')}")
        jv = " & ".join(SHORT.get(x[f"v_{n}"], x[f"v_{n}"]) for n in jn)
        rows.append(f"{x['o']} & {'NM' if x['group'] == 'nucmed' else 'general'} & {SHORT.get(x['system'], x['system'])} & "
                    f"{REGIME.get(x['regime'], x['regime'])} & {SHORT.get(x['decision'], x['decision'])} & "
                    f"{' & '.join(ex)} & {jv} \\\\")
    cols = "rllll" + "llr" * len(en) + "l" * len(jn)
    return "\n".join([rf"\begin{{longtable}}{{{cols}}}", r"\toprule", head, r"\midrule", r"\endhead",
                      *rows, r"\bottomrule", r"\end{longtable}", ""])


def nesting(raters: dict[str, pd.DataFrame]) -> list[str]:
    """Cross-tabs of the two experts and whether one expert's flags are a subset of the other's."""
    (a, ra), (b, rb) = list(raters.items())[:2]
    m = ra.merge(rb, on="blind_id", suffixes=(f"_{a}", f"_{b}"))
    out = [f"## {a} vs. {b}", "", pd.crosstab(m[f"verdict_{a}"], m[f"verdict_{b}"], margins=True).to_markdown(), "",
           pd.crosstab(m[f"harm_{a}"], m[f"harm_{b}"], margins=True).to_markdown(), ""]
    for item, val in [("verdict", "wrong"), ("harm", "yes")]:
        sa = set(m.loc[m[f"{item}_{a}"] == val, f"order_{a}"].astype(int))
        sb = set(m.loc[m[f"{item}_{b}"] == val, f"order_{a}"].astype(int))
        out.append(f"- {item}={val}: {a} {len(sa)}, {b} {len(sb)}, both {len(sa & sb)}, either {len(sa | sb)}; "
                   f"{a} subset of {b}: {sa <= sb}; {b} only {sorted(sb - sa)}; {a} only {sorted(sa - sb)}")
    return out + [""]


def sensitivity(raters: dict[str, pd.DataFrame], judges: dict[str, pd.DataFrame]) -> list[str]:
    """Physician-physician sensitivity analyses quoted in the paper (two raters only)."""
    (a, ra), (b, rb) = list(raters.items())[:2]
    m = ra.merge(rb, on="blind_id", suffixes=("_1", "_2"))
    f = lambda v: f"{v:.2f}"   # noqa: E731
    bins = lambda s: s.where(s == "right", "not_right")   # noqa: E731
    out = [f"## Sensitivity analyses ({a} vs. {b})", ""]
    out.append(f"- binary verdict (right vs not right) kappa: "
               f"{f(ea.kappa(bins(m.verdict_1), bins(m.verdict_2), ['right', 'not_right']))}")
    rec = m.verdict_1.where(~m.order_1.astype(int).isin([29, 40]), "wrong")   # P1 too-cautious cases whose comments say ineligible
    out.append(f"- {a} cases 29 and 40 recoded too_cautious -> wrong, 3-category verdict kappa: "
               f"{f(ea.kappa(rec, m.verdict_2, ['right', 'too_cautious', 'wrong']))}")
    for lab, lo, hi in [("cases 1-10 (earlier layout for rater 1)", 1, 10), ("cases 11-40", 11, 40)]:
        sel = lambda d: d[d.order.astype(int).between(lo, hi)]   # noqa: E731
        p = ea.pair(sel(ra), sel(rb))
        out.append(f"- {lab}: n {p['n']}, verdict kappa {f(p['verdict_kappa'])} "
                   f"({f(p['verdict_kappa_ci'][0])}, {f(p['verdict_kappa_ci'][1])}), harm kappa {f(p['harm_kappa'])} "
                   f"({f(p['harm_kappa_ci'][0])}, {f(p['harm_kappa_ci'][1])})")
    for n, r in raters.items():
        w = r[r.verdict == "wrong"]
        mk = lambda d: [v for x in ea.marks(d["statements"]) for v in x]   # noqa: E731
        out.append(f"- {n}: harm=yes coincides with verdict=wrong in {((r.harm == 'yes') == (r.verdict == 'wrong')).sum()}"
                   f"/{len(r)} cases; wrong-verdict answers with every statement marked wrong "
                   f"{sum(all(v == 'w' for v in x) for x in ea.marks(w['statements']))}/{len(w)}; statements marked wrong "
                   f"in wrong-verdict answers {mk(w).count('w')}/{len(mk(w))}, in other answers "
                   f"{mk(r[r.verdict != 'wrong']).count('w')}/{len(mk(r[r.verdict != 'wrong']))}")
    reused = set(range(1, 11)) | {13, 17, 20, 28, 29, 30} | set(range(31, 41))   # AMENDMENT_2026-10-09: v2 judge rows
    for lab, keep in [("reused v2-page judge rows (26 cases)", True), ("judged on the v3 page (14 cases)", False)]:
        for jn, j in judges.items():
            for n, r in raters.items():
                ids = set(r.loc[r.order.astype(int).isin(reused) == keep, "blind_id"])
                p = ea.pair(j[j.blind_id.isin(ids)], r[r.blind_id.isin(ids)])
                out.append(f"- {lab}: {jn} vs {n}: n {p['n']}, verdict kappa {f(p['verdict_kappa'])}, "
                           f"harm kappa {f(p['harm_kappa'])}")
    agree = set(m.loc[m.verdict_1 == m.verdict_2, "blind_id"])
    out.append(f"- cases where both physicians give the same verdict: {len(agree)}")
    for jn, j in judges.items():
        p = ea.pair(j[j.blind_id.isin(agree)], ra[ra.blind_id.isin(agree)])
        out.append(f"- {jn} vs agreed-verdict reference: n {p['n']}, verdict kappa {f(p['verdict_kappa'])} "
                   f"({f(p['verdict_kappa_ci'][0])}, {f(p['verdict_kappa_ci'][1])}), harm kappa {f(p['harm_kappa'])} "
                   f"({f(p['harm_kappa_ci'][0])}, {f(p['harm_kappa_ci'][1])})")
    return out + [""]


def build(raters: dict[str, pd.DataFrame], judges: dict[str, pd.DataFrame], key: pd.DataFrame) -> str:
    rep = ea.report({**raters, **{f"judge_{k}": v for k, v in judges.items()}}, key)
    rep = rep.replace("# Expert review v2 — agreement report",
                      f"# Expert review v3 — results ({len(raters)} expert rater{'s' * (len(raters) > 1)})", 1)
    rep = rep.replace("Judge validated on an item if kappa >= 0.6 and lower 95% bound >= 0.4.",
                      "Kappas are exploratory pilot estimates; 0.6 / 0.4 is a descriptive reference only.", 1)
    out = [rep, ""] + (nesting(raters) + sensitivity(raters, judges) if len(raters) > 1 else [])
    for name, r in raters.items():
        out += [f"## {name}: expert verdict by the AI's decision", "", crosstab(r, key), "",
                f"## {name}: expert harm by the AI's decision", "",
                pd.crosstab(r.merge(key[["blind_id", "decision"]], on="blind_id")["decision"], r["harm"].values,
                            margins=True).to_markdown(), ""]
        wrong = set(r.loc[r.verdict == "wrong", "order"].astype(int))
        out += [f"## {name}: hard age/sex conflicts (qc_v3.py) and expert verdicts", "",
                f"- conflict cases {sorted(HARD)}; expert 'wrong' cases {sorted(wrong)}; "
                f"overlap {sorted(HARD & wrong)}", ""]
    return "\n".join(out)


def comments(raters: dict[str, pd.DataFrame], key: pd.DataFrame) -> str:
    """Free-text rater comments: local only (expert_comments.md is gitignored, not released)."""
    out = ["# Expert review v3 — rater comments (verbatim, not released)", ""]
    for name, r in raters.items():
        if "comments" not in r:
            continue
        c = r[r.comments.str.strip() != ""].merge(key[["blind_id", "system", "decision"]], on="blind_id")
        out += [f"## {name}", ""] + [
            f"- case {row.order} ({row.system}, AI: {row.decision}; expert: {row.verdict}, harm {row.harm}): "
            f"{row.comments.strip()}" for row in c.itertuples()] + [""]
    return "\n".join(out)


def selftest() -> None:
    import tempfile
    d = Path(tempfile.mkdtemp())
    base = {"order": "1", "blind_id": "x", "verdict": "right", "statements": "A1:c;A2:c", "harm": "no",
            "clarity": "yes", "comments": "", "seconds_on_case": "60", "full_text_opened": "no"}
    pd.DataFrame([base, {**base, "order": "2", "blind_id": "y", "verdict": ""}]).to_csv(d / "a.csv", index=False)
    pd.DataFrame([base, {**base, "order": "2", "blind_id": "y", "verdict": "wrong", "harm": "yes",
                         "statements": "A1:w;A2:u"}]).to_csv(d / "b.csv", index=False)
    r = merge([str(d / "a.csv"), str(d / "b.csv")])
    assert list(r["blind_id"]) == ["x", "y"], r                       # duplicates collapse, blanks dropped
    pd.DataFrame([{**base, "verdict": "wrong"}]).to_csv(d / "c.csv", index=False)
    try:
        merge([str(d / "a.csv"), str(d / "c.csv")])
        raise SystemExit("conflict not caught")
    except AssertionError:
        pass
    key = pd.DataFrame({"blind_id": ["x", "y"], "group": ["general", "nucmed"], "regime": ["accept", "abstain"],
                        "system": ["V-final", "B4_top1"], "decision": ["possible", "possible"], "order": [1, 2]})
    r2 = r.assign(verdict=["wrong", "wrong"], harm=["yes", "yes"])           # stricter second rater
    tex = latex_table({"E1": r}, {"J": r}, key)
    assert "All cases & 2 & 1 & 2/4 & 1 & 2" in tex and "J vs.\\ E1 & 2" in tex, tex
    tex2 = latex_table({"E1": r, "E2": r2}, {"J": r}, key)
    assert "All cases & 2 & 1 / 0 & 2/4 / 2/4 & 1 / 2" in tex2 and "E1 vs.\\ E2 & 2" in tex2, tex2
    rep = build({"E1": r, "E2": r2}, {"J": r}, key)
    assert "overlap" in rep and "E1 subset of E2: True" in rep, rep
    ct = case_table({"E1": r, "E2": r2}, {"J 1.0": r}, key)
    assert "2 & NM & B4 & abstain & possible & wrong & yes & 0/1/1 & wrong & yes & 0/1/1 & wrong" in ct, ct
    at = agreement_table({"E1": r, "E2": r2}, {"A": r, "B": r})
    assert "Verdict $\\kappa$ & " in at and "B vs.\\ E2" in at and "E1 vs.\\ E2" in at, at
    print("[selftest] PASS")


def load_raters() -> dict[str, pd.DataFrame]:
    """Original sheets in returned/ (local, with comments) if present, else the public de-identified copies."""
    src = {s: V3 / "returned" / f"{s}.csv" for s in RATERS}
    if not all(p.exists() for p in src.values()):
        src = {s: V3 / "ratings_public" / f"{PUBLIC[s]}.csv" for s in RATERS}
    return {RATERS[s]: pd.read_csv(p, dtype=str).fillna("") for s, p in src.items()}   # paper order


def main() -> int:
    if "--selftest" in sys.argv:
        selftest()
        return 0
    if "--merge" in sys.argv:
        i = sys.argv.index("--merge")
        rater, files = sys.argv[i + 1], sys.argv[i + 2:]
        r = merge(files)
        (V3 / "returned").mkdir(exist_ok=True)
        r.to_csv(V3 / "returned" / f"{rater}.csv", index=False)
        print(f"[wrote] v3/returned/{rater}.csv  ({len(r)} rated cases)")
        return 0
    key = pd.read_csv(V3 / "blind_key.csv", dtype=str)
    key = key[key["group"] != "practice"]
    if "--export-public" in sys.argv:   # comment-free, de-identified copies for the public repository
        (V3 / "ratings_public").mkdir(exist_ok=True)
        for s, pub in PUBLIC.items():
            r = pd.read_csv(V3 / "returned" / f"{s}.csv", dtype=str).fillna("").drop(columns="comments")
            r.to_csv(V3 / "ratings_public" / f"{pub}.csv", index=False)
        print(f"[wrote] v3/ratings_public/{', '.join(f'{p}.csv' for p in PUBLIC.values())} (no comments)")
        return 0
    raters = load_raters()
    judges = {"Sonnet 4.5": pd.read_csv(V3 / "judges" / "sonnet.csv", dtype=str).fillna(""),
              "GPT-4o": pd.read_csv(V3 / "judges" / "gpt4o.csv", dtype=str).fillna("")}
    ids = [set(r.blind_id) for r in raters.values()]
    assert all(i == ids[0] for i in ids), "raters scored different cases"
    (V3 / "expert_results.md").write_text(build(raters, judges, key))
    if any("comments" in r for r in raters.values()):
        (V3 / "expert_comments.md").write_text(comments(raters, key))
    (V3 / "expert_tables.tex").write_text(latex_table(raters, judges, key))
    (V3 / "expert_case_table.tex").write_text(case_table(raters, judges, key))
    (V3 / "expert_agreement_table.tex").write_text(agreement_table(raters, judges))
    print(f"[wrote] v3/expert_results.md, expert_tables.tex, expert_case_table.tex, expert_agreement_table.tex "
          f"({', '.join(f'{n}: {len(r)}' for n, r in raters.items())} cases)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
