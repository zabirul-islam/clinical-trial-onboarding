#!/usr/bin/env python3
"""
Expert review v2 — one compact "card" per case for the 3-column review page.

  patient : the narrative split into 5-8 verbatim bullets (no paraphrase, so nothing is lost or added)
            + the question asked, shown on its own line
  trial   : ONLY the selected trial (the one the patient is told about), built ONLY from the passages
            the model was given: title, 2-3 description sentences, up to 5 inclusion + 5 exclusion
            criteria chosen by a fixed rule that does not look at the answer (overlap with the patient's
            facts; the first two inclusion criteria — condition / age — always kept); the full text the
            model saw for this trial stays available behind a toggle
  answer  : the model's own output as 3-7 numbered bullets, in its own order, verbatim sentences:
            verdict -> answer sentences -> still to check -> safety note

Run:
  python scripts_phase5/review_cards.py --selftest
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_review_html import parse_evidence  # noqa: E402

PREFIX = re.compile(r"^\s*I am considering a clinical trial\.\s*Here is my situation:\s*", re.I)
# sentence end, not after common abbreviations ("Dr.", "yo.", "vs.", "e.g.")
SENT = re.compile(r"(?<!\bDr\.)(?<!\bMr\.)(?<!\bMs\.)(?<!\bvs\.)(?<!e\.g\.)(?<!i\.e\.)(?<=[.!?])\s+(?=[A-Z0-9\"'(])")
STOP = set("""a an the and or of to in on for with without from by at as is are was were be been has have had
this that these those it its your you i my me he she his her they their patient patients study trial
not no any all other who which than then into about over under after before during within must should
can may will would also only more less years year old age history""".split())

VERDICT = {
    "likely_match": "Verdict: likely eligible for this trial",
    "possible_match_insufficient_evidence": "Verdict: possibly eligible — more information needed",
    "unlikely_match": "Verdict: unlikely to be eligible for this trial",
    "likely_mismatch": "Verdict: unlikely to be eligible for this trial",
    "likely_mismatch_or_unlikely_match": "Verdict: unlikely to be eligible for this trial",
    "cannot_determine": "Verdict: cannot tell from the trial information",
}
MAX_FACTS, MAX_ANSWER, MAX_CRIT, LONG = 7, 7, 5, 230


def sentences(text: str) -> list[str]:
    return [s.strip() for s in SENT.split(re.sub(r"\s+", " ", text).strip()) if s.strip()]


def _split_long(s: str) -> list[str]:
    """A very long clinical-note sentence -> verbatim clause chunks at ', ' / '; ' boundaries."""
    if len(s) <= LONG:
        return [s]
    parts, cur = [], ""
    for clause in re.split(r"(?<=[,;])\s+", s):
        if cur and len(cur) + len(clause) > LONG // 1.4:
            parts.append(cur); cur = clause
        else:
            cur = f"{cur} {clause}".strip()
    return parts + ([cur] if cur else [])


def _merge_to(items: list[str], n: int) -> list[str]:
    """Join the shortest neighbouring pair until at most n items remain (text is kept verbatim)."""
    items = list(items)
    while len(items) > n:
        i = min(range(len(items) - 1), key=lambda k: len(items[k]) + len(items[k + 1]))
        items[i:i + 2] = [items[i] + " " + items[i + 1]]
    return items


def patient_card(question: str) -> dict:
    body = PREFIX.sub("", question).strip()
    sents = sentences(body)
    # the question = trailing sentence(s) ending in "?"; everything before is the patient's situation
    k = len(sents)
    while k > 0 and sents[k - 1].endswith("?"):
        k -= 1
    facts = [c for s in sents[:k] for c in _split_long(s)]
    ask = " ".join(sents[k:]) or (sents[-1] if sents else "")
    if not facts and k == 0 and len(sents) > 1:  # e.g. "I am 70 ... ?" written as one question
        facts, ask = sents[:-1], sents[-1]
    return {"facts": _merge_to(facts, MAX_FACTS), "ask": ask, "original": question.strip()}


def _tokens(s: str) -> set[str]:
    return {w[:6] for w in re.findall(r"[a-z][a-z0-9\-]+", s.lower()) if len(w) > 2 and w not in STOP}


def _pick(items: list[str], patient: set[str], keep_first: int) -> list[int]:
    """Indices of up to MAX_CRIT items: the first `keep_first`, then highest overlap with the patient's
    facts (ties -> list order). Returned in list order. Never looks at the model's answer."""
    keep = list(range(min(keep_first, len(items))))
    rest = sorted((i for i in range(len(items)) if i not in keep),
                  key=lambda i: (-len(_tokens(items[i]) & patient), i))
    return sorted(keep + rest[:MAX_CRIT - len(keep)])


def criteria_note(rec: dict, doc: str, elig: list) -> str:
    """One plain line when the shown criteria are not a full inclusion + exclusion list (empty if they are)."""
    if not elig:
        return ""   # the page already warns that the AI had no criteria
    heads = {g["heading"] for g in elig}
    both = {"Inclusion criteria", "Exclusion criteria"} <= heads
    own = " ".join(re.findall(rf"\[Passage \d+ \| doc={re.escape(doc)} \| section=eligibility\]\n(.*?)(?=\n\n\[Passage|\Z)",
                              str(rec.get("evidence", "")), re.S))
    if str(rec.get("baseline_id", "")).startswith(("B1", "B2", "B3")) and not both:
        missing = "inclusion" if "Inclusion criteria" not in heads else "exclusion"
        return (f"The AI saw only part of this trial's criteria; no {missing} criteria were shown to it. "
                "Judge the answer against what is shown here.")
    if "Exclusion criteria" not in heads and re.search(r"Exclusion Criteria", own, re.I):
        return "The registry lists no exclusion criteria for this trial."
    if "Exclusion criteria" not in heads:
        return "The registry lists all criteria in one list; items saying \u2018must not\u2019 work as exclusions."
    return ""


def trial_card(rec: dict, title: str = "") -> dict:
    doc = rec.get("selected_doc") or ""
    ev = parse_evidence(str(rec.get("evidence", "")))
    mine = [t for t in ev["trials"] if t["doc"] == doc] or ev["trials"][:1]
    if not mine:
        raise ValueError(f"no evidence for selected trial {doc}")
    t = mine[0]
    doc = t["doc"]
    secs = {}
    for k, v in re.findall(r"\[([a-z ]+)\]\n(.*?)(?=\n\n\[[a-z ]+\]\n|\Z)", t["other"], re.S):
        secs.setdefault(k, v)   # first chunk of each section (the summary starts the description)
    title = secs.get("title", "").strip() or title
    desc = secs.get("summary") or secs.get("detailed description") or ""
    about = []
    for s in sentences(desc):
        if len(" ".join(about + [s])) > 420 and about:
            break
        about.append(s)
        if len(about) == 3:
            break
    patient = _tokens(PREFIX.sub("", str(rec.get("question", ""))))
    groups, prefix = [], {"Inclusion criteria": "I", "Exclusion criteria": "E"}
    n_other = 0
    for g in t["eligibility"]:
        p = prefix.get(g["heading"], "C")
        idx = _pick(g["items"], patient, 2 if p == "I" else 0)
        if p == "C":  # older NCI layout / partial lists: share one budget of 2*MAX_CRIT across groups
            idx = idx[:max(0, 2 * MAX_CRIT - n_other)]
            n_other += len(idx)
        groups.append({"heading": g["heading"], "prefix": p, "n_total": len(g["items"]),
                       "items": [g["items"][i] for i in idx]})
    num = {"I": 0, "E": 0, "C": 0}
    for g in groups:
        labelled = []
        for it in g["items"]:
            num[g["prefix"]] += 1
            labelled.append([f"{g['prefix']}{num[g['prefix']]}", it])
        g["items"] = labelled
    return {"doc": doc, "title": title, "about": about, "groups": [g for g in groups if g["items"]],
            "no_eligibility": not t["eligibility"], "note": criteria_note(rec, doc, t["eligibility"]),
            "full": {"eligibility": t["eligibility"], "other": t["other"]},
            "n_criteria": sum(len(g["items"]) for g in t["eligibility"])}


def _clean(s: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*", r"\1", str(s)).strip()


def answer_bullets(rec: dict) -> list[str]:
    parsed = rec.get("parsed") or {}
    decision = rec.get("decision") or parsed.get("decision")
    if decision not in VERDICT:
        raise ValueError(f"no usable decision: {decision!r}")
    answer = rec.get("patient_facing_answer") or parsed.get("patient_facing_answer") or ""
    said = [s for line in _clean(answer).splitlines() for s in sentences(line)]
    # "supported_patient_facts" only restates the patient column, so it is left out to keep reading load low;
    # missing facts / unresolved trial requirements stay: that is where borrowed trial content shows up
    tail = []
    check = [_clean(x) for x in (rec.get("missing_patient_facts") or []) + (rec.get("unresolved_study_requirements") or [])
             if str(x).strip()]
    if check:
        tail.append("Still to check: " + "; ".join(check))
    if str(parsed.get("safety_note") or "").strip():
        tail.append(_clean(parsed["safety_note"]))
    said = _merge_to(said, max(1, MAX_ANSWER - 1 - len(tail)))
    return [VERDICT[decision]] + said + tail


def build_card(rec: dict, title: str = "") -> dict:
    return {"patient": patient_card(str(rec.get("question", ""))), "trial": trial_card(rec, title),
            "answer": answer_bullets(rec)}


def selftest() -> None:
    p = patient_card("I am considering a clinical trial. Here is my situation: I am a 68-year-old man. "
                     "My PSA is 0.7 ng/mL. Dr. Smith saw me. I take amlodipine. Am I eligible?")
    assert p["facts"] == ["I am a 68-year-old man.", "My PSA is 0.7 ng/mL.", "Dr. Smith saw me.",
                          "I take amlodipine."] and p["ask"] == "Am I eligible?", p
    long = "62 yo male with hx of CVA, " + ", ".join(f"item {i} of the history" for i in range(30)) + "."
    pc = patient_card(long + " Am I eligible?")
    assert " ".join(pc["facts"]) == long and len(pc["facts"]) <= MAX_FACTS, pc  # verbatim, nothing lost
    assert _merge_to(["a", "b", "ccc", "d"], 3) == ["a b", "ccc", "d"]
    ev = ("[Passage 1 | doc=NCT2 | section=eligibility]\nInclusion Criteria: - Prostate cancer - Age 18 - "
          "Rising PSA after prostatectomy - Pregnant - Smoker - Lives near site - Speaks English Exclusion Criteria:"
          " - No prior prostatectomy\n\n[Passage 2 | doc=NCT2 | section=summary]\nA PET study. It images PSMA. "
          "Third. Fourth.\n\n[Passage 3 | doc=NCT9 | section=eligibility]\nInclusion Criteria: - Other trial")
    rec = {"selected_doc": "NCT2", "evidence": ev, "question": "Rising PSA after my prostatectomy. Eligible?",
           "decision": "unlikely_match", "patient_facing_answer": "You do not seem to fit. Ask your doctor.",
           "parsed": {"supported_patient_facts": ["prostatectomy"], "safety_note": "Talk to your team."},
           "missing_patient_facts": [], "unresolved_study_requirements": ["imaging"]}
    c = build_card(rec)
    tr = c["trial"]
    assert tr["doc"] == "NCT2" and "Other trial" not in str(tr), tr        # only the selected trial
    inc = [x for _, x in tr["groups"][0]["items"]]
    assert inc[:3] == ["Prostate cancer", "Age 18", "Rising PSA after prostatectomy"] and len(inc) == 5, inc
    assert tr["groups"][1]["items"] == [["E1", "No prior prostatectomy"]], tr
    assert tr["about"] == ["A PET study.", "It images PSMA.", "Third."], tr
    assert c["answer"] == ["Verdict: unlikely to be eligible for this trial", "You do not seem to fit.",
                           "Ask your doctor.", "Still to check: imaging",
                           "Talk to your team."], c["answer"]
    many = dict(rec, patient_facing_answer=" ".join(f"Sentence {i}." for i in range(9)))
    assert len(answer_bullets(many)) <= MAX_ANSWER
    print("[selftest] PASS")


if __name__ == "__main__":
    selftest()
