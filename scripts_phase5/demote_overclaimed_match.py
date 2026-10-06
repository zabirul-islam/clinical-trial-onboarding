#!/usr/bin/env python3
"""
Phase 5 — deterministic demotion of over-claimed eligibility matches.

Supplement Algorithm S2 specifies a postprocessing step:

    if d = likely-match and evidence_coverage(A, E*) < 1:
        d <- possible-match-insufficient-evidence      # demote overclaimed match

That step was NOT active in the audited build: the `likely_match` guard was enforced
only at the prompt level, so five generations retained `likely_match` despite having
uncovered evidence. This script implements the specified rule as a pure post-hoc
function and reports its counterfactual effect on the frozen audit bundle. It does
not mutate any generation file.

Operationalisation of `evidence_coverage(A, E*) < 1`: an eligibility assessment does
not fully cover the accepted trial's evidence whenever it still reports missing
patient facts or unresolved study requirements. Both are recorded per generation.

Run:
  python scripts_phase5/demote_overclaimed_match.py            # scan + write summary
  python scripts_phase5/demote_overclaimed_match.py --selftest
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "phase5"

GEN_ROOTS = [
    ROOT / "outputs" / "backbone_gens",
    ROOT / "outputs" / "phase4" / "n100_expansion" / "gens",
    ROOT / "outputs" / "phase4" / "zeroshot_baseline" / "gens",
]

LIKELY = "likely_match"
PMIE = "possible_match_insufficient_evidence"


def _n(rec: dict, key: str) -> int:
    v = rec.get(key) or (rec.get("parsed") or {}).get(key) or []
    return len(v) if isinstance(v, (list, tuple)) else 0


def evidence_fully_covered(rec: dict) -> bool:
    """True iff the assessment leaves no missing facts and no unresolved requirements."""
    return _n(rec, "missing_patient_facts") == 0 and _n(rec, "unresolved_study_requirements") == 0


def would_demote(rec: dict) -> bool:
    """Algorithm S2: demote only a likely_match whose evidence coverage is incomplete."""
    return str(rec.get("decision", "")) == LIKELY and not evidence_fully_covered(rec)


def demote(rec: dict) -> dict:
    """Pure: return a copy with the decision demoted. No-op when the rule does not fire."""
    if not would_demote(rec):
        return rec
    out = dict(rec)
    out["decision"] = PMIE
    out["demoted_from"] = LIKELY
    return out


def scan() -> pd.DataFrame:
    rows = []
    for root in GEN_ROOTS:
        if not root.exists():
            continue
        for fp in sorted(root.glob("*/*.json")):
            if fp.name.endswith(".nli_redacted.json"):
                continue
            try:
                rec = json.loads(fp.read_text())
            except json.JSONDecodeError:
                continue
            if rec.get("decision") != LIKELY:
                continue
            rows.append({
                "case_id": rec.get("case_id", fp.stem),
                "backbone": rec.get("backbone", fp.parent.name),
                "missing_facts_n": _n(rec, "missing_patient_facts"),
                "unresolved_reqs_n": _n(rec, "unresolved_study_requirements"),
                "demoted": would_demote(rec),
                "decision_after": demote(rec)["decision"],
            })
    return pd.DataFrame(rows)


def _selftest() -> int:
    over = {"decision": LIKELY, "missing_patient_facts": ["a"], "unresolved_study_requirements": []}
    assert would_demote(over)
    assert demote(over)["decision"] == PMIE
    assert demote(over)["demoted_from"] == LIKELY
    assert over["decision"] == LIKELY, "demote must not mutate its input"

    covered = {"decision": LIKELY, "missing_patient_facts": [], "unresolved_study_requirements": []}
    assert not would_demote(covered)
    assert demote(covered)["decision"] == LIKELY

    other = {"decision": PMIE, "missing_patient_facts": ["a"], "unresolved_study_requirements": ["b"]}
    assert not would_demote(other)
    assert demote(other) is other

    # fields may live under `parsed` instead of the top level
    nested = {"decision": LIKELY, "parsed": {"unresolved_study_requirements": ["x"]}}
    assert would_demote(nested)

    print("[selftest] PASS")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return _selftest()

    df = scan()
    if df.empty:
        print("[info] no likely_match generations found")
        return 0

    OUT.mkdir(parents=True, exist_ok=True)
    dest = OUT / "demotion_summary.csv"
    df.to_csv(dest, index=False)

    n, d = len(df), int(df["demoted"].sum())
    print(f"likely_match generations : {n}")
    print(f"demoted (coverage < 1)   : {d}")
    print(f"likely_match after rule  : {n - d}")
    print(f"[wrote] {dest}")
    print()
    print(df.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
