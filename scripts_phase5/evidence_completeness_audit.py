#!/usr/bin/env python3
"""
Evidence-completeness audit (2026-10-06; prompted by a clinician reviewer's card whose trial text had no criteria).

Writes outputs/phase5/evidence_completeness/:
  section_drop.csv   passage file vs registry: trials whose section text exists but has no passage
  coverage.csv       per system: share of answers whose evidence contains the reference trial's title / eligibility
  elig_split.csv     semantic consensus leak rate per baseline, split by "reference eligibility in evidence"
  rule_d.csv         labeled ablation: answers that would change if "no eligibility in evidence -> cannot_determine"

Run:  python scripts_phase5/evidence_completeness_audit.py
"""
from __future__ import annotations

import glob
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "phase5" / "evidence_completeness"
SECTIONS = ["title", "summary", "detailed_description", "eligibility"]
VFINAL = ["outputs/backbone_gens/*/*.json", "outputs/phase4/n100_expansion/gens/*/*.json",
          "outputs/phase4/zeroshot_baseline/gens/*/*.json"]


def section_drop() -> pd.DataFrame:
    reg = pd.read_parquet(ROOT / "data/processed/trec_ct_docs.parquet", columns=["doc_id", *SECTIONS])
    ps = pd.read_parquet(ROOT / "data/processed/trial_evidence_passages.parquet", columns=["doc_id", "section"])
    rows = []
    for s in SECTIONS:
        has = reg[s].fillna("").str.strip().str.len() > 0
        miss = reg[has & ~reg["doc_id"].isin(set(ps.loc[ps.section == s, "doc_id"]))]
        rows.append({"section": s, "trials_with_text": int(has.sum()), "no_passage": len(miss),
                     "max_chars_dropped": int(miss[s].str.len().max()) if len(miss) else 0})
    return pd.DataFrame(rows)


def records() -> pd.DataFrame:
    rows = []
    sources = [("V-final", f) for pat in VFINAL for f in glob.glob(str(ROOT / pat))]
    sources += [(Path(f).parts[-3], f) for f in glob.glob(str(ROOT / "outputs/phase5/baseline_gens/*/*/*.json"))]
    for system, f in sources:
        if f.endswith(".nli_redacted.json"):   # redacted copies written next to the answers by nli_redact.py
            continue
        g = json.loads(Path(f).read_text())
        ref = str(g.get("reference_trial") or g.get("selected_doc") or "")
        mine = [p for p in (g.get("passages") or []) if str(p.get("doc_id", ref)) == ref]
        rows.append({"system": system, "case_id": g.get("case_id"), "backbone": str(g.get("backbone")),
                     "decision": g.get("decision"),
                     "title_in": any(p.get("section") == "title" for p in mine),
                     "elig_in": any(p.get("section") == "eligibility" for p in mine)})
    return pd.DataFrame(rows)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    section_drop().to_csv(OUT / "section_drop.csv", index=False)
    r = records()
    r.groupby("system").agg(n=("case_id", "size"), title_in=("title_in", "mean"), elig_in=("elig_in", "mean")
                            ).round(3).to_csv(OUT / "coverage.csv")
    # rule (d), as a labeled ablation: as-run decisions are NOT changed
    no = ~r.elig_in
    r.assign(no_elig=no, would_change=no & ~r.decision.isin(["cannot_determine", "parse_fail"]),
             possible_without_criteria=no & (r.decision == "possible_match_insufficient_evidence")
             ).groupby("system")[["no_elig", "would_change", "possible_without_criteria"]].sum().to_csv(OUT / "rule_d.csv")
    dual = ROOT / "outputs/phase5/semantic_judge/dual_judge_baseline.csv"
    if dual.exists():
        d = pd.read_csv(dual)
        r["_key"] = r.system + "|" + r.backbone.str.replace("/", "__", n=1) + "|" + r.case_id.astype(str)
        m = d.merge(r[["_key", "elig_in"]], on="_key", how="left")
        m.groupby(["baseline_id", "elig_in"]).consensus.agg(["sum", "count", "mean"]).round(3).to_csv(OUT / "elig_split.csv")
    for f in sorted(OUT.glob("*.csv")):
        print(f"\n== {f.name}\n{pd.read_csv(f).to_string(index=False)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
