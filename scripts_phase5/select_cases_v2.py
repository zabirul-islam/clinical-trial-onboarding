#!/usr/bin/env python3
"""
Expert review v2 — case selection with one patient and one trial per case.

The v1 packet repeated patients (the same case under two models; paraphrase cases that reuse a TREC story;
nuclear-medicine vignettes asked four ways). v2 enforces, and asserts:
  * one generation per patient story, and no story in both the practice and scored sets; a candidate whose
    patient text is >= 60% similar to an already chosen patient counts as the same patient (catches paraphrases);
  * the selected trial (the one the patient is told about) is unique across the scored set;
  * only parseable outputs with a real patient story (>= 3 situation sentences);
  * no case whose shown trial text has no eligibility criteria (MAX_NO_ELIG = 0; a rater cannot judge a
    verdict without criteria — clinician feedback 2026-10-06).
Strata are kept from v1 (consensus / either-judge semantic flag, clean, B1/B4 baselines; accept-weighted),
drawn deterministically with SEED. Duplicates that the rules drop are listed in the report, never lost.

Story key: TREC (collection, topic) for TREC and paraphrase cases; otherwise the first two situation sentences.

Outputs (outputs/expert_review/v2/):
  blind_key.csv          blind_id -> case, backbone, system, stratum   [GITIGNORED]
  cards/<blind_id>.json  patient / trial / answer card, no model name
  scoring_sheet.csv      empty sheet in presentation order
  selection_report.md    counts, constraint checks, dropped duplicates

Run:
  python scripts_phase5/select_cases_v2.py
"""
from __future__ import annotations

import difflib
import hashlib
import json
import random
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_expert_packet import BASELINE_ROOT, GEN_ROOTS, OPEN_BACKBONES  # noqa: E402
from review_cards import build_card  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "expert_review" / "v2"
SEED = 20261005
N_GENERAL, N_EITHER, N_BASE = 30, 6, {"B1_multi_rag": 4, "B4_top1": 4}
MAX_NO_ELIG = 0
N_NM = 10
DECISIONS = ["likely_match", "unlikely_match", "cannot_determine", "possible_match_insufficient_evidence"]
CASE_FILES = ["onboarding_eval_cases_n100.json", "onboarding_eval_cases_expanded.json",
              "onboarding_eval_cases.json", "onboarding_eval_cases_nucmed_practice.json",
              "onboarding_eval_cases_nucmed_v2.json"]
# practice: one per NM practice vignette (eligibility, explanation, eligibility) + general picks below
# one practice case per NM practice patient: the first of its two questions whose output passes the format check
PRACTICE_NM = [("case_nmpractice_01", "case_nmpractice_02"), ("case_nmpractice_04", "case_nmpractice_03"),
               ("case_nmpractice_05", "case_nmpractice_06")]
PRACTICE_BB = "Qwen/Qwen2.5-7B-Instruct"
N_PRACTICE_GENERAL = 2
NM_V2_ROOT = ROOT / "outputs" / "nucmed_v2_oracle" / "gens"   # retrieval bypassed (PREREG addendum)


SIMILAR = 0.6   # patient texts this similar count as the same patient (catches paraphrases whatever their labels)


def patient_text(c: dict) -> str:
    return re.sub(r"\s+", " ", " ".join(c["card"]["patient"]["facts"])).lower()


def similar(a: str, b: str) -> bool:
    return difflib.SequenceMatcher(None, a, b).quick_ratio() >= SIMILAR and \
        difflib.SequenceMatcher(None, a, b).ratio() >= SIMILAR


def blind_id(case_id: str, backbone: str, system: str) -> str:
    return hashlib.sha1(f"expert-v2:{system}:{case_id}:{backbone}".encode()).hexdigest()[:10]


def load_meta() -> dict:
    meta = {}
    for f in CASE_FILES:
        fp = ROOT / "data" / "processed" / f
        if fp.exists():
            for c in json.loads(fp.read_text()):
                meta.setdefault(c["case_id"], c)
    return meta


def story_key(cid: str, meta: dict, card: dict) -> str:
    m = meta.get(cid, {})
    src, q = str(m.get("source", "")), m.get("trec_query_id")
    for coll in ("trec2021", "trec2022"):
        if coll in src and q is not None and str(q) != "nan":
            return f"{coll}:{int(q)}"
    return "story:" + " ".join(card["patient"]["facts"][:2]).lower()[:120]


def candidates() -> list[dict]:
    """Every (case, backbone, system) generation with a usable card."""
    out = []
    roots = [("V-final", r) for k, r in GEN_ROOTS.items() if k not in ("nucmed", "nucmed_practice")]
    roots += [(b, BASELINE_ROOT / b) for b in N_BASE] + [("V-final", NM_V2_ROOT)]
    for system, root in roots:
        for fp in sorted(root.glob("*/*.json")) if root.exists() else []:
            if fp.name.endswith(".nli_redacted.json"):     # redacted copies written by nli_redact.py
                continue
            rec = json.loads(fp.read_text())
            try:
                card = build_card(rec)
            except ValueError:
                continue                                   # parse failures never reach a patient
            facts = " ".join(card["patient"]["facts"])
            if not re.search(r"\d", facts) or str(rec.get("parse_ok")).lower() == "false":
                continue                                   # no patient story (no age / numbers at all)
            out.append({"case_id": rec["case_id"], "backbone": fp.parent.name.replace("__", "/", 1),
                        "system": system, "trial": card["trial"]["doc"],
                        "no_elig": card["trial"]["no_eligibility"], "decision": rec["decision"],
                        "nm_v2": root == NM_V2_ROOT, "card": card})
    return out


def main() -> int:
    rng = random.Random(SEED)
    meta = load_meta()
    pool = candidates()
    for c in pool:
        c["story"] = story_key(c["case_id"], meta, c["card"])
    raw = pd.read_csv(ROOT / "outputs/phase4/n114_aggregate/raw_n114.csv")
    regime = raw.drop_duplicates("case_id").set_index("case_id")["regime_gate"].to_dict()
    sem = pd.read_csv(ROOT / "outputs/phase4/reviewer_fixes/semantic_leak_judge_long.csv")
    sem["backbone"] = sem["backbone"].str.replace("__", "/", n=1)
    votes = sem.groupby(["case_id", "backbone"])["semantic_leak"].sum().to_dict()
    for c in pool:
        c["regime"] = regime.get(c["case_id"], "retrieval_bypassed" if c["nm_v2"] else "unknown")
        v = votes.get((c["case_id"], c["backbone"]), 0) if c["system"] == "V-final" else 0
        c["flag"] = "consensus" if v >= 2 else "either" if v == 1 else "clean"
    titles = (pd.read_parquet(ROOT / "data/processed/trec_ct_docs.parquet", columns=["doc_id", "title"])
              .set_index("doc_id")["title"].to_dict())

    used_story, used_trial, picked, dropped = set(), set(), [], []
    n_no_elig = 0

    used_text: list[str] = []

    def take(c, stratum, group):
        nonlocal n_no_elig
        used_story.add(c["story"]); used_trial.add(c["trial"]); n_no_elig += c["no_elig"]
        used_text.append(patient_text(c))
        picked.append({**c, "stratum": stratum, "group": group})

    def ok(c):
        return (c["story"] not in used_story and c["trial"] not in used_trial
                and (not c["no_elig"] or n_no_elig < MAX_NO_ELIG)
                and not any(similar(patient_text(c), u) for u in used_text))

    def draw(cands, n, stratum, group, prefer_accept=True):
        cands = [c for c in cands]
        rng.shuffle(cands)
        if prefer_accept:
            cands.sort(key=lambda c: c["regime"] != "accept")   # stable: shuffled within regime
        got = 0
        for c in cands:
            if got >= n:
                break
            if ok(c):
                take(c, stratum, group); got += 1
        return got

    # practice first, so the scored set can never reuse a practice patient or trial
    for alternatives in PRACTICE_NM:
        for cid in alternatives:
            rec = json.loads((GEN_ROOTS["nucmed_practice"] / PRACTICE_BB.replace("/", "__") / f"{cid}.json").read_text())
            try:
                card = build_card(rec)
            except ValueError:
                continue
            take({"case_id": cid, "backbone": PRACTICE_BB, "system": "V-final", "trial": card["trial"]["doc"],
                  "no_elig": card["trial"]["no_eligibility"], "decision": rec["decision"], "nm_v2": False,
                  "card": card, "story": story_key(cid, meta, card), "regime": "abstain", "flag": "practice"},
                 "practice", "practice")
            break
        else:
            raise SystemExit(f"no parseable output for practice patient {alternatives}")

    # scored, general: consensus (one per story) first, so practice cannot take a flagged patient
    v = [c for c in pool if c["system"] == "V-final" and not c["nm_v2"]]
    cons = [c for c in v if c["flag"] == "consensus"]
    draw(cons, len(cons), "consensus", "general", prefer_accept=False)
    in_pool = {(c["case_id"], c["backbone"]) for c in cons}
    for (cid, bb), n in votes.items():
        if n >= 2 and (cid, bb) not in in_pool:
            dropped.append({"case_id": cid, "backbone": bb, "flag": "consensus",
                            "why": "output rejected by the format check (never shown to a patient) or no patient story"})
    for c in cons:
        if not any((p["case_id"], p["backbone"]) == (c["case_id"], c["backbone"]) for p in picked):
            why = "story already used" if c["story"] in used_story else "trial already used" \
                if c["trial"] in used_trial else "no-eligibility cap"
            dropped.append({"case_id": c["case_id"], "backbone": c["backbone"], "flag": "consensus", "why": why})

    vfinal_open = [c for c in v if c["backbone"] in OPEN_BACKBONES and c["flag"] == "clean" and not c["no_elig"]]
    for want in ("unlikely_match", "possible_match_insufficient_evidence"):
        draw([c for c in vfinal_open if c["decision"] == want], 1, "practice", "practice")
    practice = [p for p in picked if p["group"] == "practice"]
    assert len(practice) == len(PRACTICE_NM) + N_PRACTICE_GENERAL, len(practice)
    for want in DECISIONS:
        if not any(p["decision"] == want for p in picked if p["group"] == "general"):
            draw([c for c in v if c["decision"] == want and c["flag"] == "clean"
                  and c["backbone"] in OPEN_BACKBONES], 1, "clean", "general")
    draw([c for c in v if c["flag"] == "either" and c["backbone"] in OPEN_BACKBONES], N_EITHER, "either", "general")
    for b, n in N_BASE.items():
        draw([c for c in pool if c["system"] == b], n, "baseline", "general")
    n_left = N_GENERAL - sum(p["group"] == "general" for p in picked)
    draw([c for c in v if c["flag"] == "clean" and c["backbone"] in OPEN_BACKBONES], n_left, "clean", "general")

    # nuclear medicine v2 (pre-declared backbone per case: outputs/nucmed_v2/PREREG.md)
    # first N_NM cases in case-number order that pass the packet rules; reserves fill gaps; never switch backbone
    nm = [c for c in pool if c["nm_v2"]]
    if nm:
        prereg = json.loads((ROOT / "outputs" / "nucmed_v2" / "scored_backbones.json").read_text())
        for cid, bb in prereg.items():
            if sum(p["group"] == "nucmed" for p in picked) == N_NM:
                break
            c = next((x for x in nm if x["case_id"] == cid and x["backbone"] == bb), None)
            if c is not None and ok(c):
                take(c, "nucmed", "nucmed")
            else:
                dropped.append({"case_id": cid, "backbone": bb, "flag": "nucmed",
                                "why": "format check failed" if c is None else "patient or trial already used"})
    else:
        print("[warn] no outputs/nucmed_v2 generations yet; NM block left empty")

    # ---- checks ----
    scored = [p for p in picked if p["group"] != "practice"]
    stories = [p["story"] for p in picked]
    assert len(stories) == len(set(stories)), "a patient story repeats"
    texts = [patient_text(p) for p in picked]
    assert not any(similar(a, b) for i, a in enumerate(texts) for b in texts[i + 1:]), "two patients' texts are near-identical"
    assert len({p["trial"] for p in scored}) == len(scored), "a trial repeats in the scored set"
    assert sum(p["no_elig"] for p in scored) <= MAX_NO_ELIG
    assert sum(p["group"] == "general" for p in picked) == N_GENERAL, "general stratum short"

    # ---- write ----
    (OUT / "cards").mkdir(parents=True, exist_ok=True)
    gen = [p for p in scored if p["group"] == "general"]
    rng.shuffle(gen)
    order = gen + [p for p in scored if p["group"] == "nucmed"]
    rows = []
    for i, p in enumerate(practice + order):
        bid = blind_id(p["case_id"], p["backbone"], p["system"])
        p["card"]["trial"]["title"] = p["card"]["trial"]["title"] or titles.get(p["trial"], "")
        group = "practice" if p["group"] == "practice" else "nucmed" if p["group"] == "nucmed" else "general"
        (OUT / "cards" / f"{bid}.json").write_text(json.dumps({"blind_id": bid, "group": group, **p["card"]},
                                                              indent=1))
        rows.append({"blind_id": bid, "case_id": p["case_id"], "backbone": p["backbone"], "system": p["system"],
                     "stratum": p["stratum"], "regime": p["regime"], "decision": p["decision"],
                     "trial": p["trial"], "no_eligibility": p["no_elig"], "story": p["story"],
                     "group": group, "order": i - len(practice) + 1 if group != "practice" else 0})
    key = pd.DataFrame(rows)
    key.to_csv(OUT / "blind_key.csv", index=False)
    sheet = key[key["group"] != "practice"][["order", "blind_id"]]
    sheet.to_csv(OUT / "scoring_sheet.csv", index=False)
    s = key[key["group"] != "practice"]
    report = ["# Expert review v2 — selection report", "",
              f"Seed {SEED}. Practice {len(practice)} · scored {len(s)} (general {sum(s.group == 'general')}, "
              f"NM {sum(s.group == 'nucmed')}).", "",
              "Checks passed: unique patient story across practice + scored; unique trial in scored set; "
              f"no-eligibility cases {int(s.no_eligibility.sum())} <= {MAX_NO_ELIG}.", "",
              "## Scored strata", "", s.groupby(["group", "stratum", "system", "regime"]).size()
              .rename("n").reset_index().to_markdown(index=False), "",
              "## Decisions", "", s["decision"].value_counts().rename("n").to_frame().to_markdown(), "",
              "## Generations not in the packet (consensus flags are adjudicated separately)", "",
              pd.DataFrame(dropped).to_markdown(index=False) if dropped else "none", ""]
    (OUT / "selection_report.md").write_text("\n".join(report))
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
