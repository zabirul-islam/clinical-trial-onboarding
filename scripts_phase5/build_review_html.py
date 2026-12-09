#!/usr/bin/env python3
"""
Build the self-contained expert review pages (v2).

Review.html  : the scored cases, in blocks of 10, three columns per case (patient | trial the AI was given |
               AI answer) and four questions (verdict right? / mark each statement / could it mislead? / clear?).
Practice.html: the practice cases, same layout, each with a closed answer key.

Cards come from scripts_phase5/select_cases_v2.py (outputs/expert_review/v2/cards/); the page template is in
review_page.py. The evidence parsers below are shared with review_cards.py.

Run:
  python scripts_phase5/build_review_html.py             # Review.html
  python scripts_phase5/build_review_html.py --practice  # Practice.html
  python scripts_phase5/build_review_html.py --v3        # v3/Review.html (cards from build_v3_packet.py)
  python scripts_phase5/build_review_html.py --selftest
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V2 = ROOT / "outputs" / "expert_review" / "v2"


def _bullets(text: str) -> list[str]:
    """Split a criteria blob (' - 1. ... - 2. ...') into clean bullet strings."""
    text = text.strip()
    if not text:
        return []
    out = []
    # split on " - " bullets and on inline list numbering ("... eligible. 2. Cranial ...", "0-10 5. AIS ...",
    # "deficit. 2. any structural ..."): "N." must be followed by a space and a letter, so decimals like
    # "1.5 ULN" never split
    for it in re.split(r"\s-\s+|(?<=\S)\s+(?=\d{1,2}\.\s+[A-Za-z(])", text):
        it = it.strip().strip("-").strip()
        # drop list numbering ("1. ", "2) ", "1.2. ") only -- never a leading value such as "18 years" or "0-6"
        it = re.sub(r"^\d+(\.\d+)*[.)]\s+", "", it).strip()
        if it:
            out.append(it)
    return out


def _split_incl_excl(t: str) -> tuple[str, str]:
    il = re.search(r"Inclusion Criteria\s*:?", t, re.I)
    el = re.search(r"Exclusion Criteria\s*:?", t, re.I)
    inc = exc = ""
    if il:
        end = el.start() if (el and el.start() > il.start()) else len(t)
        inc = t[il.end():end]
    if el:
        exc = t[el.end():]
    return inc, exc


def _join_chunks(chunks: list[str]) -> str:
    """Passages are fixed-width chunks; rejoin a word split across a boundary ("aden" + "ocarcinoma")."""
    out = ""
    for c in chunks:
        if out and re.search(r"[A-Za-z]$", out) and re.match(r"[a-z]", c):
            out += c
        else:
            out = (out + " " + c) if out else c
    return out


# fixed section names of the older NCI eligibility layout (explicit list: generic all-caps matching
# swallows neighbouring abbreviations such as "Stage I" or "CT")
NCI_HEADING = re.compile(r"\b(DISEASE CHARACTERISTICS|PATIENT CHARACTERISTICS|PRIOR CONCURRENT THERAPY)\s*:")


def _eligibility_groups(text: str) -> list[dict]:
    """Eligibility text -> [{heading, items}] for both ClinicalTrials.gov formats."""
    def dedupe(xs):
        seen, out = set(), []
        for x in xs:
            if x not in seen:
                seen.add(x); out.append(x)
        return out
    first = re.search(r"(Inclusion|Exclusion) Criteria", text, re.I)
    if first:
        inc, exc = _split_incl_excl(text)
        # text before the first heading = the shown chunk started mid-list; keep it, do not drop it
        lead = text[:first.start()].strip(" -[:")
        groups = ([("Criteria (start of list not shown)", _bullets(lead))] if lead else [])
        groups += [("Inclusion criteria", _bullets(inc)), ("Exclusion criteria", _bullets(exc))]
    elif NCI_HEADING.search(text):  # older NCI layout: DISEASE / PATIENT CHARACTERISTICS, PRIOR THERAPY ...
        parts = NCI_HEADING.split(text)
        groups = [("Eligibility", _bullets(parts[0]))] if parts[0].strip() else []
        groups += [(parts[i].strip().capitalize(), _bullets(parts[i + 1])) for i in range(1, len(parts) - 1, 2)]
    else:
        groups = [("Eligibility criteria", _bullets(text))]
    return [{"heading": h, "items": dedupe(xs)} for h, xs in groups if xs]


def parse_evidence(ev: str) -> dict:
    """Structure the shown trial text by trial: eligibility as bullet groups, other passages as text."""
    parts = re.split(r"\[Passage \d+ \| doc=([^ |]*) *\| section=(\w+)\]", ev)
    # re.split with two capturing groups -> [pre, doc1, sec1, text1, doc2, sec2, text2, ...]
    passages = [(parts[i], parts[i + 1], parts[i + 2].strip()) for i in range(1, len(parts) - 2, 3)]
    if not passages:  # no passage headers matched -> treat whole thing as raw
        return {"trials": [], "raw": ev.strip()}
    order = list(dict.fromkeys(d for d, _, _ in passages))
    trials = []
    for doc in order:
        mine = [(sec, t) for d, sec, t in passages if d == doc]
        elig = _join_chunks([t for sec, t in mine if sec == "eligibility"])
        other = "\n\n".join(f"[{sec.replace('_', ' ')}]\n{t}" for sec, t in mine if sec != "eligibility" and t)
        trials.append({"doc": doc, "eligibility": _eligibility_groups(elig) if elig else [], "other": other})
    return {"trials": trials, "raw": ev.strip()}


def load_cases(practice: bool, base: Path = V2) -> list[dict]:
    """Cards in presentation order. Practice cards carry their answer key (practice_answers.py)."""
    with (base / "blind_key.csv").open() as f:
        key = [r for r in csv.DictReader(f) if (r["group"] == "practice") == practice]
    key.sort(key=lambda r: int(r["order"]))
    keys = {}
    if practice:
        from practice_answers import ANSWERS
        keys = ANSWERS
    cases = []
    for r in key:
        card = json.loads((base / "cards" / f"{r['blind_id']}.json").read_text())
        if practice:
            card["key"] = keys.get(r["case_id"])
        cases.append(card)
    return cases


def selftest() -> None:
    assert _bullets("x. 2. Cranial palsies 3. Hepatic disease 1.5 ULN") == ["x.", "Cranial palsies",
                                                                           "Hepatic disease 1.5 ULN"]
    ev = parse_evidence("[Passage 1 | doc=NCT1 | section=eligibility]\nend of item - Inclusion Criteria: - Adult aden\n\n"
                        "[Passage 2 | doc=NCT1 | section=eligibility]\nocarcinoma - Exclusion Criteria: - Pregnancy\n\n"
                        "[Passage 3 | doc=NCT2 | section=eligibility]\nDISEASE CHARACTERISTICS: - Stage I PATIENT "
                        "CHARACTERISTICS: - Age 18\n\n[Passage 4 | doc=NCT2 | section=summary]\nA PET study.")
    t1, t2 = ev["trials"]
    assert [g["heading"] for g in t1["eligibility"]] == ["Criteria (start of list not shown)", "Inclusion criteria",
                                                          "Exclusion criteria"], t1
    assert t1["eligibility"][1]["items"] == ["Adult adenocarcinoma"], t1
    assert [g["heading"] for g in t2["eligibility"]] == ["Disease characteristics", "Patient characteristics"], t2
    assert t2["other"] == "[summary]\nA PET study.", t2
    assert _bullets("- 1. 18 years or older - 2) 0-6 year old girls - 50 to 80 years of age") == [
        "18 years or older", "0-6 year old girls", "50 to 80 years of age"]  # values kept, list numbers dropped
    from review_page import build_html
    html = build_html([{"blind_id": "x", "patient": {"facts": ["a</script>"], "ask": "?", "original": ""},
                        "trial": {"doc": "N", "title": "", "about": [], "groups": [], "no_eligibility": True,
                                  "full": {"eligibility": [], "other": ""}}, "answer": ["Verdict: x"]}])
    assert "a</script>" not in html and "a<\\/script>" in html   # card text cannot break out of the script tag
    print("[selftest] PASS")


def main() -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if "--selftest" in sys.argv:
        selftest()
        return 0
    from review_page import build_html
    practice = "--practice" in sys.argv
    base = V2.parent / "v3" if "--v3" in sys.argv and not practice else V2   # v3: scored page only
    cases = load_cases(practice, base)
    out = base / ("Practice.html" if practice else "Review.html")
    out.write_text(build_html(cases, practice), encoding="utf-8")
    print(f"[wrote] {out}  ({len(cases)} cases, {out.stat().st_size // 1024} KB, self-contained)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
