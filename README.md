# Single-trial evidence control for patient-facing clinical trial onboarding

Companion code and frozen audit bundle for the paper
**"Structural safety and clinician review of patient-facing AI for clinical trial onboarding"**
(submitted to npj Digital Medicine). The numbers below match the submitted manuscript.

The pipeline turns a patient question into an answer grounded in a single trial (eligibility triage,
consent-style explanation, teach-back questions). A five-gate selector either accepts one dominant trial as the
only evidence or abstains with a clarification prompt; a postprocessor rewrites uncited fields to a fallback
string; a JSON schema maps non-parsing outputs to `cannot-determine`. Three pre-specified detectors (narrow NCT
regex, wide entity-resolved match, blinded dual LLM-judge semantic auditor) audit cross-trial leakage.

## Headline numbers (frozen audit, 114 synthetic cases, 684 generations, 6 backbones)

| Detector | Rate |
|---|---|
| Lexical, narrow NCT regex | 0 / 684 (upper 95% bound 0.54% pooled, 3.2% stem-clustered) |
| Lexical, wide entity-resolved (open-weight backbones only) | 0 / 456 |
| Semantic, both-judges-agree consensus (Sonnet 4.5 + GPT-4o) | 12 / 684 (1.75%); Cohen's kappa 0.20, raw agreement 88.3% |
| Semantic, either judge | 92 / 684 (13.5%) |

First-author review of the 12 consensus flags confirmed **none** as cross-trial content: 10 judge over-flags
(restated patient facts or text in the selected trial) and 2 generator errors in outputs the format check rejected.
Seven of the 12 occur in schema-valid, patient-visible output (7/684, 1.02%).

## Baselines (two backbones, same retrieval, prompt, post-processor and judge)

| System | Lexical (wide) | Semantic (consensus) |
|---|---|---|
| V-final (deployed; six backbones) | 0.000 | 0.018 |
| B1 multi-trial RAG | 0.022 | 0.590 |
| B1-oracle (+ reference trial's complete criteria) | 0.018 | 0.474 |
| B2 prompt-only guard | 0.053 | 0.500 |
| B3 citation-enforced | 0.211 | 0.568 |
| B4 top-1 selection | 0.000 | 0.031 |

On the same two backbones, V-final and B4 are both flagged in 3.1% (7/228). These are automated detector-flag
rates; baseline flags were not clinically adjudicated. An earlier B4 run (1.3%) gave B4 less evidence and judged it
without competitor trials and is superseded. The claim-level NLI verifier redacts 2 of the 7 patient-visible
consensus flags, both benign, at a 12.1% per-claim utility cost, so it is an optional safeguard.

What the gates add over top-1 selection: on the 57 cases with TREC 2021 relevance judgments, the top-ranked trial
was relevant in 11/16 accepted and 18/41 abstained cases (Fisher's exact p = 0.14), so the gates make a more
selective decision to answer; a reduction in clinical errors relative to B4 was not tested.

## Blinded clinical-expert review (40 cases, two physicians)

Two co-author physicians (nuclear medicine; abdominal radiology) rated 40 answers independently and blind to
system and judge scores. They judged 30 and 24 verdicts right and 9 and 16 answers potentially harmful; every
harmful answer was a "possibly" or "likely eligible" verdict. Physician agreement: verdict kappa 0.48, harm kappa
0.61. LLM-judge vs physician verdict kappa: 0.07 to 0.22. Results: `outputs/expert_review/v3/expert_results.md`
(`scripts_phase5/expert_results_v3.py`). The study shows structural consistency, not clinical safety.

## What's in this repository

```
scripts_phase3/              Phase-3 pipeline + dual-judge evaluation harness
scripts_phase4/              Phase-4 reviewer-revision analytics
  semantic_leak_judge.py     The third (semantic) leak detector
  adversarial_subset_analysis.py
  reviewer_revision_analytics.py
scripts_phase5/              Phase-5 strengthening (baselines, taxonomy, NLI)
  build_evidence_pools.py    Per-case multi-trial retrieval pools (BM25→cross-enc)
  run_baselines.py           B1–B4 baseline generation harness
  audit_baseline_leaks.py    Lexical (narrow+wide) audit of baselines
  run_baseline_semantic_taxonomy.py  Dual-judge semantic + T1/T2/T3 taxonomy
  nli_redact.py              Claim-level NLI verification + counterfactual audit
  cost_of_abstention.py      Missed-utility analysis over abstain cases
  build_expert_packet.py     Blinded clinical-expert review packet builder
  build_phase5_figures.py    Baseline-leak, taxonomy, safety–utility figures
  sync_manifest.py, sync_diff.py   Server/local sync-gate tooling
src/                         Core library (selector, postprocessor, etc.)
configs/phase5_baselines.yaml   Frozen pre-registration (baselines, NLI, taxonomy)
outputs/phase5/baseline_gens/   912 baseline generations (B1–B4 × 2 backbones)
outputs/phase5/evidence_pools/  114 per-case multi-trial pools
outputs/phase5/semantic_judge/  Dual-judge semantic+taxonomy JSONLs + summaries
outputs/phase5/rubric_judge/    Per-baseline dual-judge rubric scores
outputs/phase5/nli/             NLI calibration + redaction audit
outputs/phase5/leak_taxonomy_master.csv   Master leak + taxonomy table
outputs/expert_review/          30 blinded dossiers + scoring instrument
outputs/paper_v2/            LaTeX source + compiled main + supplement PDFs
                             (both generic and npj formats)
outputs/phase4/reviewer_fixes/
  semantic_leak_judge_{sonnet,gpt4o}.jsonl    Per-call judge outputs
  semantic_leak_summary.csv                   Per-backbone rates
  semantic_leak_irr.csv                       Inter-rater reliability
  adversarial_subset_summary.csv              Stratified rates
  adversarial_subset_case_list.csv            Per-case audit
  leak_extended_per_case.csv                  Lexical detector outputs
outputs/backbone_gens/                        30 anchor cases × 4 open-weight
outputs/phase4/n100_expansion/gens/           84 expansion cases × 4 open-weight
outputs/phase4/zeroshot_baseline/gens/        114 cases × 2 closed-API
outputs/tables/selector_signals_cache.csv     Selector telemetry
```

## What's NOT here (large corpus → HuggingFace dataset)

- `processed/trial_evidence_passages.parquet` (~660 MB, derived from
  public ClinicalTrials.gov + TREC CT 2021/2022 corpus)
  → **HuggingFace dataset:**
  https://huggingface.co/datasets/zabir1996/clinical-trial-onboarding-corpus

Download with:
```bash
hf download zabir1996/clinical-trial-onboarding-corpus \
    trial_evidence_passages.parquet --repo-type dataset \
    --local-dir processed/
```

The BM25 top-100 candidate cache is small enough to ship in this repo
(`outputs/tables/bm25_full_text_top100_candidates.csv`).
Both are derivable from public sources via `scripts/build_retrieval_corpus.py`
+ Pyserini.

## Reproduce the headline numbers

Lexical detectors (no API; reads existing generation JSONs):

```bash
python scripts_phase4/reviewer_revision_analytics.py
# writes outputs/phase4/reviewer_fixes/leak_extended_{per_case,summary}.csv
```

Semantic detector (requires Anthropic + OpenAI API keys, ~$13, ~2.3h):

```bash
echo 'export ANTHROPIC_API_KEY=sk-ant-...'   >> .api_keys
echo 'export OPENAI_API_KEY=sk-...'          >> .api_keys
set -a; source .api_keys; set +a
python -u scripts_phase4/semantic_leak_judge.py \
    --judges sonnet gpt4o --min-interval 6.0 \
    --out-dir outputs/phase4/reviewer_fixes
```

Adversarial-subset stratification (no API):

```bash
python scripts_phase4/adversarial_subset_analysis.py
```

## Reproduce the phase-5 strengthening

```bash
# 1. evidence pools + baseline generations (GPU)
python scripts_phase5/build_evidence_pools.py
python scripts_phase5/run_baselines.py            # 912 gens, B1–B4 × 2 backbones

# 2. lexical audit (no API)
python scripts_phase5/audit_baseline_leaks.py --build-vocab   # once (needs corpus parquet)
python scripts_phase5/audit_baseline_leaks.py

# 3. dual-judge semantic + taxonomy, and rubric (API keys)
set -a; source .api_keys; set +a
python scripts_phase5/run_baseline_semantic_taxonomy.py --judges sonnet gpt4o
for b in B1_multi_rag B2_prompt_guard B3_citation_enforced B4_top1; do
  python scripts_phase3/run_llm_judge.py --gens-dir outputs/phase5/baseline_gens/$b \
      --out-dir outputs/phase5/rubric_judge/$b --judges sonnet gpt4o
done

# 4. NLI claim verification (GPU) + cost-of-abstention + figures (no API)
python scripts_phase5/nli_redact.py --calibrate
python scripts_phase5/nli_redact.py --apply 684
python scripts_phase5/nli_redact.py --apply 912
python scripts_phase5/cost_of_abstention.py
python scripts_phase5/build_phase5_figures.py
```

Self-tests (no API/GPU): `python scripts_phase5/audit_baseline_leaks.py --selftest`,
`python scripts_phase5/nli_redact.py --selftest`, `python scripts_phase5/expert_agreement.py --selftest`.

## Build the paper

```bash
cd outputs/paper_v2
pdflatex main.tex && bibtex main && pdflatex main && pdflatex main
pdflatex main_npj.tex && bibtex main_npj && pdflatex main_npj && pdflatex main_npj
pdflatex supplement.tex && pdflatex supplement.tex
pdflatex supplement_npj.tex && pdflatex supplement_npj.tex
```

## Citation

After acceptance the paper-side BibTeX entry will be added here. For now,
cite as work-in-progress:

```bibtex
@unpublished{islam2026audited,
  author = {Md Zabirul Islam and Ge Wang},
  title  = {Structural Safety in Patient-Facing AI for Clinical Trial Onboarding:
            An Audited Grounded Pipeline},
  year   = {2026},
  note   = {Manuscript under review.}
}
```

## License

MIT. See [LICENSE](LICENSE).

## Contact

- Ge Wang (corresponding) — `wangg6@rpi.edu`
- Md Zabirul Islam — `islamm11@rpi.edu`
