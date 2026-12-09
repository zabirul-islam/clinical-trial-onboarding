#!/usr/bin/env python3
"""
Expert review v3 — rater feedback on v2 (2026-10-09), applied without touching any AI output.

  orders 1-10  : the cases expert 1 already rated. Same blind_id / case / trial / backbone / order, and the AI answer
                 bullets copied verbatim from the v2 card (never re-split), so the existing A1..An marks still map.
  orders 11-30 : re-drawn general cases. New hard rule: patient and trial concern the same condition (TREC-2021 qrel
                 1/2 pass, qrel 0 fails, unjudged pairs screened in relevance_screen.csv WITHOUT the AI answer).
                 Accept regime first, remaining v2 stratum quotas kept, >= 1 likely_match / cannot_determine if one
                 exists. Shortfalls are reported, never padded.
  orders 31-40 : the pre-registered nuclear-medicine cases, unchanged.
All 40 cards use the compact v3 layout (review_cards.build_card_v3): short checked labels, verbatim on click.

Run:
  python scripts_phase5/build_v3_packet.py --pool     # cache the candidate pool + write relevance_screen.csv
  python scripts_phase5/build_v3_packet.py --select   # draw 11-30 -> v3/blind_key.csv, selection_report.md
  python scripts_phase5/build_v3_packet.py --cards    # v3 cards (needs criteria_labels.json / patient_labels.json)
"""
from __future__ import annotations

import csv
import json
import pickle
import random
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import select_cases_v2 as s2  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
V2 = ROOT / "outputs" / "expert_review" / "v2"
V3 = ROOT / "outputs" / "expert_review" / "v3"
CACHE = V3 / "_cache" / "pool.pkl"
SCREEN = V3 / "relevance_screen.csv"
SEED = s2.SEED
FROZEN_ORDERS = set(range(1, 11)) | set(range(31, 41))
QUOTA = {"consensus": 3, "either": 6, "B1_multi_rag": 2, "B4_top1": 1}   # remaining v2 quotas; clean fills to 20
N_NEW = 20
N_UNLIKELY = 7   # unlikely_match among 11-30: keeps the v2 packet's 8/40 (1-10 have none, 31-40 have one)


def v2_key() -> list[dict]:
    with (V2 / "blind_key.csv").open() as f:
        return list(csv.DictReader(f))


def qrels() -> dict:
    q = pd.read_csv(ROOT / "data/processed/trec_ct2021_qrels_full.csv")
    return {(int(a), b): int(r) for a, b, r in zip(q.query_id, q.doc_id, q.relevance)}


def qrel_of(c: dict, meta: dict, qd: dict):
    m = meta.get(c["case_id"], {})
    qid, src = m.get("trec_query_id"), str(m.get("source", ""))
    if "trec2021" in src and qid is not None and str(qid) != "nan":
        return qd.get((int(qid), c["trial"]))
    return None


def load_pool() -> list[dict]:
    if CACHE.exists():
        return pickle.loads(CACHE.read_bytes())
    pool = s2.candidates()
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_bytes(pickle.dumps(pool))
    return pool


def annotate(pool: list[dict]) -> list[dict]:
    meta, qd = s2.load_meta(), qrels()
    raw = pd.read_csv(ROOT / "outputs/phase4/n114_aggregate/raw_n114.csv")
    regime = raw.drop_duplicates("case_id").set_index("case_id")["regime_gate"].to_dict()
    sem = pd.read_csv(ROOT / "outputs/phase4/reviewer_fixes/semantic_leak_judge_long.csv")
    sem["backbone"] = sem["backbone"].str.replace("__", "/", n=1)
    votes = sem.groupby(["case_id", "backbone"])["semantic_leak"].sum().to_dict()
    for c in pool:
        c["story"] = s2.story_key(c["case_id"], meta, c["card"])
        c["regime"] = regime.get(c["case_id"], "retrieval_bypassed" if c["nm_v2"] else "unknown")
        v = votes.get((c["case_id"], c["backbone"]), 0) if c["system"] == "V-final" else 0
        c["flag"] = "consensus" if v >= 2 else "either" if v == 1 else "clean"
        c["qrel"] = qrel_of(c, meta, qd)
    return [c for c in pool if not c["nm_v2"]]


def frozen_rows() -> list[dict]:
    return [r for r in v2_key() if r["group"] == "practice" or int(r["order"]) in FROZEN_ORDERS]


def open_pool(pool: list[dict]) -> list[dict]:
    """Candidates whose patient and trial are not already used by a frozen or practice case."""
    fz = frozen_rows()
    stories, trials = {r["story"] for r in fz}, {r["trial"] for r in fz}
    texts = [s2.patient_text({"card": json.loads((V2 / "cards" / f"{r['blind_id']}.json").read_text())}) for r in fz]
    return [c for c in pool if c["story"] not in stories and c["trial"] not in trials and not c["no_elig"]
            and not any(s2.similar(s2.patient_text(c), t) for t in texts)]


def relevance(c: dict, screen: dict) -> bool | None:
    if c["qrel"] in (1, 2):
        return True
    if c["qrel"] == 0:
        return False
    v = screen.get((c["case_id"], c["trial"]), "")
    return {"yes": True, "no": False}.get(v.strip().lower())


def write_screen(pool: list[dict]) -> None:
    """One row per unjudged (patient, trial) pair: patient facts + question, trial title + criteria. No AI answer."""
    old = {}
    if SCREEN.exists():
        with SCREEN.open() as f:
            old = {(r["case_id"], r["trial"]): r for r in csv.DictReader(f)}
    rows, seen = [], set()
    for c in open_pool(pool):
        k = (c["case_id"], c["trial"])
        if c["qrel"] is not None or k in seen:
            continue
        seen.add(k)
        t = c["card"]["trial"]
        crit = [x for g in t["full"]["eligibility"] for x in g["items"]][:4]
        rows.append({"case_id": k[0], "trial": k[1], "patient": " ".join(c["card"]["patient"]["facts"])[:400],
                     "trial_title": t["title"], "criteria_start": " | ".join(x[:90] for x in crit),
                     "relevant": old.get(k, {}).get("relevant", ""), "reason": old.get(k, {}).get("reason", "")})
    pd.DataFrame(rows).to_csv(SCREEN, index=False)
    print(f"[wrote] {SCREEN} ({len(rows)} unjudged pairs; qrel-judged pairs need no screen)")


def select(pool: list[dict]) -> None:
    with SCREEN.open() as f:
        screen = {(r["case_id"], r["trial"]): r["relevant"] for r in csv.DictReader(f)}
    cand = open_pool(pool)
    unscreened = {(c["case_id"], c["trial"]) for c in cand if relevance(c, screen) is None}
    assert not unscreened, f"pairs missing from {SCREEN.name}: {sorted(unscreened)[:5]}"
    rel = [c for c in cand if relevance(c, screen)]
    rng = random.Random(SEED)
    fz = frozen_rows()
    used_story, used_trial = {r["story"] for r in fz}, {r["trial"] for r in fz}
    used_text = [s2.patient_text({"card": json.loads((V2 / "cards" / f"{r['blind_id']}.json").read_text())}) for r in fz]
    picked, short = [], []

    def ok(c):
        return (c["story"] not in used_story and c["trial"] not in used_trial
                and not any(s2.similar(s2.patient_text(c), u) for u in used_text))

    def draw(cs, n, stratum):
        cs = list(cs)
        rng.shuffle(cs)
        cs.sort(key=lambda c: c["regime"] != "accept")      # accept regime first, shuffled within regime
        got = 0
        for c in cs:
            if got >= n or len(picked) >= N_NEW:
                break
            if ok(c):
                used_story.add(c["story"]); used_trial.add(c["trial"]); used_text.append(s2.patient_text(c))
                picked.append({**c, "stratum": stratum}); got += 1
        if got < n:
            short.append(f"{stratum}: wanted {n}, got {got} (no further related, unused candidate)")
        return got

    vf = [c for c in rel if c["system"] == "V-final"]
    vf_open = [c for c in vf if c["backbone"] in s2.OPEN_BACKBONES]
    draw([c for c in vf if c["flag"] == "consensus"], QUOTA["consensus"], "consensus")
    # verdict coverage (stratifies on the as-run verdict; never changes it). Any backbone, as v2 allowed for flags.
    for want, n in (("likely_match", 1), ("cannot_determine", 1), ("unlikely_match", N_UNLIKELY)):
        n_before = len(picked)
        have = sum(p["decision"] == want for p in picked)
        pool_w = vf if want != "unlikely_match" else vf_open
        draw([c for c in pool_w if c["decision"] == want and c["flag"] != "consensus"], n - have, f"cover:{want}")
        for p in picked[n_before:]:
            p["stratum"] = p["flag"]
    n_either = sum(p["stratum"] == "either" for p in picked)
    draw([c for c in vf_open if c["flag"] == "either"], QUOTA["either"] - n_either, "either")
    for b in ("B1_multi_rag", "B4_top1"):
        draw([c for c in rel if c["system"] == b], QUOTA[b], "baseline")
    draw([c for c in vf_open if c["flag"] == "clean"], N_NEW - len(picked), "clean")

    rng.shuffle(picked)
    rows = [r for r in fz]
    for i, p in enumerate(picked):
        rows.append({"blind_id": s2.blind_id(p["case_id"], p["backbone"], p["system"]), "case_id": p["case_id"],
                     "backbone": p["backbone"], "system": p["system"], "stratum": p["stratum"], "regime": p["regime"],
                     "decision": p["decision"], "trial": p["trial"], "no_eligibility": p["no_elig"], "story": p["story"],
                     "group": "general", "order": 11 + i})
    key = pd.DataFrame(rows)
    key["order"] = key["order"].astype(int)
    key = key.sort_values(["group", "order"], key=lambda s: s.map({"practice": 0}).fillna(1) if s.name == "group" else s)
    qd, meta = qrels(), s2.load_meta()
    key["qrel"] = [qrel_of({"case_id": r.case_id, "trial": r.trial}, meta, qd) for r in key.itertuples()]
    key["relevant"] = [("yes" if q in (1, 2) else "no" if q == 0 else screen.get((r.case_id, r.trial), "not screened"))
                       for q, r in zip(key["qrel"], key.itertuples())]
    key.to_csv(V3 / "blind_key.csv", index=False)
    s = key[key.group != "practice"]
    assert len(s.story.unique()) == len(s) and len(s.trial.unique()) == len(s), "story or trial repeats"
    new = s[s.order.between(11, 30)]
    report = ["# Expert review v3 — selection report", "",
              f"Seed {SEED}. Orders 1-10 and 31-40 and the 5 practice cases are the v2 cases, unchanged. "
              f"Orders 11-30 re-drawn: {len(new)} cases.", "",
              "New hard rule for 11-30: the patient and the trial concern the same condition (TREC-2021 qrel 1/2 pass, "
              f"qrel 0 fails, unjudged pairs screened in `{SCREEN.name}` from patient and trial text only, never the AI answer).", "",
              "## Orders 11-30", "", new.groupby(["stratum", "system", "regime"]).size().rename("n").reset_index()
              .to_markdown(index=False), "",
              "## Verdicts, all 40", "", s["decision"].value_counts().rename("n").to_frame().to_markdown(), "",
              "## Patient–trial fit, all 40 (1-10 and 31-40 reported only, not changed)", "",
              s.groupby(s.order.map(lambda o: "1-10" if o <= 10 else "11-30" if o <= 30 else "31-40 (oracle trial)"))
              ["relevant"].value_counts().rename("n").reset_index().to_markdown(index=False), "",
              "## Shortfalls", ""] + ([f"- {x}" for x in short] or ["none"]) + [
              "", "Verdict mix is limited by what the system produced: likely_match is rare (one related, unused pair "
              "exists) and no cannot_determine output sits on a related patient–trial pair. Outputs are never changed to "
              "balance verdict types.", ""]
    (V3 / "selection_report.md").write_text("\n".join(report))
    print("\n".join(report))


def gen_path(case_id: str, backbone: str, system: str) -> Path:
    """The stored generation record a card came from (the AI output itself is never rewritten)."""
    bb = backbone.replace("/", "__")
    roots = [s2.BASELINE_ROOT / system] if system != "V-final" else \
        [r for k, r in s2.GEN_ROOTS.items() if k not in ("nucmed", "nucmed_practice")] + [s2.NM_V2_ROOT]
    hits = [r / bb / f"{case_id}.json" for r in roots if (r / bb / f"{case_id}.json").exists()]
    assert len(hits) >= 1, (case_id, backbone, system)
    return hits[0]


def v2_format_card(r: dict, pool_ix: dict) -> dict:
    """The v2-format card of a key row: the v2 file for kept cases, a fresh build_card for re-drawn ones."""
    fp = V2 / "cards" / f"{r['blind_id']}.json"
    if int(r["order"]) in FROZEN_ORDERS:
        return json.loads(fp.read_text())
    return pool_ix[(r["case_id"], r["backbone"], r["system"])]["card"]


def scored_rows() -> list[dict]:
    with (V3 / "blind_key.csv").open() as f:
        return sorted((r for r in csv.DictReader(f) if r["group"] != "practice"), key=lambda r: int(r["order"]))


def write_worksheet(pool_all: list[dict]) -> None:
    """Patient text + full trial criteria for all 40 cases, for writing short labels. No AI answer in it."""
    ix = {(c["case_id"], c["backbone"], c["system"]): c for c in pool_all}
    out = []
    for r in scored_rows():
        card = v2_format_card(r, ix)
        out.append({"blind_id": r["blind_id"], "order": int(r["order"]), "doc": card["trial"]["doc"],
                    "patient": card["patient"]["original"],
                    "trial_title": card["trial"]["title"],
                    "criteria": [{"heading": g["heading"], "items": g["items"]} for g in card["trial"]["full"]["eligibility"]]})
    (V3 / "_labels").mkdir(exist_ok=True)
    (V3 / "_labels" / "worksheet.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(f"[wrote] worksheet: {len(out)} cases, {sum(len(g['items']) for o in out for g in o['criteria'])} criteria")


def _verbatim(bullets: list[str], rec: dict) -> None:
    """Every non-verdict bullet is text the model produced (answer, still-to-check items, safety note)."""
    from review_cards import _clean
    parsed = rec.get("parsed") or {}
    src = " ".join(_clean(x) for x in [rec.get("patient_facing_answer") or parsed.get("patient_facing_answer") or "",
                                        parsed.get("safety_note") or ""]
                   + (rec.get("missing_patient_facts") or []) + (rec.get("unresolved_study_requirements") or []))
    src = " ".join(src.split())
    for b in bullets[1:]:
        t = " ".join(b.removeprefix("Still to check: ").split())
        assert t in src, f"bullet is not model text: {t[:80]}"


def write_cards() -> None:
    from review_cards import answer_bullets_v3, build_card_v3
    labels = {}
    for fp in sorted((V3 / "_labels").glob("labels_*.json")):   # one file per case: labels_<blind_id>.json
        labels.update(json.loads(fp.read_text()))
    ix = {(c["case_id"], c["backbone"], c["system"]): c for c in load_pool()}
    titles = (pd.read_parquet(ROOT / "data/processed/trec_ct_docs.parquet", columns=["doc_id", "title"])
              .set_index("doc_id")["title"].to_dict())
    (V3 / "cards").mkdir(exist_ok=True)
    rows = scored_rows()
    v2_ans = {r["blind_id"]: json.loads((V2 / "cards" / f"{r['blind_id']}.json").read_text())["answer"]
              for r in v2_key() if r["group"] != "practice"}
    for r in rows:
        card2 = v2_format_card(r, ix)
        card2["trial"]["title"] = card2["trial"]["title"] or titles.get(card2["trial"]["doc"], "")
        rec = json.loads(gen_path(r["case_id"], r["backbone"], r["system"]).read_text())
        if int(r["order"]) in FROZEN_ORDERS or r["blind_id"] in v2_ans:
            answer = v2_ans[r["blind_id"]]   # same generation as in v2: v2 statements, so expert / v2 judge marks map
        else:
            answer = answer_bullets_v3(rec)
            _verbatim(answer, rec)
        card = build_card_v3(card2, labels[r["blind_id"]], answer)
        (V3 / "cards" / f"{r['blind_id']}.json").write_text(
            json.dumps({"blind_id": r["blind_id"], "group": r["group"], **card}, indent=1, ensure_ascii=False))
    for r in rows:   # kept cases keep their exact statements, so expert 1's and the v2 judges' A-marks still map
        if int(r["order"]) in FROZEN_ORDERS or r["blind_id"] in v2_ans:
            assert json.loads((V3 / "cards" / f"{r['blind_id']}.json").read_text())["answer"] == v2_ans[r["blind_id"]]
    old = {r["blind_id"]: r for r in v2_key()}
    assert all(old[r["blind_id"]]["order"] == r["order"] for r in rows if int(r["order"]) in FROZEN_ORDERS)
    pd.DataFrame([{"order": r["order"], "blind_id": r["blind_id"]} for r in rows]).to_csv(V3 / "scoring_sheet.csv",
                                                                                          index=False)
    print(f"[wrote] {len(rows)} v3 cards; 1-10 and 31-40 answers identical to v2; kept blind_ids/orders unchanged")


def main() -> int:
    pool = annotate(load_pool())
    if "--pool" in sys.argv:
        write_screen(pool)
    if "--select" in sys.argv:
        select(pool)
    if "--worksheet" in sys.argv:
        write_worksheet(load_pool())
    if "--cards" in sys.argv:
        write_cards()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
