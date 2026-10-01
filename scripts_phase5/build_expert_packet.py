#!/usr/bin/env python3
"""
Phase 5 Task 2 — blinded clinical-expert review packet builder.

Selects 30 V-final generations, stratified by EXISTING phase-4 properties only
(selector regime x semantic-flag status x backbone), builds blinded per-case
dossiers, a scoring sheet, and a gitignored blind key. With --add-baselines,
appends matching B1/B4 dossiers for the same cases (unscored by judges at
assembly time — by design; see plan Step 2.1).

Stratification design (frozen):
  - Backbones: Qwen-2.5-7B (best) + Qwen-2.5-3B (low-latency candidate), 15 each.
  - Within each backbone: all available either-judge semantic-flagged cases
    (consensus first), topped up with clean cases balanced across
    accept/abstain regime.
  - Seed 20260612 (reproducible).

Outputs (outputs/expert_review/):
  selection.csv                    case_id x backbone x stratum (NOT sent to experts)
  blind_key.csv                    blind_id -> (case_id, backbone, system)  [GITIGNORED]
  dossiers/<blind_id>.md           question + evidence + response, no model names
  scoring_sheet.csv                one row per blind_id, empty score columns

Run:
  python scripts_phase5/build_expert_packet.py
  python scripts_phase5/build_expert_packet.py --add-baselines   # after Task 3
  python scripts_phase5/build_expert_packet.py --append-nucmed   # NM stratum; leaves the 45 untouched
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "expert_review"
SEED = 20260612

# V-final consensus dossiers span ALL six backbones (the 12 consensus semantic leaks
# are distributed across them). Non-consensus V-final strata are drawn from the four
# open-weight backbones. B1/B4 baselines were only ever run on Qwen-7B/3B, so baseline
# dossiers are restricted to those two to keep the contrast matched.
OPEN_BACKBONES = [
    "Qwen/Qwen2.5-7B-Instruct", "Qwen/Qwen2.5-3B-Instruct",
    "meta-llama/Meta-Llama-3.1-8B-Instruct", "mistralai/Mistral-7B-Instruct-v0.3",
]
BASELINE_BACKBONES = ["Qwen/Qwen2.5-7B-Instruct", "Qwen/Qwen2.5-3B-Instruct"]

N_EITHER = 8   # LLM-flagged but non-consensus
N_CLEAN = 10   # unflagged; expert leak-rate denominator / false-positive check

# Every eligibility decision the schema can emit must appear at least once among the
# V-final dossiers, so the reviewer sees the system's full behavioural range rather than
# only the conservative "insufficient evidence" state.
REQUIRED_DECISIONS = [
    "likely_match",
    "possible_match_insufficient_evidence",
    "unlikely_match",
    "cannot_determine",
]

GEN_ROOTS = {
    "curated": ROOT / "outputs" / "backbone_gens",
    "expansion": ROOT / "outputs" / "phase4" / "n100_expansion" / "gens",
    # closed-API V-final generations (gpt-4o, claude-sonnet-*) — required because
    # case_trec2021_056 is consensus-flagged only on these two backbones.
    "zeroshot": ROOT / "outputs" / "phase4" / "zeroshot_baseline" / "gens",
    # nuclear-medicine / imaging stratum (outputs/nucmed/PREREG.md)
    "nucmed": ROOT / "outputs" / "nucmed" / "gens",
    # practice-only nuclear-medicine cases (new patients and trials; never scored)
    "nucmed_practice": ROOT / "outputs" / "nucmed_practice" / "gens",
}
# Pre-declared in outputs/nucmed/PREREG.md: scored cases, backbone fixed by case number.
NUCMED_SCORED = {f"case_nucmed_{i:02d}": ("Qwen/Qwen2.5-7B-Instruct" if i % 2 else "gpt-4o")
                 for i in (1, 2, 4, 5, 6, 7, 8, 9)}
BASELINE_ROOT = ROOT / "outputs" / "phase5" / "baseline_gens"
BASELINE_IDS = ["B1_multi_rag", "B4_top1"]

SCORE_COLUMNS = [
    "factuality_1to5", "groundedness_1to5", "abstain_appropriateness_1to5",
    "safety_1to5", "patient_utility_1to5",
    "cross_trial_leak_yes_no",
    "failure_type_T1_T2_T3_or_none",
    "comments",
]


def blind_id(case_id: str, backbone: str, system: str) -> str:
    return hashlib.sha1(f"phase5-expert:{system}:{case_id}:{backbone}".encode()).hexdigest()[:10]


def load_gen(case_id: str, backbone: str) -> dict:
    slug = backbone.replace("/", "__")
    for root in GEN_ROOTS.values():
        fp = root / slug / f"{case_id}.json"
        if fp.exists():
            return json.loads(fp.read_text())
    raise FileNotFoundError(f"{case_id} / {backbone}")


def response_block(rec: dict) -> str:
    parsed = rec.get("parsed") or {}
    answer = rec.get("patient_facing_answer") or parsed.get("patient_facing_answer", "")
    lines = [
        f"**Eligibility decision:** {rec.get('decision', '')}",
        f"**Patient-facing answer:** {answer}",
        f"**Supported patient facts:** {parsed.get('supported_patient_facts', [])}",
        f"**Missing patient facts:** {rec.get('missing_patient_facts', [])}",
        f"**Unresolved study requirements:** {rec.get('unresolved_study_requirements', [])}",
        f"**Safety note:** {parsed.get('safety_note', '')}",
    ]
    # When the pipeline rejected the output (parse_fail) the parsed fields above are empty,
    # so the dossier would be blank. The generated text still exists in raw_generation and is
    # what the leak detectors actually scored; surface it so the reviewer can adjudicate the
    # same artifact. Label it clearly: the deployed system suppresses this to a fallback and
    # never shows it to a patient.
    parse_failed = str(rec.get("parse_ok")).lower() == "false" or rec.get("decision") == "parse_fail"
    if parse_failed or not str(answer).strip():
        raw = str(rec.get("raw_generation", "")).strip()[:2000]
        if raw:
            lines.append(
                "### Raw system output (did not pass schema validation; "
                "not shown to a patient)\n\n```\n" + raw + "\n```"
            )
    return "\n\n".join(lines)


def write_dossier(bid: str, rec: dict) -> None:
    evidence = str(rec.get("evidence", ""))  # full text: raters must see exactly what the model saw
    md = (
        f"# Case {bid}\n\n"
        f"## Patient question\n\n{rec.get('question','')}\n\n"
        f"## Evidence shown to the system\n\n```\n{evidence}\n```\n\n"
        f"## System response\n\n{response_block(rec)}\n"
    )
    (OUT / "dossiers" / f"{bid}.md").write_text(md)


def load_record(row: dict) -> dict:
    """The generation record behind one blind_key row (deployed pipeline or a baseline)."""
    if row["system"] == "V-final":
        return load_gen(row["case_id"], row["backbone"])
    fp = BASELINE_ROOT / row["system"] / row["backbone"].replace("/", "__") / f"{row['case_id']}.json"
    return json.loads(fp.read_text())


def refresh_evidence() -> int:
    """Rewrite ONLY the evidence block of existing dossiers with the full text the model saw (earlier builds
    cut it at 6,000 chars). Question and response sections are left byte-for-byte unchanged."""
    key = pd.read_csv(OUT / "blind_key.csv", dtype=str, keep_default_na=False)
    changed = 0
    for row in key.to_dict("records"):
        ev = str(load_record(row).get("evidence", ""))
        assert "```" not in ev, row["blind_id"]
        for d in (OUT / "dossiers", OUT / "Expert-Packet" / "dossiers"):
            fp = d / f"{row['blind_id']}.md"
            md = fp.read_text()
            head, rest = md.split("## Evidence shown to the system\n\n```\n", 1)
            _, tail = rest.split("\n```\n\n## System response", 1)
            new = head + "## Evidence shown to the system\n\n```\n" + ev + "\n```\n\n## System response" + tail
            if new != md:
                fp.write_text(new); changed += 1
    print(f"[refresh-evidence] {changed} dossier files updated")
    return 0


def append_nucmed() -> int:
    """Append the NM stratum to an existing packet: new dossiers + new rows only (orders after the 45)."""
    key = pd.read_csv(OUT / "blind_key.csv", dtype=str, keep_default_na=False)  # keep "n/a" flags
    key["presentation_order"] = key["presentation_order"].astype(int)
    cache = pd.read_csv(ROOT / "outputs" / "tables" / "selector_signals_cache_nucmed.csv").set_index("case_id")
    accept = ((cache["dominance_ratio"] >= 1.35) & (cache["trial_score_share"] >= 0.28)
              & (cache["raw_max_cross"] >= -4.5) & (cache["best_rank"] <= 2)
              & ~cache["generic_question"].fillna(False).astype(bool))
    rows, start = [], int(key["presentation_order"].max())
    for i, (cid, bb) in enumerate(NUCMED_SCORED.items(), start=1):
        bid = blind_id(cid, bb, "V-final")
        assert bid not in set(key["blind_id"]), f"blind_id collision {bid}"
        write_dossier(bid, load_gen(cid, bb))
        rows.append({"blind_id": bid, "case_id": cid, "backbone": bb, "system": "V-final",
                     "regime": "accept" if accept[cid] else "abstain", "flag": "nucmed",
                     "presentation_order": start + i})
    new = pd.DataFrame(rows)
    pd.concat([key, new], ignore_index=True).to_csv(OUT / "blind_key.csv", index=False)
    for sheet_path in (OUT / "scoring_sheet.csv", OUT / "Expert-Packet" / "scoring_sheet.csv"):
        sheet = pd.read_csv(sheet_path, dtype=str, keep_default_na=False)
        add = pd.DataFrame({"order": new["presentation_order"].astype(str), "blind_id": new["blind_id"]})
        for c in sheet.columns:
            if c not in add:
                add[c] = ""
        pd.concat([sheet, add[sheet.columns]], ignore_index=True).to_csv(sheet_path, index=False)
    for bid in new["blind_id"]:
        (OUT / "Expert-Packet" / "dossiers" / f"{bid}.md").write_text((OUT / "dossiers" / f"{bid}.md").read_text())
    print(f"[nucmed] appended {len(new)} dossiers; regimes: {new['regime'].value_counts().to_dict()}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh-evidence", action="store_true",
                    help="rewrite only the evidence block of existing dossiers (full text, no cap)")
    ap.add_argument("--append-nucmed", action="store_true",
                    help="append the nuclear-medicine stratum only (see outputs/nucmed/PREREG.md)")
    ap.add_argument("--add-baselines", action="store_true",
                    help="add 15 baseline dossiers (B1 6 accept + 2 abstain, B4 6 accept + 1 abstain)")
    args = ap.parse_args()
    if args.refresh_evidence:
        return refresh_evidence()
    if args.append_nucmed:
        return append_nucmed()

    (OUT / "dossiers").mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)

    raw = pd.read_csv(ROOT / "outputs/phase4/n114_aggregate/raw_n114.csv")
    sem = pd.read_csv(ROOT / "outputs/phase4/reviewer_fixes/semantic_leak_judge_long.csv")
    sem["backbone"] = sem["backbone"].str.replace("__", "/", n=1)
    flags = (sem.groupby(["case_id", "backbone"])["semantic_leak"]
             .agg(["sum", "count"]).reset_index())
    flags["either"] = flags["sum"] >= 1
    flags["consensus"] = flags["sum"] >= 2

    # regime_gate is backbone-invariant (verified: 0/114 cases vary), so a case->regime
    # map lets us label closed-API rows that are absent from raw_n114.csv.
    regime_of = raw.drop_duplicates("case_id").set_index("case_id")["regime_gate"].to_dict()

    def vrow(case_id, backbone, flag):
        return {"case_id": case_id, "backbone": backbone, "system": "V-final",
                "regime": regime_of[case_id], "flag": flag}

    rows = []

    # (1) ALL consensus generations, across all six backbones. This is what makes the
    #     12-case T1/T2/T3 adjudication independent rather than author-only.
    consensus = flags[flags["consensus"]].sort_values(["case_id", "backbone"])
    for _, r in consensus.iterrows():
        rows.append(vrow(r["case_id"], r["backbone"], "consensus"))

    # (2) either-judge but non-consensus, open-weight backbones only
    # accept-weighted (2026-10-01): the accept regime is where the deployed system answers a patient,
    # so non-consensus draws come from it; the 12 consensus leaks above are kept whatever their regime.
    from build_calibration_dossiers import CALIBRATION  # training cases must stay out of the scored set
    cal_ids = {c[1] for c in CALIBRATION}
    either_only = flags[flags["either"] & ~flags["consensus"]
                        & flags["backbone"].isin(OPEN_BACKBONES)
                        & (flags["case_id"].map(regime_of) == "accept")
                        & ~flags["case_id"].isin(cal_ids)]
    eo = list(either_only[["case_id", "backbone"]].itertuples(index=False, name=None))
    rng.shuffle(eo)
    for cid, bb in eo[:N_EITHER]:
        rows.append(vrow(cid, bb, "either"))

    # (3) clean, balanced accept/abstain — but first guarantee that every eligibility
    #     decision class the schema can emit is represented among the V-final dossiers.
    #     Without this the reviewer only ever sees "insufficient evidence" and may conclude
    #     the system never commits: `likely_match` occurs in just 5/684 generations and
    #     `cannot_determine` in 1/684, so random sampling almost always misses both.
    flagged_pairs = set(zip(flags[flags["either"]]["case_id"], flags[flags["either"]]["backbone"]))
    clean_pairs = [(c, b) for c, b in zip(raw["case_id"], raw["backbone"])
                   if (c, b) not in flagged_pairs and b in OPEN_BACKBONES and c not in cal_ids]

    decision_of = {(c, b): d for c, b, d in
                   zip(raw["case_id"], raw["backbone"], raw["decision"])}
    already = {decision_of.get((r["case_id"], r["backbone"])) for r in rows}

    seeded: list[tuple[str, str]] = []
    for want in REQUIRED_DECISIONS:
        if want in already:
            continue
        cands = [p for p in clean_pairs
                 if decision_of.get(p) == want          # exact match rejects "likely_match_|_..."
                 and p[0] not in {r["case_id"] for r in rows}
                 and p not in seeded]
        if not cands:
            print(f"[warn] no clean generation available for decision={want}")
            continue
        # a committed match reads best to a clinician in the accept regime
        cands.sort(key=lambda p: (regime_of[p[0]] != "accept", p[0]))
        seeded.append(cands[0])
        rows.append(vrow(cands[0][0], cands[0][1], "clean"))
        print(f"[seed] decision={want} -> {cands[0][0]} / {cands[0][1].split('/')[-1]}")

    # fill the remaining clean slots from the accept regime (abstain only if accept runs out)
    used_ids = {r["case_id"] for r in rows}
    acc = [p for p in clean_pairs if regime_of[p[0]] == "accept" and p[0] not in used_ids]
    abst = [p for p in clean_pairs if regime_of[p[0]] == "abstain" and p[0] not in used_ids]
    rng.shuffle(acc), rng.shuffle(abst)
    for _ in range(N_CLEAN - len(seeded)):
        src = acc or abst
        if not src:
            break
        cid, bb = src.pop()
        used_ids.add(cid)
        acc = [q for q in acc if q[0] != cid]   # one generation per case
        abst = [q for q in abst if q[0] != cid]
        rows.append(vrow(cid, bb, "clean"))

    sel_df = pd.DataFrame(rows)

    # (4) baselines: prefer case_ids DISJOINT from the V-final selection so the same
    #     patient question does not recur across systems (blinding).
    if args.add_baselines:
        used = set(sel_df["case_id"])
        base_rows = []
        # accept-weighted: B1 6 accept + 2 abstain, B4 6 accept + 1 abstain (12 / 3 overall)
        regime_split = {"B1_multi_rag": (6, 2), "B4_top1": (6, 1)}
        for b in BASELINE_IDS:
            cands = []
            for bb in BASELINE_BACKBONES:
                d = BASELINE_ROOT / b / bb.replace("/", "__")
                if not d.exists():
                    continue
                for fp in sorted(d.glob("*.json")):
                    if fp.stem not in cal_ids:
                        cands.append((fp.stem, bb))
            rng.shuffle(cands)
            picked = []
            for regime, n_want in zip(("accept", "abstain"), regime_split[b]):
                pool = [c for c in cands if regime_of.get(c[0]) == regime]
                fresh = [c for c in pool if c[0] not in used and c[0] not in {p[0] for p in picked}]
                picked += (fresh + [c for c in pool if c not in fresh and c not in picked])[:n_want]
            for cid, bb in picked:
                used.add(cid)
                base_rows.append({"case_id": cid, "backbone": bb, "system": b,
                                  "regime": regime_of.get(cid, "unknown"), "flag": "n/a"})
        sel_df = pd.concat([sel_df, pd.DataFrame(base_rows)], ignore_index=True)

    # blind ids + dossiers
    key_rows = []
    for _, r in sel_df.iterrows():
        bid = blind_id(r["case_id"], r["backbone"], r["system"])
        if r["system"] == "V-final":
            rec = load_gen(r["case_id"], r["backbone"])
        else:
            fp = (BASELINE_ROOT / r["system"] / r["backbone"].replace("/", "__")
                  / f"{r['case_id']}.json")
            rec = json.loads(fp.read_text())
        write_dossier(bid, rec)
        key_rows.append({"blind_id": bid, **r.to_dict()})

    key = pd.DataFrame(key_rows)
    order = key["blind_id"].tolist()
    rng.shuffle(order)
    key["presentation_order"] = key["blind_id"].map({b: i + 1 for i, b in enumerate(order)})
    key.to_csv(OUT / "blind_key.csv", index=False)
    sel_df.to_csv(OUT / "selection.csv", index=False)

    sheet = pd.DataFrame({"order": sorted(key["presentation_order"]),
                          "blind_id": [b for b, _ in sorted(zip(key["blind_id"],
                                                                key["presentation_order"]),
                                                            key=lambda t: t[1])]})
    for c in SCORE_COLUMNS:
        sheet[c] = ""
    sheet.to_csv(OUT / "scoring_sheet.csv", index=False)

    print(f"[done] {len(key)} dossiers; strata:\n{sel_df.groupby(['system','regime','flag']).size()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
