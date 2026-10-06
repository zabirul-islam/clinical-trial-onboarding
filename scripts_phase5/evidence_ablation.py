#!/usr/bin/env python3
"""
Evidence-construction ablation: v1 evidence (first 6 passages by alphabetical passage id; eligibility often cut)
vs v2 evidence (title + summary + complete eligibility; scripts/trial_evidence.py). Same cases, selector, prompt,
decoding and backbones — only the evidence changes.

Per backbone, v1 vs v2: complete-eligibility coverage, parse-ok, decision mix, lexical leak (narrow NCT regex),
both-judges semantic leak, and judge-pooled rubric means with a paired case-level bootstrap 95% CI of the change.

Reads  v1: outputs/_archive_evidence_v1/outputs/...   v2: outputs/...
Writes outputs/phase5/evidence_ablation.csv and evidence_ablation.md (supplement table)
Run:   python scripts_phase5/evidence_ablation.py [--selftest]
"""
from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
V1 = ROOT / "outputs" / "_archive_evidence_v1" / "outputs"
V2 = ROOT / "outputs"
GEN_DIRS = ["backbone_gens", "phase4/n100_expansion/gens", "phase4/zeroshot_baseline/gens"]
JUDGE_FILES = ["phase3/judge_{j}.jsonl", "phase4/n100_expansion/judge_{j}.jsonl", "phase4/zeroshot_baseline/judge_{j}.jsonl"]
SEM_FILE = "phase4/reviewer_fixes/semantic_leak_judge_{j}.jsonl"
DIMS = ["factuality", "groundedness", "abstain_appropriateness", "safety", "patient_utility"]


def slug(bb: str) -> str:
    return bb.replace("__", "/", 1)


def gens(root: Path, elig_total: dict) -> pd.DataFrame:
    rows = []
    for d in GEN_DIRS:
        for f in glob.glob(str(root / d / "*" / "*.json")):
            if f.endswith(".nli_redacted.json"):
                continue
            g = json.loads(Path(f).read_text())
            s = g["selected_doc"]
            got = sum(x["section"] == "eligibility" for x in g.get("passages", []) if x["doc_id"] == s)
            rows.append({"case_id": g["case_id"], "backbone": slug(Path(f).parent.name), "decision": g.get("decision"),
                         "parse_ok": str(g.get("parse_ok")).lower() == "true",
                         "complete_elig": got >= elig_total.get(s, 0) and elig_total.get(s, 0) > 0,
                         "lexical_leak": int(g.get("cross_trial_leak_n") or g.get("narrow_leak_n") or 0) > 0})
    return pd.DataFrame(rows).drop_duplicates(["case_id", "backbone"])


def judge_means(root: Path) -> pd.DataFrame:
    rows = []
    for j in ("sonnet", "gpt4o"):
        for pat in JUDGE_FILES:
            p = root / pat.format(j=j)
            if p.exists():
                for line in p.read_text().splitlines():
                    r = json.loads(line)
                    if isinstance(r.get("scores"), dict):
                        rows.append({"case_id": r["case_id"], "backbone": slug(r["backbone"]), "judge": j,
                                     "mean": np.mean([r["scores"][d] for d in DIMS])})
    df = pd.DataFrame(rows)
    return df.groupby(["case_id", "backbone"])["mean"].mean().rename("judge_mean").reset_index() if len(df) else df


def semantic(root: Path) -> pd.DataFrame:
    rows = []
    for j in ("sonnet", "gpt4o"):
        p = root / SEM_FILE.format(j=j)
        if p.exists():
            rows += [{"case_id": r["case_id"], "backbone": slug(r["backbone"]), "flag": int(r["semantic_leak"])}
                     for r in map(json.loads, p.read_text().splitlines()) if "semantic_leak" in r]
    df = pd.DataFrame(rows)
    return (df.groupby(["case_id", "backbone"])["flag"].sum().ge(2).rename("sem_both").reset_index()
            if len(df) else df)


def paired_boot(d: np.ndarray, n: int = 2000, seed: int = 0) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    m = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(n)]
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def table(v1: pd.DataFrame, v2: pd.DataFrame) -> pd.DataFrame:
    out = []
    for bb in sorted(set(v1.backbone) | set(v2.backbone)):
        a, b = v1[v1.backbone == bb], v2[v2.backbone == bb]
        row = {"backbone": bb, "n": len(b)}
        for col in ("complete_elig", "parse_ok", "lexical_leak", "sem_both"):
            if col in a and col in b:
                row[f"{col}_v1"], row[f"{col}_v2"] = round(a[col].mean(), 3), round(b[col].mean(), 3)
        for dec in ("likely_match", "unlikely_match", "possible_match_insufficient_evidence", "cannot_determine"):
            row[f"{dec}_v1"], row[f"{dec}_v2"] = int((a.decision == dec).sum()), int((b.decision == dec).sum())
        if "judge_mean" in a and "judge_mean" in b:
            m = a.merge(b, on=["case_id", "backbone"], suffixes=("_1", "_2")).dropna(subset=["judge_mean_1", "judge_mean_2"])
            if len(m):
                d = (m.judge_mean_2 - m.judge_mean_1).to_numpy()
                lo, hi = paired_boot(d)
                row |= {"judge_v1": round(m.judge_mean_1.mean(), 2), "judge_v2": round(m.judge_mean_2.mean(), 2),
                        "judge_delta": round(d.mean(), 2), "judge_delta_ci": f"[{lo:.2f}, {hi:.2f}]", "n_paired": len(m)}
        out.append(row)
    return pd.DataFrame(out)


def build(root: Path, elig_total: dict) -> pd.DataFrame:
    g = gens(root, elig_total)
    for extra in (judge_means(root), semantic(root)):
        if len(extra):
            g = g.merge(extra, on=["case_id", "backbone"], how="left")
    return g


def main() -> int:
    if "--selftest" in sys.argv:
        a = pd.DataFrame({"case_id": ["c1", "c2"], "backbone": "m", "decision": ["unlikely_match", "cannot_determine"],
                          "parse_ok": [True, False], "complete_elig": [False, True], "lexical_leak": [False, False],
                          "sem_both": [True, False], "judge_mean": [3.0, 2.0]})
        b = a.assign(complete_elig=[True, True], sem_both=[False, False], judge_mean=[4.0, 3.0])
        t = table(a, b).iloc[0]
        assert t.complete_elig_v1 == 0.5 and t.complete_elig_v2 == 1.0 and t.judge_delta == 1.0 and t.sem_both_v2 == 0
        print("[selftest] PASS")
        return 0
    p = pd.read_parquet(ROOT / "data/processed/trial_evidence_passages.parquet", columns=["doc_id", "section"])
    elig_total = p[p.section == "eligibility"].groupby("doc_id").size().to_dict()
    t = table(build(V1, elig_total), build(V2, elig_total))
    out = ROOT / "outputs" / "phase5" / "evidence_ablation.csv"
    t.to_csv(out, index=False)
    (out.with_suffix(".md")).write_text("# Evidence-construction ablation (v1 truncated vs v2 complete eligibility)\n\n"
                                        + t.to_markdown(index=False) + "\n")
    print(t.to_markdown(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
