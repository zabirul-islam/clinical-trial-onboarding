# Nuclear-medicine / imaging stratum — pre-declared design (2026-10-01, before dossier selection)

Purpose: give the two imaging-specialist raters (nuclear medicine; neuroradiology) cases in their own
field (Pucar, Jul 20 / Aug 14). Separate stratum; the frozen 45-case design is unchanged and NM results
are reported separately.

- Cases: `processed/onboarding_eval_cases_nucmed.json`, 10 synthetic cases, two vignettes
  (A: biochemically recurrent prostate cancer after prostatectomy -> PSMA PET, anchored on NCT03739684;
  B: mild cognitive impairment -> amyloid PET), five question types each. No PHI.
- Pipeline: frozen retrieval + selector (rho>=1.35, tau>=0.28, mu>=-4.5, kappa<=2, generic flag),
  top-docs 20, top-passages 8, 6 passages/trial, greedy, 340 new tokens. Run with --no-gate so every case
  has a generation; the gate regime (accept/abstain) is recorded from the selector cache and shown in
  the analysis, as for the abstain-regime analysis in the paper.
- Backbones: Qwen-2.5-7B, Qwen-2.5-3B (DGX), GPT-4o and Claude Sonnet 4.5 (frontier arm, same evidence).
- LLM judges: dual-judge rubric (Sonnet 4.5 + GPT-4o) and dual-judge semantic-leak judge, same prompts.
- Calibration (training only, excluded): case_nucmed_03 -> CAL-7, case_nucmed_10 -> CAL-8, rendered from
  Qwen-2.5-7B.
- Scored NM dossiers (8): cases 01,02,04,05,06,07,08,09; backbone fixed by case number, not by output:
  odd -> Qwen-2.5-7B (primary open-weight deployment backbone), even -> GPT-4o (frontier arm).
- Disclosure: the generation script's per-backbone summary line (parse-ok / commit rates) was visible
  in the run log before this file was written; no individual generation had been read.
