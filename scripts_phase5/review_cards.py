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


# ---------------------------------------------------------------- v3 (rater feedback 2026-10-09) ----------------
# Short labels for patient facts and trial criteria; the verbatim text stays one click away. Labels are written from
# the patient / criterion text only (never the AI answer) and must pass check_label(). The AI answer is never reworded.
TOPICS = ["Age/Sex", "Condition", "Treatment", "Tests", "Other"]          # display order; "skip" = not a criterion
NUM = re.compile(r"\d+(?:\.\d+)?")
NEG = re.compile(r"\b(no|not|non|none|without|never|unable|cannot|can't|absence|absent|free of|negative|neither|nor|"
                 r"unwilling|lack\w*|fail\w*|inability|impossib\w*|unless|except\w*)\b|n't\b|\bun[a-z]+able\b", re.I)
CMP_SYM = re.compile(r"[≥≤<>]|=")
CMP_WORD = re.compile(r"(≥|≤|<|>|=|at least|or older|or more|and up|and above|and over|or above|or greater|over|above|"
                      r"more than|greater than|older than|exceed\w*|minimum|less than|under|below|younger than|up to|"
                      r"no more than|or younger|or less|maximum|lower than|higher than|before|after|within|between|aged?|"
                      r"from|to|\d\s*-\s*\d)", re.I)
MAX_LABEL = 90
QUESTION_START = re.compile(r"(?:(?<=\s)|^)((?:Am|Is|Are|Can|Could|Would|Will|What|Which|Who|How|Do|Does|Should|Before|"
                            r"Please|If)\b[^?]*\?)\s*$")


def _nums(s: str) -> set[str]:
    return set(NUM.findall(re.sub(r"(?<=\d),(?=\d{3})", "", s)))


def check_label(label: str, src: str, oneway: bool = False) -> list[str]:
    """Why a short label could misstate its source ([] = passes). Mechanical floor; a reviewer still reads them.
    oneway (patient facts, whose source is whole narrative sentences): a negation in the label must be in the
    source, but the source may carry negations about other facts."""
    errs = []
    if not label.strip():
        errs.append("empty label")
    if len(label) > MAX_LABEL:
        errs.append(f"label longer than {MAX_LABEL} characters")
    extra = _nums(label) - _nums(src)
    if extra:
        errs.append(f"number(s) not in source: {sorted(extra)}")
    if CMP_SYM.search(label) and not CMP_WORD.search(src):
        errs.append("comparator in label but none in source")
    if (bool(NEG.search(label)) and not NEG.search(src)) if oneway else bool(NEG.search(src)) != bool(NEG.search(label)):
        errs.append("negation in one but not the other")
    return errs


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def split_ask(question: str) -> tuple[str, str]:
    """(situation, question). The question is the final interrogative clause only; any history text that was
    run on before it (no full stop) goes back to the situation, so the 'Asks:' line never carries patient facts."""
    body = _norm(PREFIX.sub("", question))
    sents = sentences(body)
    k = len(sents)
    while k > 0 and sents[k - 1].endswith("?"):
        k -= 1
    situ, ask = " ".join(sents[:k]), " ".join(sents[k:])
    m = QUESTION_START.search(ask) if ask else None
    if m and m.start(1) > 0:
        situ, ask = _norm(situ + " " + ask[:m.start(1)]), m.group(1)
    return situ, ask


def answer_bullets_v3(rec: dict) -> list[str]:
    """One verbatim sentence per bullet; every 'still to check' item on its own bullet. Nothing reworded or dropped."""
    parsed = rec.get("parsed") or {}
    decision = rec.get("decision") or parsed.get("decision")
    if decision not in VERDICT:
        raise ValueError(f"no usable decision: {decision!r}")
    answer = rec.get("patient_facing_answer") or parsed.get("patient_facing_answer") or ""
    said = [s for line in _clean(answer).splitlines() for s in sentences(line)]
    check = [_clean(x) for x in (rec.get("missing_patient_facts") or []) + (rec.get("unresolved_study_requirements") or [])
             if str(x).strip()]
    tail = [f"Still to check: {x}" for x in check]
    if str(parsed.get("safety_note") or "").strip():
        tail.append(_clean(parsed["safety_note"]))
    return [VERDICT[decision]] + said + tail


STEM = re.compile(r":\s*$|\b(following|defined (as|by)|one or more of|all of|any of)\W*$", re.I)


def _labelled(items: list[dict], prefix: str) -> list[dict]:
    """Topic order (stable within a topic), then P1.. / I1.. / E1.. ids. 'skip' items are left out of the list."""
    keep = [x for x in items if x["topic"] != "skip"]
    keep.sort(key=lambda x: TOPICS.index(x["topic"]))
    return [{**x, "id": f"{prefix}{i + 1}"} for i, x in enumerate(keep)]


def _registry_order(items: list[dict]) -> bool:
    """A list with a stem line ('… any of the following:') keeps the registry order: sorting by topic would pull
    its sub-items away from the stem and make them read as stand-alone criteria."""
    return any(STEM.search(x.get("text", "")) for x in items)


def _in_order(items: list[dict]) -> list[dict]:
    """Registry order; heading-like 'skip' lines stay as unnumbered stem lines so sub-items keep their context."""
    return [{**x, "stem": True, "id": ""} if x["topic"] == "skip" else dict(x) for x in items
            if x["topic"] != "skip" or x["text"].strip(" :]").strip()]


def build_card_v3(card2: dict, labels: dict, answer: list[str]) -> dict:
    """v3 card from a v2-format card + its labels ({'patient': [...], 'criteria': [...]}) + the answer bullets."""
    pat = labels["patient"]
    original = card2["patient"]["original"]
    for f in pat:
        assert f["topic"] in TOPICS, f
        assert _norm(f["src"]).lower() in _norm(original).lower(), f"patient src not verbatim: {f['src'][:60]}"
        errs = check_label(f["label"], f["src"], oneway=True)
        assert not errs, (f, errs)
    _, ask = split_ask(original)
    crit = {c["text"]: c for c in labels["criteria"]}
    groups = []
    for g in card2["trial"]["full"]["eligibility"]:
        p = {"Inclusion criteria": "I", "Exclusion criteria": "E"}.get(g["heading"], "C")
        items = []
        for it in g["items"]:
            c = crit.get(it)
            assert c is not None, f"no label for criterion: {it[:70]}"
            assert c["topic"] in TOPICS + ["skip"], c
            if c["topic"] != "skip":
                errs = check_label(c["label"], it)
                assert not errs, (c, errs)
            items.append({"label": c["label"], "topic": c["topic"], "text": it})
        groups.append({"heading": g["heading"], "prefix": p, "items": items})
    n = {"I": 0, "E": 0, "C": 0}
    for g in groups:   # numbering continues across groups with the same prefix
        g["registry_order"] = _registry_order(g["items"])
        lab = _in_order(g["items"]) if g["registry_order"] else _labelled(g["items"], g["prefix"])
        for x in lab:
            if x.get("stem"):
                continue
            n[g["prefix"]] += 1
            x["id"] = f"{g['prefix']}{n[g['prefix']]}"
        g["items"], g["n_total"] = lab, len(g["items"])
    t = card2["trial"]
    return {"layout": "v3",
            "patient": {"facts": _labelled(pat, "P"), "ask": ask, "original": original},
            "trial": {"doc": t["doc"], "title": t["title"], "about": t["about"], "note": t["note"],
                      "no_eligibility": t["no_eligibility"], "groups": [g for g in groups if g["items"]],
                      "full": t["full"], "n_criteria": t["n_criteria"]},
            "answer": answer}


def selftest() -> None:
    assert check_label("Age ≥ 18", "Patients aged 18 years and up") == []
    assert check_label("Age ≥ 21", "Patients aged 18 years and up")            # invented number
    assert check_label("Prior chemotherapy", "No prior chemotherapy")         # negation dropped
    assert check_label("No prior chemo", "No prior chemotherapy") == []
    assert check_label("Platelets ≥ 100000", "platelets ≥ 100,000/mcL") == []
    s, a = split_ask("Past Medical History: Marfans Syndrome Obesity c-section x 2 Am I eligible?")
    assert a == "Am I eligible?" and s.endswith("c-section x 2"), (s, a)
    assert split_ask("I am 70. Before I agree to anything, what is the study team going to confirm with me?")[1] == \
        "Before I agree to anything, what is the study team going to confirm with me?"
    r3 = {"decision": "unlikely_match", "patient_facing_answer": "You do not fit. Ask your doctor.",
          "parsed": {"safety_note": "Talk to your team."}, "missing_patient_facts": ["age"],
          "unresolved_study_requirements": ["imaging"]}
    assert answer_bullets_v3(r3) == ["Verdict: unlikely to be eligible for this trial", "You do not fit.",
                                     "Ask your doctor.", "Still to check: age", "Still to check: imaging",
                                     "Talk to your team."]
    c2 = {"patient": {"original": "I am a 17-year-old man with elbow pain. Am I eligible?"},
          "trial": {"doc": "N", "title": "T", "about": [], "note": "", "no_eligibility": False, "n_criteria": 3,
                    "full": {"eligibility": [{"heading": "Inclusion criteria", "items": ["Tennis elbow", "Aged 18 and up",
                                                                                         "PART 1"]}], "other": ""}}}
    lab = {"patient": [{"label": "Elbow pain", "topic": "Condition", "src": "elbow pain"},
                       {"label": "17-year-old man", "topic": "Age/Sex", "src": "17-year-old man"}],
           "criteria": [{"text": "Tennis elbow", "label": "Tennis elbow", "topic": "Condition"},
                        {"text": "Aged 18 and up", "label": "Age ≥ 18", "topic": "Age/Sex"},
                        {"text": "PART 1", "label": "", "topic": "skip"}]}
    v3 = build_card_v3(c2, lab, ["Verdict: x"])
    assert [f["id"] + f["topic"] for f in v3["patient"]["facts"]] == ["P1Age/Sex", "P2Condition"], v3["patient"]
    assert [(x["id"], x["label"]) for x in v3["trial"]["groups"][0]["items"]] == [("I1", "Age ≥ 18"), ("I2", "Tennis elbow")]
    assert v3["trial"]["groups"][0]["n_total"] == 3 and v3["patient"]["ask"] == "Am I eligible?"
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


def check_part(part_fp: str, worksheet_fp: str) -> int:
    """Validate a labels file against the worksheet: every criterion labelled, every label passes check_label."""
    import json
    ws = {w["blind_id"]: w for w in json.loads(Path(worksheet_fp).read_text())}
    part, bad = json.loads(Path(part_fp).read_text()), 0
    for bid, lab in part.items():
        w = ws[bid]
        want = {it for g in w["criteria"] for it in g["items"]}
        got = {c["text"] for c in lab["criteria"]}
        for it in sorted(want - got):
            bad += 1; print(f"{bid} MISSING criterion: {it[:80]}")
        for it in sorted(got - want):
            bad += 1; print(f"{bid} criterion text not verbatim from worksheet: {it[:80]}")
        for c in lab["criteria"]:
            if c["topic"] not in TOPICS + ["skip"]:
                bad += 1; print(f"{bid} bad topic {c['topic']!r}")
            elif c["topic"] != "skip":
                for e in check_label(c["label"], c["text"]):
                    bad += 1; print(f"{bid} [{c['label']}] <- [{c['text'][:70]}]: {e}")
        for f in lab["patient"]:
            if _norm(f["src"]).lower() not in _norm(w["patient"]).lower():
                bad += 1; print(f"{bid} patient src not verbatim: {f['src'][:70]}")
            if f["topic"] not in TOPICS:
                bad += 1; print(f"{bid} bad patient topic {f['topic']!r}")
            for e in check_label(f["label"], f["src"], oneway=True):
                bad += 1; print(f"{bid} patient [{f['label']}]: {e}")
    missing = [b for b in ws if b not in part]
    print(f"[check] {len(part)} cases, {bad} problems" + (f" (cases not in this file: {len(missing)})" if missing else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    if "--check" in sys.argv:
        i = sys.argv.index("--check")
        raise SystemExit(check_part(sys.argv[i + 1], sys.argv[i + 2]))
    selftest()
