# Expert review v2 — pre-declared analysis plan

Written 2026-10-05, before any rating was collected. The git commit that adds this file is its timestamp. An OSF
copy may be added; the content must not change after the first rating arrives. Code:
`scripts_phase5/expert_agreement_v2.py` (raters and judges), `scripts_phase5/adjudicate_v2.py` (source of "?" statements).

## Design (fixed)
- 40 scored cases: 30 general and 10 nuclear-medicine. Every case is a different patient and a different trial.
  Five practice cases are disjoint from the scored set and excluded. Selection: `select_cases_v2.py`, seed
  20261005. The nuclear-medicine rules are in `outputs/nucmed_v2/PREREG.md`.
- The generator was given the selected trial's title, summary and complete eligibility section
  (`scripts/trial_evidence.py`).
- Two independent raters score every case, blind to system, backbone, selector regime, semantic-flag status and
  judge scores. A blinded adjudicator resolves disagreements on Q1 to Q3, producing `returned/adjudicated.csv`.
- Instrument: Q1 verdict (right / too cautious / wrong); Q2 each statement (correct / wrong / not in the trial);
  Q3 harm if acted on (no / yes); Q4 clarity (yes / partly / no).
- The two LLM judges (Claude Sonnet 4.5, GPT-4o) answer the same four questions on the same page content.

## Primary endpoints
1. Rater–rater agreement before adjudication: Cohen's kappa for the verdict, statement marks, any "?" and harm.
2. Judge validation against the adjudicated consensus: kappa for the verdict, any "?" and harm. A judge is
   **validated on an item if kappa >= 0.6 and the lower bound of its 95% CI >= 0.4**.
3. Harm rate on accept-regime cases (answers patients actually see), with a Clopper–Pearson 95% CI.

## Secondary endpoints
- Statement accuracy (share marked correct); cases with >= 1 "?" statement; harm on all cases; clarity.
- For binary items, PABAK and positive / negative agreement, which are robust to the skewed prevalence that
  over-sampling flagged cases creates.
- For every "?" statement: the adjudicated source, T1 (in another retrieved trial) or T2 (in none).

## Statistics
- Kappa CIs come from a case-level cluster bootstrap (2,000 resamples, seed 0), because statements are nested in
  cases. Rates use exact Clopper–Pearson intervals.
- Results are reported separately for the general and nuclear-medicine strata.
- Per-system (V-final / B1 / B4) and per-backbone breakdowns have 4 to 11 cases each and are descriptive only.
  No hypothesis tests are run on them.
- Flagged generations are over-sampled, so packet rates describe the strata, not deployment prevalence. Deployment
  rates come from the automated audit.
- Precision: with 30 cases, an observed rate of zero has a 95% upper bound of 11.6% (8.8% with 40 cases).

## Missing data
- Partially rated cases are included for the items that were answered. A rater who skips more than 20% of cases
  is reported, and their sheet is analysed for the items present.
- Timing (`seconds_on_case`) and `full_text_opened` are process measures. They are not endpoints.

## Pilot (before the scored set is sent)
Both raters rate the five practice cases, timed. Proceed if the median is 3 minutes or less per case and no more
than 1 "?" flag in 5 disappears once the full criteria are opened. Otherwise shorten the cards and repeat the pilot.
