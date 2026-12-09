#!/usr/bin/env python3
"""
Expert review v3 — internal QC reports (never shown to raters; no AI output is changed).

  hard_conflicts.md   deterministic age / sex check: patient age or sex outside a trial's stated age range or sex,
                      for the 40 packet cases and for every parseable V-final generation (n114 cohort). Counts how many
                      "possible" / "likely" verdicts a post-hoc hard-criterion demotion would turn into "unlikely".
                      As-run results are unchanged. Every packet flag is listed for manual confirmation.
  statement_audit.csv per AI statement in the 40 cases: numbers / capitalised terms that appear in neither the
                      patient text nor the full trial text the AI was given (a lead for "?" marks, not a verdict).

Run:
  python scripts_phase5/qc_v3.py            # needs v3/blind_key.csv and v3/cards (build_v3_packet.py)
  python scripts_phase5/qc_v3.py --selftest
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[1]
V3 = ROOT / "outputs" / "expert_review" / "v3"
AGE_WORD = re.compile(r"\b(age|aged|ages|years?|yrs?|year-old|years-old|old)\b", re.I)
Y = r"(?:\s*(?:years?|yrs?)(?:\s*of\s*age|\s*old)?)"


def patient_age(text: str) -> float | None:
    t = text.lower()
    m = re.search(r"(\d+)\s*-?\s*(?:day|week|month)s?\s*-?\s*old", t)
    if m:
        return 0.0
    m = re.search(r"(\d{1,3})\s*-?\s*(?:years?|yrs?|yo|y/o|y\.o\.)\b", t) or re.search(r"\bage[d]?\s*(\d{1,3})\b", t)
    return float(m.group(1)) if m else None


def patient_sex(text: str) -> str | None:
    t = text.lower()
    f = re.search(r"\b(woman|female|girl|lady|mother|she|her|postmenopausal|pregnan\w*)\b", t)
    m = re.search(r"\b(man|male|boy|gentleman|he|his|prostate)\b", t)
    return "F" if f and not m else "M" if m and not f else None


SHORT = 80   # ponytail: only short, plain age/sex items are read; long or conditional items ("if age > 70",
             # "OR >= 50", "onset after age 5") are skipped, so the check under-flags rather than over-flags


def _item_bounds(t: str) -> tuple[float | None, float | None]:
    lo = hi = None
    for a, b in re.findall(r"(\d{1,3})\s*(?:-|to|and)\s*(\d{1,3})" + Y, t):
        lo, hi = float(a), float(b)
    for n in re.findall(r"(?:>=|at least|minimum(?: age)?(?: of)?)\s*(\d{1,3})", t):
        lo = float(n)
    for n in re.findall(r"(\d{1,3})" + Y + r"?\s*(?:or older|or above|and up|and older|or more|and more|and above|\+|and over)", t):
        lo = float(n)
    for n in re.findall(r"(?:(?<![<>])>(?!=)|older than|over|more than)\s*(\d{1,3})", t):
        lo = float(n) + 1
    for n in re.findall(r"(?:<=|up to|no more than|maximum(?: age)?(?: of)?)\s*(\d{1,3})", t):
        hi = float(n)
    for n in re.findall(r"(?:(?<![<>])<(?!=)|less than|younger than|under)\s*(\d{1,3})" + Y, t):
        hi = float(n) - 1
    return lo, hi


def trial_bounds(groups: list[dict]) -> tuple[float | None, float | None, str | None]:
    """(min age, max age, sex-only) from short inclusion / exclusion items about age or sex. Several inclusion
    age items are treated as alternatives (arms), so the widest range across them is used."""
    inc, exc_lo, exc_hi, sex, unsure = [], None, None, None, False
    for g in groups:
        is_exc = g["heading"].lower().startswith("exclusion")
        for it in g["items"]:
            t = it.lower().replace("–", "-").replace("≥", ">=").replace("≤", "<=")
            plain = re.sub(r"\b(male or female|men or women|female or male|women or men|either gender|either sex)\b", "", t)
            if len(t) > SHORT or re.search(r"\b(or|if|onset|after|before|diagnos\w*|proband)\b", plain):
                unsure |= (not is_exc and bool(AGE_WORD.search(t)) and bool(re.search(r"\d", t)))
                continue
            if AGE_WORD.search(t) and not re.search(r"\b(months?|weeks?|days?)\b", t):
                if is_exc:
                    for n in re.findall(r"(?:<|less than|younger than|under)\s*(\d{1,3})" + Y, t):
                        exc_lo = float(n)
                    for n in re.findall(r"(?:>|older than|over)\s*(\d{1,3})" + Y, t):
                        exc_hi = float(n)
                else:
                    b = _item_bounds(t)
                    if b != (None, None):
                        inc.append(b)
            if not is_exc and re.search(r"\b(women|females?|girls)\b", t) and not re.search(r"\b(men|males?|boys)\b", t):
                sex = "F"
            if not is_exc and re.search(r"\b(men|males?|boys)\b", t) and not re.search(r"\b(women|females?|girls)\b", t):
                sex = "M"
    if unsure:   # a complex age item may be an alternative arm: inclusion age range unknown
        inc = []
    lo = None if not inc or any(a is None for a, _ in inc) else min(a for a, _ in inc)
    hi = None if not inc or any(b is None for _, b in inc) else max(b for _, b in inc)
    if exc_lo is not None:
        lo = exc_lo if lo is None else max(lo, exc_lo)
    if exc_hi is not None:
        hi = exc_hi if hi is None else min(hi, exc_hi)
    return lo, hi, sex


def conflict(age, sex, bounds) -> str:
    lo, hi, tsex = bounds
    why = []
    if age is not None and lo is not None and age < lo:
        why.append(f"age {age:g} < trial min {lo:g}")
    if age is not None and hi is not None and age > hi:
        why.append(f"age {age:g} > trial max {hi:g}")
    if sex and tsex and sex != tsex:
        why.append(f"sex {sex} but trial {tsex} only")
    return "; ".join(why)


DEMOTE = {"possible_match_insufficient_evidence", "likely_match"}
# flags confirmed by reading the case, which the conservative parser misses (order -> reason)
MANUAL = {26: "age 15 > trial max 5 ('Male or female patients between 1 and 5 years of age'); parser skips it because "
              "the trial also has a conditional age item"}


def packet_conflicts() -> pd.DataFrame:
    key = pd.read_csv(V3 / "blind_key.csv")
    key = key[key.group != "practice"].sort_values("order")
    rows = []
    for r in key.itertuples():
        c = json.loads((V3 / "cards" / f"{r.blind_id}.json").read_text())
        txt = c["patient"]["original"]
        b = trial_bounds(c["trial"]["full"]["eligibility"])
        why = conflict(patient_age(txt), patient_sex(txt), b) or MANUAL.get(r.order, "")
        if r.order in MANUAL:
            why += " [confirmed by hand]"
        rows.append({"order": r.order, "decision": r.decision, "trial": r.trial, "conflict": why,
                     "demotion_would_change": bool(why) and r.decision in DEMOTE})
    return pd.DataFrame(rows)


def cohort_conflicts() -> pd.DataFrame:
    import build_v3_packet as b3
    rows = []
    for c in b3.load_pool():
        if c["system"] != "V-final" or c["nm_v2"]:
            continue
        txt = c["card"]["patient"]["original"]
        why = conflict(patient_age(txt), patient_sex(txt), trial_bounds(c["card"]["trial"]["full"]["eligibility"]))
        rows.append({"case_id": c["case_id"], "backbone": c["backbone"], "decision": c["decision"], "conflict": why})
    return pd.DataFrame(rows)


TERM = re.compile(r"\b[A-Z][A-Za-z0-9\-]{2,}\b|\b\d+(?:\.\d+)?\b")
COMMON = set("""Verdict Still You Your The This That These Please Based However Also Since There They Talk Ask
Before After Study Trial Unlikely Likely Possibly Cannot Answer Check Doctor Yes Not For With What When Which
If It In As An And Or Of On To At By We Our Some Any All Each More Less Most Being Given Even Because""".split())


def statement_audit() -> pd.DataFrame:
    key = pd.read_csv(V3 / "blind_key.csv")
    key = key[key.group != "practice"].sort_values("order")
    rows = []
    for r in key.itertuples():
        c = json.loads((V3 / "cards" / f"{r.blind_id}.json").read_text())
        t = c["trial"]
        ref = " ".join([c["patient"]["original"], t["title"], t["full"]["other"]]
                       + [x for g in t["full"]["eligibility"] for x in g["items"]]).lower()
        for i, s in enumerate(c["answer"][1:], start=2):
            miss = sorted({w for w in TERM.findall(s) if w not in COMMON and w.lower() not in ref})
            rows.append({"order": r.order, "statement": f"A{i}", "not_in_patient_or_trial": "; ".join(miss),
                         "text": s})
    return pd.DataFrame(rows)


def main() -> int:
    if "--selftest" in sys.argv:
        g = [{"heading": "Inclusion criteria", "items": ["Patients aged 18 years and up", "Adult males (18-year-old and more)"]},
             {"heading": "Exclusion criteria", "items": ["Younger than 18 years old"]}]
        assert trial_bounds(g) == (18.0, None, "M"), trial_bounds(g)
        assert trial_bounds([{"heading": "Inclusion criteria", "items": ["Men and women from 18 to 65 years old."]}])[:2] == (18, 65)
        assert patient_age("A 17-year-old male comes") == 17 and patient_age("a 3-day-old female infant") == 0
        assert conflict(17, "M", (18, None, None)) == "age 17 < trial min 18"
        print("[selftest] PASS")
        return 0
    pk = packet_conflicts()
    co = cohort_conflicts()
    co_f = co[co.conflict != ""]
    au = statement_audit()
    au.to_csv(V3 / "statement_audit.csv", index=False)
    flagged = pk[pk.conflict != ""]
    md = ["# Hard age / sex conflicts (deterministic check; internal QC)", "",
          "Patient age/sex parsed from the patient text; trial min/max age and sex-only rules parsed from the "
          "eligibility text the AI was given. A flag is a lead that needs a person to confirm it; no AI output is changed.", "",
          "## Packet (40 cases)", "", flagged.to_markdown(index=False) if len(flagged) else "none", "",
          f"Post-hoc demotion (possible/likely -> unlikely when a hard conflict exists) would change "
          f"{int(pk.demotion_would_change.sum())} of 40 packet verdicts. As-run verdicts stay as they are; raters judge them.", "",
          "## V-final cohort (all parseable generations in the review pool)", "",
          "The parser reads only short, plain age/sex items, so these counts are a lower bound (case 26 shows a miss). ",
          f"{len(co_f)} of {len(co)} generations have a hard age/sex conflict; "
          f"{int(co_f.decision.isin(DEMOTE).sum())} of those carry a possible/likely verdict and would be demoted.", "",
          co_f.groupby("decision").size().rename("n").to_frame().to_markdown() if len(co_f) else "", "",
          "## Statement audit", "",
          f"`statement_audit.csv`: {len(au)} statements; {int((au.not_in_patient_or_trial != '').sum())} contain a number "
          "or capitalised term found in neither the patient text nor the trial text (leads for \"?\" marks, not verdicts).", ""]
    (V3 / "hard_conflicts.md").write_text("\n".join(md))
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
