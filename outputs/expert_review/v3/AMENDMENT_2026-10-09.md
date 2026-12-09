# Expert review — amendment 1 to the analysis plan (2026-10-09)

`v2/ANALYSIS_PLAN.md` is unchanged. This file records what changed after the first rater finished cases 1-10, why, and
what stays fixed. It was written before any rating of cases 11-40 in their new form. The git commit that adds it
is its timestamp.

## Why
Rater 1 rated cases 1-10 and reported:
1. Only two or three verdict types appeared.
2. Some shown trials had nothing to do with the patient (e.g. a newborn shown an IVF trial).
3. Criteria were long registry text, and only 5 inclusion + 5 exclusion criteria were shown.
4. AI statements cited criteria that were not on the card (the AI saw the full criteria).
5. Wrong verdicts, e.g. a 17-year-old called "possibly eligible" for an adults-only trial.
6. Patient facts, criteria and statements were hard to match.

## What changed
| | v2 | v3 |
|---|---|---|
| Cases 1-10 | as rated | same cases, trials, AI statements (identical text, count, order), new compact layout |
| Cases 11-30 | 20 general cases | re-drawn with one new hard rule: patient and trial concern the same condition (TREC-2021 qrel 1/2, or a text screen of the patient and trial only, `relevance_screen.csv`). Same seed, same uniqueness rules, accept regime first, remaining stratum quotas kept, verdict coverage added (`selection_report.md`) |
| Cases 31-40 | NM oracle cases | same cases (pre-registered, `outputs/nucmed_v2/PREREG.md`), new layout, AI statements identical to v2 |
| Patient column | verbatim sentence chunks | 3-8 short key facts, each linked to its exact words in the patient text (one click) |
| Trial column | 5 + 5 selected criteria, verbatim | **all** criteria as short labels, each with its exact registry words one click away, grouped under the same topic headings as the patient facts |
| AI answer | sentences merged to ≤ 7 bullets | Any generation already in v2 (1-10, 31-40, and orders 13, 17, 20, 28, 29, 30): v2 statements, identical. The other 14 re-drawn cases: one model sentence per bullet, one "still to check" item per bullet. Verbatim; asserted in code |
| Questions Q1-Q4, CSV columns | — | unchanged |
| LLM judges | v2 page | 26 cases with v2-identical statements reuse the v2 judge rows. Those judges saw the same patient text, the same complete trial text (the prompt's "all trial text the AI saw" block) and the same statements; only the summary presentation differs. The other 14 are judged once on the v3 page (`judge_expert_instrument.py --v3`, $1 cap). Judge agreement is reported overall and by stratum (reused / new) |

Labels were written from the patient or criterion text alone, never the AI answer. A script (`review_cards.check_label`)
blocks any label that adds a number, a comparator or a negation that is missing from its source, or drops a negation the
source has. A second model read every label against its source (`label_review.md`). Four verification agents then
audited all 40 cards (`audit_report.md`). This led to 11 label fixes, plus registry order for criteria lists that
contain stem lines ("… any of the following:"). No AI output was touched.

## What did not change
- No AI output was edited. Wrong verdicts (e.g. case 1) are kept; Q1 "wrong" is how raters record them.
  `hard_conflicts.md` lists every hard age/sex conflict as internal QC. It is not shown to raters.
- Primary and secondary endpoints, statistics, missing-data rules, blinding.

## Known consequences, reported in the paper
- **Layout difference on 1-10.** Rater 1 rated cases 1-10 on the v2 layout; later raters see v3. The statements are
  identical, so marks are comparable, but rater–rater agreement on 1-10 is reported separately from 11-40 as a
  sensitivity analysis.
- **Case set.** Cases 11-30 differ from the v2 set. The v2 set was never rated beyond case 10, so no rating was discarded.
- **Strata.** One consensus-flagged case fewer than planned (2 of 3) and no cannot_determine verdict, because no
  related, unused candidate exists. Shortfalls are not padded.
- **Patient–trial fit of 1-10.** Kept as rated. By qrel or text screen, 7 of 10 are related, 3 are not (cases 2, 5, 6),
  reported in `selection_report.md`.

## Judge run log
- 2026-10-10, GPT-4o (`gpt-4o-2024-11-20`): 14 new cases judged on the v3 page, $0.127. With the 26 reused rows,
  all 40 are complete.
- 2026-10-10, Sonnet 4.5 (`claude-sonnet-4-5-20250929`, Anthropic API): 14 new cases judged on the v3 page,
  $0.185. With the 26 reused rows, all 40 are complete. Two earlier attempts were not billed: a key without
  access to this model (404), and the OpenRouter route (no account credit).
- Total judge spend for v3: $0.312. On the 14 new cases the two judges gave the same verdict 14 of 14 times.

## Interpretation of the judge-validation benchmark (2026-10-21)
Following the supervisor's IRB review: with 40 cases and statements nested within cases, the kappa confidence
intervals may be wide. The judge-vs-consensus agreement is therefore reported as an exploratory pilot estimate. The
pre-declared benchmark (kappa ≥ 0.6 with a lower 95% bound ≥ 0.4, `v2/ANALYSIS_PLAN.md`) is shown as a descriptive
reference point, not as a categorical "validated" claim. No test, endpoint or statistic changes. The IRB protocol
(REVISED v4, Appendix D) uses the same wording.
