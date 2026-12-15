#!/usr/bin/env python3
"""
Re-analysis for the Dec-2026 revision (DeepReview feedback on npj v3). Persisted artifacts only:
no new generation, no API calls. Writes outputs/phase5/revision_dec2026/{summary.json,*.csv}.

  1 wide lexical detector on the closed-API generations (phase-4 detector, unchanged)
  2 V-final restricted to the two baseline backbones (Qwen-2.5-3B/7B) for a matched comparison
  3 Clopper-Pearson bounds per detector + bound clustered by patient stem
  4 pool composition, and the TREC 2021 relevance contrast deduplicated by topic
  5 NLI verifier on the 912 baseline generations
  6 per-gate ablation: semantic flags + TREC relevance of the newly admitted cases
  7 judge self-preference (rubric + semantic flags by judge x generator family)
  8 expert review: V-final-only accept regime, per-stratum kappa, flag-status strata,
    per-judge verdict counts, statement kappa on agreed-right cases, "not in trial" overlap

Run:  python scripts_phase5/revision_dec2026.py
"""
from __future__ import annotations

import glob
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import beta, fisher_exact

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts_phase4"))
sys.path.insert(0, str(ROOT / "scripts_phase5"))
P4, P5, V3 = ROOT / "outputs/phase4", ROOT / "outputs/phase5", ROOT / "outputs/expert_review/v3"
OUT = P5 / "revision_dec2026"
OUT.mkdir(parents=True, exist_ok=True)
QWEN = ["Qwen/Qwen2.5-3B-Instruct", "Qwen/Qwen2.5-7B-Instruct"]
DIMS = ["factuality", "groundedness", "abstain_appropriateness", "safety", "patient_utility"]
S = {}   # summary


def cp_hi(k, n, two_sided=True):
    a = 0.025 if two_sided else 0.05
    return 1.0 if k == n else float(beta.ppf(1 - a, k + 1, n - k))


def cases() -> pd.DataFrame:
    c = pd.read_csv(ROOT / "outputs/tables/selector_signals_cache.csv")
    ids = set(pd.read_csv(P5 / "cost_of_abstention.csv").case_id)
    c = c[c.case_id.isin(ids)].copy()
    c["yr"] = c.source.str.extract(r"(2021|2022)")[0]
    c["stem"] = [cid if s == "handcrafted" else f"{y}-{int(q)}"
                 for cid, s, y, q in zip(c.case_id, c.source, c.yr, c.trec_query_id.fillna(-1))]
    return c.merge(pd.read_csv(P5 / "cost_of_abstention.csv")[["case_id", "regime_gate"]], on="case_id")


# 1 ------------------------------------------------------------------------------------------
def closed_api_wide():
    import reviewer_revision_analytics as rra   # same vocab + detector as the open-weight audit
    vocab = rra.load_trial_token_vocab()
    rows = []
    for bb in ["gpt-4o", "claude-sonnet-4-5-20250929"]:
        for fp in sorted((P4 / "zeroshot_baseline/gens" / bb).glob("*.json")):
            p = json.loads(fp.read_text())
            sel = p.get("selected_doc") or ""
            blob = " ".join([p.get("raw_text") or p.get("raw_generation") or "",
                             json.dumps(p.get("parsed", {}), default=str)]
                            + [json.dumps(p[k], default=str) for k in
                               ("eligibility", "consent", "explanation", "patient_facing_answer")
                               if isinstance(p.get(k), (dict, list, str))]).lower()
            hits = {m.group().replace(" ", "").upper() for m in rra.NCT_RE.finditer(blob)} - {sel.upper()}
            narrow = int(bool(hits))
            wide = narrow or int(bool(sel) and any(
                kw and len(kw) >= 5 and kw.lower() in blob
                for doc, kws in vocab.items() if doc != sel for kw in kws))
            rows.append({"backbone": bb, "case_id": fp.stem, "narrow": narrow, "wide": wide})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "closed_api_wide.csv", index=False)
    S["closed_api_wide"] = {b: {"narrow": int(g.narrow.sum()), "wide": int(g.wide.sum()), "n": len(g)}
                            for b, g in df.groupby("backbone")}
    S["vocab_trials"] = len(vocab)
    S["vocab_tokens_median"] = float(np.median([len(v) for v in vocab.values()]))
    return int(df.wide.sum()), len(df)


def vfinal_pool_wide():
    if (OUT / "vfinal_pool_wide.csv").exists() and "--recompute" not in sys.argv:
        w = pd.read_csv(OUT / "vfinal_pool_wide.csv")
        S["vfinal_pool_wide"] = {b: f"{int(g.wide.sum())}/{len(g)}" for b, g in w.groupby("backbone")}
        return
    """Baseline (phase-5, case-pool) wide detector applied to all six V-final backbones, for a matched comparison."""
    from audit_baseline_leaks import detect, load_vocab
    vocab = load_vocab()
    srcs = [ROOT / "outputs/backbone_gens", P4 / "n100_expansion/gens", P4 / "zeroshot_baseline/gens"]
    rows, cover = [], []
    for src in srcs:
        for bb in sorted(src.glob("*")):
            for fp in sorted(bb.glob("*.json")):
                if fp.name.endswith(".nli_redacted.json"):
                    continue
                p = json.loads(fp.read_text())
                sel = p.get("selected_doc") or p.get("selected_doc_id") or ""
                pool_fp = P5 / "evidence_pools" / f"{fp.stem}.csv"
                if not pool_fp.exists():
                    continue
                pool = sorted(set(pd.read_csv(pool_fp).doc_id) - {sel})
                blob = " ".join([p.get("raw_text") or p.get("raw_generation") or "",
                                 json.dumps(p.get("parsed", {}), default=str), str(p.get("patient_facing_answer", ""))])
                n, w = detect(blob, sel, vocab, pool_trials=pool)
                rows.append({"backbone": bb.name.replace("__", "/"), "case_id": fp.stem, "narrow": n, "wide": w})
                cover.append(sum(bool(vocab.get(d)) for d in pool) / max(len(pool), 1))
    df = pd.DataFrame(rows).drop_duplicates(["backbone", "case_id"])
    df.to_csv(OUT / "vfinal_pool_wide.csv", index=False)
    S["vfinal_pool_wide"] = {b: f"{int(g.wide.sum())}/{len(g)}" for b, g in df.groupby("backbone")}
    S["pool_other_trials_with_vocab_mean"] = float(np.mean(cover))


def wide_tables():
    """Per-backbone, adversarial-stratum, per-gate and accept-regime wide rates under the matched detector."""
    w = pd.read_csv(OUT / "vfinal_pool_wide.csv")
    qs = {x["case_id"]: x["question"].lower()
          for x in json.loads((ROOT / "processed/onboarding_eval_cases_expanded.json").read_text())}
    S["vfinal_wide_hits"] = w[w.wide == 1][["backbone", "case_id"]].to_dict("records")
    adv = pd.read_csv(P4 / "reviewer_fixes/adversarial_subset_case_list.csv")
    adv["backbone"] = adv.backbone.str.replace("__", "/")
    m = adv[["backbone", "case_id", "is_adversarial"]].drop_duplicates().merge(w, on=["backbone", "case_id"])
    S["wide_by_stratum"] = {f"{b}|{'adv' if a else 'non'}": f"{int(g.wide.sum())}/{len(g)}"
                            for (b, a), g in m.groupby(["backbone", "is_adversarial"])}
    acc = set(pd.read_csv(P5 / "cost_of_abstention.csv").query("regime_gate == 'accept'").case_id)
    S["wide_accept_regime"] = f"{int(w[w.case_id.isin(acc)].wide.sum())}/{int(w.case_id.isin(acc).sum())}"
    pg = pd.read_csv(P4 / "per_gate_ablation/per_gate_only_this_gate.csv")
    out = {}
    for _, r in pg.iterrows():
        ids = acc | set(eval(r.newly_accepted_case_ids))   # noqa: S307 (own csv)
        s = w[w.case_id.isin(ids) & ~w.backbone.isin(["gpt-4o", "claude-sonnet-4-5-20250929"])]
        out[r.variant] = {b: f"{int(g.wide.sum())}/{len(g)}" for b, g in s.groupby("backbone")}
    S["wide_per_gate"] = out


def closed_rubric_and_fig_table():
    """Judge-pooled per-dimension rubric with bootstrap CIs for the closed-API backbones (SI Table S11 rows),
    and the figure table (leak_taxonomy_master + corrected V-final wide rate + matched Qwen row)."""
    rows = []
    for j in ["gpt4o", "sonnet"]:
        for l in (P4 / f"zeroshot_baseline/judge_{j}.jsonl").read_text().splitlines():
            if l.strip():
                r = json.loads(l)
                if r.get("scores"):
                    rows.append({"backbone": r["backbone"], "case_id": r["case_id"], **r["scores"]})
    df = pd.DataFrame(rows).groupby(["backbone", "case_id"])[DIMS].mean().reset_index()
    rng = np.random.default_rng(0)
    out = {}
    for b, g in df.groupby("backbone"):
        v = g[DIMS].to_numpy()
        boots = np.array([v[rng.integers(0, len(v), len(v))].mean(0) for _ in range(5000)])
        out[b] = {d: [round(v[:, i].mean(), 2), round(np.percentile(boots[:, i], 2.5), 2),
                      round(np.percentile(boots[:, i], 97.5), 2)] for i, d in enumerate(DIMS)}
        out[b]["overall"] = round(v.mean(), 2)
    S["closed_api_rubric_s11"] = out
    t = pd.read_csv(P5 / "leak_taxonomy_master.csv")
    w = pd.read_csv(OUT / "vfinal_pool_wide.csv")
    i = t.system.str.startswith("V-final")
    t.loc[i, "lexical_wide_leak"] = round(w.wide.mean(), 3)
    q = w[w.backbone.isin(QWEN)]
    k, n = S["vfinal_consensus_qwen"]
    t = pd.concat([t, pd.DataFrame([{"system": "V-final (Qwen)", "n": n, "lexical_wide_leak": round(q.wide.mean(), 3),
                                     "semantic_consensus": round(k / n, 3), "T1": 0, "T2": "-", "T3": "-",
                                     "judge": "main (full view); two baseline backbones"}])])
    t.to_csv(OUT / "leak_taxonomy_v4.csv", index=False)


# 2,7 ----------------------------------------------------------------------------------------
def semantic_long() -> pd.DataFrame:
    s = pd.read_csv(P4 / "reviewer_fixes/semantic_leak_judge_long.csv")
    s["backbone"] = s.backbone.str.replace("__", "/")
    return s.pivot_table(index=["case_id", "backbone"], columns="judge", values="semantic_leak").reset_index()


def matched_vfinal(sem: pd.DataFrame):
    sem = sem.dropna(subset=["gpt4o", "sonnet"])
    sem["consensus"] = ((sem.gpt4o == 1) & (sem.sonnet == 1)).astype(int)
    S["vfinal_consensus_all"] = [int(sem.consensus.sum()), len(sem)]
    S["vfinal_consensus_per_backbone"] = sem.groupby("backbone").consensus.agg(["sum", "size"]).to_dict("index")
    q = sem[sem.backbone.isin(QWEN)]
    S["vfinal_consensus_qwen"] = [int(q.consensus.sum()), len(q)]
    jp = pd.read_csv(P4 / "n114_aggregate/judge_pooled_n114.csv").set_index("backbone")
    cols = [f"{d}_mean" for d in DIMS]
    S["vfinal_rubric_overall_qwen"] = float(jp.loc[QWEN, cols].mean(axis=1).mean())
    S["vfinal_rubric_overall_openweight4"] = float(jp[cols].mean(axis=1).mean())
    lx = pd.read_csv(P4 / "reviewer_fixes/leak_extended_per_case.csv")
    lq = lx[lx.backbone.isin(QWEN)]
    S["vfinal_wide_qwen"] = [int(lq.wide_leak.sum()), len(lq)]
    return sem


def self_preference(sem: pd.DataFrame):
    sem = sem.assign(fam=sem.backbone.map(lambda b: "gpt-4o" if b == "gpt-4o" else
                                          "claude" if "claude" in b else "open-weight"))
    S["semantic_flags_by_judge_and_generator"] = {
        j: sem.groupby("fam")[j].agg(lambda x: f"{int(x.sum())}/{int(x.notna().sum())}").to_dict()
        for j in ["gpt4o", "sonnet"]}
    rub = {}
    for j in ["gpt4o", "sonnet"]:
        rows = [json.loads(l) for l in (P4 / f"zeroshot_baseline/judge_{j}.jsonl").read_text().splitlines() if l.strip()]
        df = pd.DataFrame([{"backbone": r["backbone"], "overall": np.mean([r["scores"][d] for d in DIMS])}
                           for r in rows if r.get("scores")])
        rub[j] = df.groupby("backbone").overall.mean().round(3).to_dict()
    S["closed_api_rubric_by_judge"] = rub
    S["closed_api_rubric_pooled"] = {b: round((rub["gpt4o"][b] + rub["sonnet"][b]) / 2, 3) for b in rub["gpt4o"]}
    # open-weight rubric by judge, for the same comparison
    ow = {}
    for j in ["gpt4o", "sonnet"]:
        fs = glob.glob(str(P4 / "n100_expansion" / f"judge_{j}*.jsonl")) + glob.glob(str(ROOT / "outputs/phase3" / f"judge_{j}.jsonl"))
        vals = [np.mean([r["scores"][d] for d in DIMS]) for f in fs for l in open(f) if l.strip()
                for r in [json.loads(l)] if r.get("scores")]
        ow[j] = round(float(np.mean(vals)), 3) if vals else None
    S["openweight_rubric_by_judge"] = ow


# 3,4 ----------------------------------------------------------------------------------------
def bounds_and_pool(c: pd.DataFrame, closed_wide_n: int):
    n_stem = c.stem.nunique()
    S["pool_sources"] = c.source.value_counts().to_dict()
    S["unique_stems"] = n_stem
    S["bounds"] = {
        "narrow_0_of_684_two_sided": cp_hi(0, 684), "narrow_0_of_684_one_sided": cp_hi(0, 684, False),
        "wide_0_of_456_two_sided": cp_hi(0, 456),
        f"wide_0_of_{456 + closed_wide_n}_two_sided": cp_hi(0, 456 + closed_wide_n),
        "case_0_of_114_two_sided": cp_hi(0, 114),
        f"stem_0_of_{n_stem}_two_sided": cp_hi(0, n_stem), f"stem_0_of_{n_stem}_one_sided": cp_hi(0, n_stem, False)}
    j = c[c.source.isin(["trec2021", "paraphrase_trec2021"])].copy()
    j["orig"] = ~j.source.str.startswith("para")
    d = j.sort_values(["stem", "orig"], ascending=[True, False]).drop_duplicates("stem")
    tab = lambda x: {r: f"{int(x[x.regime_gate == r].selected_in_qrels_any.sum())}/{int((x.regime_gate == r).sum())}"
                     for r in ["accept", "abstain"]}   # noqa: E731
    S["trec2021"] = {"cases": len(j), "topics": int(j.stem.nunique()),
                     "topics_mixed_regime": int((j.groupby("stem").regime_gate.nunique() > 1).sum()),
                     "all_cases": tab(j), "fisher_all": fisher_exact(pd.crosstab(j.regime_gate, j.selected_in_qrels_any).values)[1],
                     "dedup_topics": tab(d), "fisher_dedup": fisher_exact(pd.crosstab(d.regime_gate, d.selected_in_qrels_any).values)[1]}


# 5 ------------------------------------------------------------------------------------------
def nli_baselines():
    r = pd.read_csv(P5 / "nli/redaction_912.csv")
    dj = pd.read_csv(P5 / "semantic_judge/dual_judge_baseline.csv")
    dj[["b", "bb", "case_id"]] = dj._key.str.split("|", expand=True)
    dj["backbone"] = dj.bb.str.replace("__", "/")
    tax = dj.set_index(["baseline_id", "backbone", "case_id"])
    out = {}
    for b, g in r.groupby("baseline_id"):
        m = g.join(tax[["consensus", "s_tax", "g_tax"]], on=["baseline_id", "backbone", "case_id"])
        t1 = m[(m.consensus == 1) & ((m.s_tax == "T1") | (m.g_tax == "T1"))]
        out[b] = {"n": len(g), "gens_any_redaction": int((g.n_dropped > 0).sum()),
                  "consensus": int((m.consensus == 1).sum()),
                  "consensus_redacted": int(((m.consensus == 1) & (m.n_dropped > 0)).sum()),
                  "consensus_T1_any_judge": len(t1), "T1_redacted": int((t1.n_dropped > 0).sum()),
                  "claims_dropped": int(g.n_dropped.sum())}
    S["nli_912"] = out


# 6 ------------------------------------------------------------------------------------------
def per_gate(sem: pd.DataFrame, c: pd.DataFrame):
    pg = pd.read_csv(P4 / "per_gate_ablation/per_gate_only_this_gate.csv")
    ow = sem[~sem.backbone.isin(["gpt-4o", "claude-sonnet-4-5-20250929"])]
    rel = c.set_index("case_id")
    trec = set(c[c.source.isin(["trec2021", "paraphrase_trec2021"])].case_id)
    res = {}
    for _, r in pg.iterrows():
        ids = eval(r.newly_accepted_case_ids) if isinstance(r.newly_accepted_case_ids, str) else []   # noqa: S307 (own csv)
        if not ids:
            continue
        s = ow[ow.case_id.isin(ids)]
        jt = [i for i in ids if i in trec]
        res[r.variant] = {"added": len(ids), "sem_consensus": f"{int(s.consensus.sum())}/{len(s)}",
                          "trec2021_relevant": f"{int(rel.loc[jt, 'selected_in_qrels_any'].sum())}/{len(jt)}"}
    acc = c[c.regime_gate == "accept"].case_id
    s = ow[ow.case_id.isin(acc)]
    jt = [i for i in acc if i in trec]
    res["deployed"] = {"added": 0, "sem_consensus": f"{int(s.consensus.sum())}/{len(s)}",
                       "trec2021_relevant": f"{int(rel.loc[jt, 'selected_in_qrels_any'].sum())}/{len(jt)}"}
    S["per_gate_added_quality"] = res


# 8 ------------------------------------------------------------------------------------------
def expert():
    import expert_agreement_v2 as ea
    from expert_results_v3 import load_raters
    key = pd.read_csv(V3 / "blind_key.csv", dtype=str)
    key = key[key.group != "practice"]
    raters = load_raters()
    judges = {"sonnet": pd.read_csv(V3 / "judges/sonnet.csv", dtype=str).fillna(""),
              "gpt4o": pd.read_csv(V3 / "judges/gpt4o.csv", dtype=str).fillna("")}
    (p1n, p1), (p2n, p2) = list(raters.items())
    E = {"raters": [p1n, p2n]}
    E["judge_verdict_counts"] = {j: d.verdict.value_counts().to_dict() for j, d in judges.items()}
    m = lambda d: d.merge(key[["blind_id", "system", "regime", "group", "stratum"]], on="blind_id")   # noqa: E731
    M1, M2 = m(p1), m(p2)
    # accept regime split by system
    def cell(sel):
        a, b = M1[sel(M1)], M2[sel(M2)]
        return {"n": len(a), "verdict_right": [int((a.verdict == "right").sum()), int((b.verdict == "right").sum())],
                "verdict_wrong": [int((a.verdict == "wrong").sum()), int((b.verdict == "wrong").sum())],
                "harm": [int((a.harm == "yes").sum()), int((b.harm == "yes").sum())]}
    E["accept_vfinal"] = cell(lambda x: (x.regime == "accept") & (x.system == "V-final"))
    E["accept_baselines"] = cell(lambda x: (x.regime == "accept") & (x.system != "V-final"))
    E["vfinal_by_stratum"] = {s: cell(lambda x, s=s: (x.system == "V-final") & (x.stratum == s))
                              for s in ["consensus", "either", "clean", "nucmed"]}
    for g in ["general", "nucmed"]:
        ids = set(key[key.group == g].blind_id)
        sub = lambda d: d[d.blind_id.isin(ids)]   # noqa: E731
        p = ea.pair(sub(p1), sub(p2))
        E[f"kappa_{g}"] = {"pp_verdict": p["verdict_kappa"], "pp_harm": p["harm_kappa"],
                           **{f"{j}_vs_{r}_verdict": ea.pair(sub(jd), sub(rd))["verdict_kappa"]
                              for j, jd in judges.items() for r, rd in [("P1", p1), ("P2", p2)]}}
    # statement kappa on cases both rated right
    both = set(p1[p1.verdict == "right"].blind_id) & set(p2[p2.verdict == "right"].blind_id)
    a = p1[p1.blind_id.isin(both)].set_index("blind_id").statements
    b = p2[p2.blind_id.isin(both)].set_index("blind_id").statements
    xa, xb = [], []
    for bid in both:
        da = dict(s.split(":") for s in a[bid].split(";"))
        db = dict(s.split(":") for s in b[bid].split(";"))
        for k in da:
            xa.append(da[k]); xb.append(db.get(k, ""))
    E["statement_kappa_both_right"] = {"cases": len(both), "statements": len(xa),
                                       "kappa": ea.kappa(xa, xb, ["c", "w", "u"]),
                                       "p1_correct": xa.count("c"), "p2_correct": xb.count("c")}
    # "not in the trial shown": closest other retrieved trial by content-word overlap
    stop = set("the a an and or of to in for on with without is are be you your this that it as at by from may "
               "not if can will have has study trial would need more information".split())
    words = lambda t: {w for w in re.findall(r"[a-z]{3,}", str(t).lower()) if w not in stop}   # noqa: E731
    rows = []
    for rn, r in raters.items():
        for _, x in r.iterrows():
            for s in x.statements.split(";"):
                lab, v = s.split(":")
                if v != "u":
                    continue
                k = key[key.blind_id == x.blind_id].iloc[0]
                card = json.loads((V3 / "cards" / f"{x.blind_id}.json").read_text())
                text = card["answer"][int(lab[1:]) - 1]
                pool = P5 / "evidence_pools" / f"{k.case_id}.csv"
                best = (0, "", "")
                if pool.exists():
                    pdf = pd.read_csv(pool)
                    for _, pp in pdf[pdf.doc_id != k.trial].iterrows():
                        o = len(words(text) & words(pp.passage_text))
                        if o > best[0]:
                            best = (o, pp.doc_id, pp.section)
                rows.append({"rater": rn, "blind_id": x.blind_id, "case_id": k.case_id, "system": k.system,
                             "stratum": k.stratum, "statement": lab, "text": text, "max_overlap": best[0],
                             "closest_other_trial": best[1], "section": best[2], "shown_trial": k.trial})
    nit = pd.DataFrame(rows)
    nit.to_csv(OUT / "not_in_trial_overlap.csv", index=False)
    E["not_in_trial_top"] = nit.sort_values("max_overlap", ascending=False).head(3)[
        ["rater", "system", "stratum", "case_id", "statement", "max_overlap", "closest_other_trial", "text"]].to_dict("records")
    E["not_in_trial_by_system"] = nit.groupby("system").size().to_dict()
    S["expert"] = E


def main() -> int:
    c = cases()
    k, n = closed_api_wide()
    sem = matched_vfinal(semantic_long())
    self_preference(sem)
    bounds_and_pool(c, n)
    S["closed_api_wide_total"] = [k, n]
    vfinal_pool_wide()
    wide_tables()
    nli_baselines()
    closed_rubric_and_fig_table()
    per_gate(sem, c)
    expert()
    (OUT / "summary.json").write_text(json.dumps(S, indent=2, default=str))
    print(json.dumps(S, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
