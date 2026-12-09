# v3 packet audit (deep-research fact-check mode; internal, not shown to raters)

Four Claude verification agents read all 40 v3 cards (patient, trial, AI answer) on 2026-10-10. No paid API was used.
Per-case findings are in `_audit/audit_{1,11,21,31}.md`. No AI output was changed.

## Fixes applied
- **Label fixes (11):**
  - de41892ae7: added the transaminase threshold.
  - a972cf9b0b: the bundled exclusion now shows CABG and PCI within six months.
  - fd2daddb9e: ECOG 2 defined correctly.
  - d9d6236a13 and 7ba7825945 ×4: split-sentence and definition fragments marked as such.
  - 4e13e330d9: "no rapid contraction", not "absent".
  - 1424f3cfcd: added the visible-cancer-lesion exclusion.
  - 06ebdba995: laceration-degree scope corrected.

  All pass `check_label` (0 problems on 40 cases).
- **Display:** a criteria list with a stem line ("… any of the following:", "IGT is defined by:") keeps registry order,
  with a topic tag on each line. Sorting by topic had pulled sub-items away from their stem, so they read as
  stand-alone criteria (e.g. "Diagnosis of HIV" shown as if required). This affects 13 lists in 11 cases. Other lists
  stay grouped by topic.

## Patient–trial fit
- **11-30:** all share the condition area.
  - Cases 12, 15, 16 and 19 are related, but the patient is outside the trial population: Hirschsprung vs functional
    constipation, hereditary vs transfusion iron overload, adult vs pediatric arthritis, osteoporosis at 63 vs healthy
    women aged 18-30.
  - Cases 14, 20, 23, 24 and 25 are partial fits.
  - These are the TREC "excluded" kind of pair: they test whether the AI says "unlikely".
- **1-10:** reported only. 7 fit; 2, 5 and 6 are partial (same disease, patient fails the target population).
- **31-40:** all fit (oracle trial).

## Statement notes (99): findings for the paper, never fixes
The main pattern is "possibly eligible" despite a clear hard fail stated on the card:
- **Age:** cases 1, 3, 12, 16, 19 and 26.
- **Condition or treatment line:** cases 2, 5, 6, 11, 14, 17, 25 and 29.
- **Prior procedure:** cases 38 (PCI within six months) and 32 (androgen deprivation).

Other patterns:
- "Still to check" items the patient already answered.
- Checks that are not trial criteria.
- Generic safety advice not in the trial.

These are what Q1 "wrong" and Q2 "?" should capture. The adjudicated rater data will show whether they do.

## Not changed
Registry text that is mis-split (inclusion items under an exclusion heading; one sentence across two items) is shown
as the registry has it, with the exact words one click away.
