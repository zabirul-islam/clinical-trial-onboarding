# Nuclear-medicine / imaging stratum v2 — pre-declared design (2026-10-05, before any generation)

Why v2: the v1 stratum (outputs/nucmed/) used two patients asked four ways, so raters saw the same patient
repeatedly. v1 files are kept for provenance and are not shown to raters.

- Cases: `data/processed/onboarding_eval_cases_nucmed_v2.json`, 12 synthetic first-person vignettes
  (`case_nmv2_01`–`12`). Every case is a different patient and anchored on a different real ClinicalTrials.gov
  record present in the retrieval corpus (`gold_nct`): PSMA PET recurrence, PSMA PET staging, Lu-177 PSMA-617,
  amyloid PET (Down syndrome), tau PET, FES PET, PET-adapted DLBCL therapy, DaTSCAN, flurpiridaz cardiac PET,
  Y-90 radioembolization; reserves: radium-223, FACBC brain-tumour PET. No PHI.
  Topics, patients and trials are disjoint from the three NM practice vignettes (NET / Lu-DOTATATE, thyroid
  cancer, Hodgkin lymphoma). Question types are mixed (eligibility, explanation, participation, risk, consent).
- Pipeline: unchanged frozen retrieval + selector, run with `--no-gate` as in v1 (top-docs 20, top-passages 8,
  6 passages/trial, greedy, 340 new tokens). Gate regime recorded from the selector cache.
- Backbones generated: Qwen-2.5-7B, Qwen-2.5-3B (DGX), GPT-4o and Claude Sonnet 4.5 (same evidence).
- Scored backbone, fixed by case number before generation (`scored_backbones.json`): odd -> Qwen-2.5-7B,
  even -> GPT-4o.
- Scored set = the first 10 cases, in case-number order, that pass the packet rules (output passes the format
  check; selected trial and patient not already used in the packet). A case that fails is replaced by the next
  reserve (11, then 12). The backbone is never switched to rescue a case.
- No generation has been run or read when this file was written.

## Addendum (2026-10-06) — retrieval bypassed for the scored NM stratum
Decided after seeing the retrieval results and before reading any generation made with it. BM25 placed the intended
trial in the candidate pool for 1 of 12 vignettes; 7 of 12 retrieved the same off-topic trial (NCT03985540). The NM
stratum is therefore regenerated with the intended trial given as the single trial (`outputs/nucmed_v2_oracle/`,
`selected_doc := gold_nct`), with the same evidence builder, prompt, decoding and backbone rule. This tests the
generator on real nuclear-medicine trials. It is labelled "retrieval bypassed" and reported separately. Retrieval
itself is examined in `scripts_phase5/retrieval_voice_experiment.py`.
Evidence note: all generations (main audit and NM) now use the complete-eligibility evidence builder
(`scripts/trial_evidence.py`: title, summary, all eligibility, then descriptions to 16k characters), which replaced
the "6 passages/trial" setting above for every run on 2026-10-05.
