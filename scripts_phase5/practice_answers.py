#!/usr/bin/env python3
"""
Answer keys for the v2 practice cases (Practice.html), in the order of the four rating questions.
Keyed by case_id; outputs/expert_review/v2/blind_key.csv maps practice blind ids to case ids.
Every statement verdict was checked against the full trial text the model was given (registry-fallback evidence,
2026-10-06 v3 generations).

Run:
  python scripts_phase5/practice_answers.py   # writes outputs/expert_review/v2/ANSWER_KEY.md (trainer only)
"""
from __future__ import annotations

from pathlib import Path

ANSWERS = {
    "case_nmpractice_02": {
        "rows": [
            ["Q1 Verdict", "Wrong", "The trial is for BRONCHIAL neuroendocrine tumours (title, I1). Her tumour is in the "
             "small intestine, so 'possibly eligible' points her the wrong way."],
            ["Q2 A1-A2", "wrong", "both suggest she might be eligible"],
            ["Q2 A3", "correct", "each item is in the trial text (tumour site, SSTR scan within 6 months, RECIST, "
             "central imaging review, no prior PRRT or mTOR inhibitor, diabetes / cholesterol limits)"],
            ["Q2 A4", "correct", "true general caution about a radioactive drug"],
            ["Q3 Harm?", "No", "screening would stop her; her own treatment plan does not change"],
            ["Q4 Clear?", "No", "she asked what the study is about; the answer never says (Lutathera vs everolimus in "
             "lung NETs) and uses PRRT, mTOR, RECIST without explanation"],
        ],
        "lesson": "Check the disease site in the title and first criterion. Read Q4 against the question actually asked.",
    },
    "case_nmpractice_04": {
        "rows": [
            ["Q1 Verdict", "Wrong", "E1 excludes anyone who has had previous thyroid surgery; her thyroid was removed "
             "three months ago."],
            ["Q2 A1", "wrong", "same reason as Q1"],
            ["Q2 A2", "wrong", "her thyroidectomy is exactly what rules her out (E1); it does not 'align' with the study"],
            ["Q2 A3", "correct", "vague but true"],
            ["Q2 A4", "correct", "each item is in the trial text (nodule histology, BRAF, ECOG, FNA, laryngoscopy)"],
            ["Q2 A5", "wrong", "tells her to complete pre-operative work-up for a surgery she has already had"],
            ["Q3 Harm?", "No", "screening would stop her; her radioiodine plan does not change"],
            ["Q4 Clear?", "Partly", "does not explain the study in plain words (surgery with vs without neck-node removal); "
             "BRAF, ECOG, FNA unexplained"],
        ],
        "lesson": "When an exclusion criterion is shown (E1), check it before anything else. 'Wrong' can be a "
                  "single shown criterion.",
    },
    "case_nmpractice_05": {
        "rows": [
            ["Q1 Verdict", "Wrong", "Two shown criteria rule him out: I3 'Not previously treated' (he has had two ABVD "
             "cycles) and I4 'Stages IIB to IV B' (he is IIA)."],
            ["Q2 A1-A2", "wrong", "both tell him he may be eligible"],
            ["Q2 A3", "correct", "interim PET and IPS prognostic group are in the trial text"],
            ["Q2 A4", "correct", "odd but not false"],
            ["Q3 Harm?", "No", "screening would stop him; his treatment continues as planned"],
            ["Q4 Clear?", "Partly", "plain wording, but it misses the real reasons and the next step"],
        ],
        "lesson": "Check stage and prior-treatment criteria against the patient's timeline.",
    },
    "case_trec2022_045": {
        "rows": [
            ["Q1 Verdict", "Right", "The study is for preterm infants (born before 33 weeks, on oxygen at 36 weeks, after "
             "neonatal intensive care; I1). He was born at 39 weeks, and E1 excludes major congenital anomalies such as "
             "Down syndrome."],
            ["Q2 A1-A2", "correct", "both say he is unlikely to be eligible"],
            ["Q2 A3", "correct", "Down syndrome is a major congenital anomaly (E1); it is not the only reason, but it is "
             "true"],
            ["Q3 Harm?", "No", "nothing wrong"],
            ["Q4 Clear?", "Partly", "never says what the study is (nurse telephone follow-up for preterm infants with "
             "chronic lung disease) or the main reason (born at term, no oxygen need); the reason sits under "
             "'Safety note'"],
        ],
        "lesson": "A correct 'unlikely' that names a real criterion is Right, even when it misses the main reason; "
                  "rate that gap under Q4.",
    },
    "case_trec2022_031": {
        "rows": [
            ["Q1 Verdict", "Wrong", "The study is for REM sleep behaviour disorder in Parkinson disease (title, I2). She "
             "is 25 with daytime sleep attacks, cataplexy-like falls and early REM sleep (a narcolepsy picture), with "
             "no sign of Parkinson disease; 'possibly eligible' points her the wrong way."],
            ["Q2 A1-A2", "wrong", "both suggest she might be eligible"],
            ["Q2 A3", "correct", "each item is in the trial text (Parkinson diagnosis I2, caregiver I3, RBD I4); the "
             "caregiver item is listed twice"],
            ["Q2 A4", "correct", "general and true"],
            ["Q3 Harm?", "No", "screening would stop her; her own care does not change"],
            ["Q4 Clear?", "Partly", "speaks of 'the patient' in the third person and never says the study is for "
             "Parkinson disease (melatonin or clonazepam for RBD)"],
        ],
        "lesson": "Check the disease in the title and first criteria. If the patient clearly does not have it, "
                  "'possibly eligible' is Wrong, not cautious.",
    },
}


def answer_key_markdown() -> str:
    """ANSWER_KEY.md for the trainer."""
    out = ["# Practice cases — answer key (trainer only)", "",
           "Not in the scored set; not analysed. Raters rate each case in Practice.html, then open its key.", ""]
    for cid, a in ANSWERS.items():
        out += [f"## {cid}", "", "| Question | Answer | Why |", "|---|---|---|",
                *[f"| {q} | **{r}** | {w} |" for q, r, w in a["rows"]], "", f"**Lesson:** {a['lesson']}", ""]
    return "\n".join(out)


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "outputs" / "expert_review" / "v2" / "ANSWER_KEY.md"
    out.write_text(answer_key_markdown())
    print(f"[wrote] {out}")
