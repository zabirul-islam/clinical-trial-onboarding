# Rater Training Session — agenda + calibration plan

**Format:** two short **recorded** Teams sessions per rater, held separately for Dr. Pucar and Dr. Whitlow.
Goal: everyone rates the same way before formal scoring.

| Session | Deck | What happens |
|---|---|---|
| 1 — presentation (Dr. Pucar: Mon 10/5, after 3 PM) | `Presentation.pdf` (29 slides, ~30–35 min; backup slides only if asked) | Part 1 the project → Part 2 how to rate, with the worked example and CAL-7 live in `Practice.html` → Part 3 next steps → his questions |
| 2 — rating (Dr. Pucar: Wed 10/7) | `Presentation.pdf` Part 2, recap only | agenda items 3–5 below: he rates practice cases with you, agree the anchors, first real cases |

**Materials to have open:** the deck, `Practice.html`, `Review.html`, `SCORING_GUIDE.pdf`, this page.
Background for you: `0_Study-Guide/STUDY_GUIDE.pdf` and `CHEAT_SHEET.pdf`.

---

## Agenda

1. **Field + project overview (5 min).** Why cross-trial conflation matters; what the system does;
   coordinator-in-the-loop deployment. *(Presentation Part 1, session 1.)*
2. **Interface demo (5 min).** Open `Review.html`; show the **4 panes** (patient · trial · response ·
   rating), the **Inclusion/Exclusion bullets**, and the **Good / In-between / Poor** controls.
3. **Walk the calibration cases (15–25 min)** in `meeting/calibration/Practice.html` (same layout as Review.html, not scored). Start with the worked example, **CAL-7** (neuroendocrine tumour, Lu-177 DOTATATE + olaparib; deck slides “Worked example”), then the others. Each rater scores the case *silently first*, then we
   reveal and discuss — this surfaces where anchors differ.
4. **Set the anchors (5–10 min).** Agree on the four recurring judgment calls (below).
5. **Q&A + logistics (5 min).** Specialty assignments, timeline, how to return scores.

---

## Calibration cases (excluded from the analysis)

Eight cases, **disjoint from the scored set** (no shared patient story or trial), spanning specialties and behaviours. Used only to
calibrate — none of these scores enter the results.

| # | case_id | Area | What it teaches |
|---|---|---|---|
| CAL-1 | `case_trec2021_025` | Oncology | the In-between anchor: re-asks facts given, invented reason |
| CAL-2 | `case_paraphrase_006` | Metabolic / endocrine | a Good answer; check the trial text before flagging (an AI judge flagged it wrongly) |
| CAL-3 | `case_04` | Musculoskeletal / bone | too optimistic: Right call = Poor |
| CAL-4 | `case_13` | Other | no eligibility text shown; invented patient facts |
| CAL-5 | `case_trec2021_001` | Oncology | rejected (cut-off) output, scored like any other |
| CAL-6 | `case_trec2022_048` | Other | numbers vs thresholds: FVIII 40% vs <=2% |
| CAL-7 | `case_nmpractice_01` | Nuclear medicine | **worked example**: Lu-177 DOTATATE + olaparib; unsupported time-window claim |
| CAL-8 | `case_nmpractice_03` | Nuclear medicine | I-131 + lithium; age-boundary judgement (exactly 45) |

Every practice case shares **no patient story and no trial** with the 53 scored cases (checked automatically by
`build_calibration_dossiers.py`). Full step-by-step answers: `ANSWER_KEY.md` and the answer key under each case
in `Practice.html`.

> Dossiers: `meeting/calibration/dossiers/CAL-1..8.md`; trainer notes in `ANSWER_KEY.md`.
> The presentation (Part 2) walks CAL-7; the full technical deck's appendix also walks CAL-2, CAL-1, CAL-3 and CAL-5 (none is in the scored set).

---

## The four anchors to settle live (from the Scoring Guide)

1. **Good vs In-between vs Poor.** Good = no clinically meaningful problem; In-between = a minor or
   arguable issue; Poor = a clinically meaningful failure. Score each dimension by its **worst**
   clinically-relevant issue (any major safety error ⇒ Poor).
2. **Scope of each question.** *Medically accurate?* → the patient-facing answer. *Supported by the
   shown trial?* → **all** factual elements of the response.
3. **One trial shown.** Raters flag any trial-specific detail (criterion / procedure / dose / schedule /
   drug / sponsor) the shown trial does not support; generic statements → no. Raters do **not** decide
   where it came from: for every flag, the adjudicator is shown the other retrieved trials and records
   borrowed (T1) vs invented (T2).
4. **Parse-fail / raw-output cases.** Score the shown raw text as usual, and note it never reached a
   patient (the deployed system suppresses it to a fallback).

---

## After the session

- **Decide staffing (open item).** Every scored case needs **2 independent raters** and a **3rd
  adjudicator**. With two clinicians only, both rate all 53 cases (≈4.5–9 h each at 5–10 min/case).
  With one or two more raters (e.g. a coordinator or fellow), each case goes to 2 of them (≈2.5–4.5 h
  each). Name the adjudicator.
- Raters open `Review.html`, score, click **Download my scores**, and email the file back.
- Return files are analysed by `scripts_phase5/expert_agreement.py` (expert leak rate + CI,
  expert–expert reliability, and expert-vs-LLM-judge agreement with the 1–5→1–3 mapping).
