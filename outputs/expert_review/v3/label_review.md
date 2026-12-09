# v3 short labels: how they were made and checked

- **Source.** `_labels/worksheet.json` holds each case's patient text and the full eligibility text the AI was given.
  The AI answer is not in it, so labels cannot be tailored to the answer.
- **Writing.** Labels were drafted by Claude subagents, one file per case (`_labels/labels_<blind_id>.json`).
  Every criterion is labelled (topic `skip` only for headings such as "PART 1").
  Patient facts carry `src`, a verbatim span of the patient text.
- **Mechanical floor** (`review_cards.check_label`, run at build time; any failure blocks the build):
  - the label is at most 90 characters;
  - no number appears in the label that is not in its source;
  - no comparator appears in the label without one in the source;
  - criteria: negation parity (a "not / no / without / unless / except…" in one requires one in the other);
  - patient facts: a negation in the label must be in its source span.
  Final run: 0 problems on all 40 cases (860 labels).
- **Second model.** Codex (gpt-5.5) read all 860 label–source pairs for meaning drift.
  - It flagged 0 criteria labels.
  - It flagged 21 patient facts whose source span was too short to show every fact in the label. The facts were in
    the patient text, but outside the span. Each span was widened to the smallest run of whole sentences that covers
    the label.
  - The Codex re-read of those 21 hung, so Claude re-read them by hand. That led to three more fixes:
    - one span widened ("red and swollen");
    - one label narrowed to its own sentence;
    - one inference removed: "(inguinal hernia)" from "groin bulge … enlarges on cough". The hernia is the
      trial's condition, so the rater should judge it.
  - One more label carried an inference: "(postmenopausal)" from "periods stopped four years ago". It was removed
    for the same reason.
- **Checker fixes made during the pass.**
  - "didn't" was not caught as a negation.
  - "exclude" was wrongly counted as one, which pushed labels into awkward "Excluded: …" prefixes. Those prefixes
    were removed from items that already sit under an Exclusion heading.
- **Known limits.** Bundled registry items are shortened and end with "…"; the exact words are one click away.
  Some registry lists put inclusion-type items under the exclusion heading, or split one sentence across two items.
  Labels follow the registry as written and do not repair it.
