# Structural safety and clinician review of patient-facing AI for clinical trial onboarding

Code, frozen audit bundle and de-identified clinical ratings for the paper of the same title,
submitted to *npj Digital Medicine*.

**Authors:** Md Zabirul Islam¹, Darko Pucar³\*, Taro Muso⁵, Christopher Whitlow⁴, Chi Liu⁴, Ge Wang²\*
¹ Department of Computer Science and ² Department of Biomedical Engineering, Rensselaer Polytechnic Institute;
³ Radiology and Imaging Sciences, Clinical Center, National Institutes of Health;
⁴ Department of Radiology and Biomedical Imaging, Yale School of Medicine;
⁵ Department of Radiology, University of Washington. \*Co-corresponding authors.

| | |
|---|---|
| Manuscript | [`outputs/paper_v2/main_npj.pdf`](outputs/paper_v2/main_npj.pdf) · Supplement [`supplement_npj.pdf`](outputs/paper_v2/supplement_npj.pdf) |
| Corpus | [Hugging Face: `zabir1996/clinical-trial-onboarding-corpus`](https://huggingface.co/datasets/zabir1996/clinical-trial-onboarding-corpus) |
| License | Code MIT ([LICENSE](LICENSE)); corpus CC BY 4.0 |
| Cite | [CITATION.cff](CITATION.cff) |

## What the study does

A patient-facing assistant that answers questions about clinical trials can merge criteria, procedures or
schedules from different trials into one answer. The pipeline here passes the generator the text of **one**
trial: a five-gate selector either accepts a single dominant trial as the only evidence or asks the patient to
clarify. We audited 684 generations from six model families on 114 synthetic cases, compared four
evidence-control baselines on the same pool, and had two blinded physicians rate 40 answers.

## Main results (as reported in the manuscript)

| Measure | Result |
|---|---|
| Lexical cross-trial leakage, narrow NCT detector | 0 / 684 (upper 95% bound 0.54% if generations were independent; 4.3% counting each of 83 patient stories once) |
| Lexical leakage, wide detector (same implementation as baselines) | 3 / 684, all one case repeating the patient's own word; 0 / 192 in the accept regime |
| Semantic flags, both LLM judges agree (deployed-pipeline judge protocol B) | 12 / 684 (1.75%); none confirmed as cross-trial content on author review |
| Multi-trial retrieval, prompt-only guard, citation enforcement (judge protocol A) | flagged in 50.0–59.0% of generations |
| Top-1 single-trial selection (judge protocol A) | flagged in 13.6% (31/228); paired differences 36–45 points, story-clustered 95% intervals above 24 |
| Top-1 selection and deployed pipeline (judge protocol B) | both flagged in 3.1% (7/228, 7/226; Qwen-2.5-3B and Qwen-2.5-7B) |
| Two blinded physicians, 40 answers | 30 and 24 verdicts right; 9 and 16 potentially harmful, all "possibly" or "likely eligible" verdicts |
| Physician–physician agreement | verdict κ 0.48, harm κ 0.61 |
| LLM judge vs. physician, verdict κ | 0.07–0.22 |

Semantic rates are automated detector flags, not adjudicated clinical errors, and their absolute level depends on
the judge prompt (protocols A and B, Supplementary Information §2.6); only within-protocol contrasts are controlled.
The study shows evidence isolation and fewer automated flags, not clinical safety: the physicians found
over-inclusive eligibility verdicts inside single-trial answers.

## Repository map

```
outputs/paper_v2/            Manuscript and supplement (LaTeX, PDF, figures, bibliography)
src/                         Core pipeline modules
scripts/                     Retrieval corpus, BM25/dense retrieval, selector, generation modules, figure style
scripts_phase3/              Generation harness and dual LLM-judge rubric evaluation
scripts_phase4/              Six-backbone audit, semantic leak judge, per-gate ablation, adversarial subset,
                             backbone and area analyses, schematic figures (schematics/*.html)
scripts_phase5/              Evidence pools, baselines B1–B4, lexical and semantic baseline audits,
                             failure taxonomy, NLI verifier, cost of abstention, evidence ablation,
                             clinical-expert review (packet builder, QC, two-rater analysis, figure)
configs/phase5_baselines.yaml  Frozen pre-registration of the baselines, NLI threshold grid and taxonomy
outputs/                     Frozen audit bundle (generations, judge outputs, summaries) — see below
```

### Frozen audit bundle (`outputs/`)

| Folder | Contents |
|---|---|
| `backbone_gens/`, `phase4/n100_expansion/`, `phase4/zeroshot_baseline/`, `fix_v3_*`, `backbone_fix3/` | Generations for the 684 primary (case, backbone) pairs, final evidence build |
| `phase4/reviewer_fixes/` | Semantic leak judge outputs, consensus review of the 12 flags, adversarial subset |
| `phase4/n114_aggregate/` | Per-case and per-backbone aggregates for the 114-case pool |
| `phase5/` | Evidence pools, 1,140 baseline generations, semantic and rubric judges, NLI, taxonomy, cost of abstention, evidence ablation |
| `_archive_evidence_v1/`, `_archive_evidence_v2/` | Earlier evidence builds, kept for the evidence ablation (Supplementary Table S16) |
| `eval_runs*/` | 15-case qualitative ablation (V1 / V2 / V-final) |
| `nucmed*/` | Nuclear-medicine vignettes (pre-registration and generations) |
| `tables/` | Selector signal cache, retrieval tables, BM25 top-100 candidates |
| `expert_review/v2/ANALYSIS_PLAN.md`, `v3/AMENDMENT_2026-10-09.md` | Pre-declared analysis plan and its dated amendment |
| `expert_review/v3/` | Review cards, labels and audits, blind key, LLM-judge ratings, **de-identified physician ratings** (`ratings_public/physician{1,2}.csv`), results (`expert_results.md`) |

**Clinical ratings.** Physician ratings are released de-identified (Physician 1, Physician 2) and without
free-text comments. All patient cases are synthetic; no patient data were collected.

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
hf download zabir1996/clinical-trial-onboarding-corpus trial_evidence_passages.parquet \
    --repo-type dataset --local-dir processed/          # only for retrieval and lexical vocabularies
```

Steps that need no GPU and no API key (they read the frozen bundle):

| Paper item | Command |
|---|---|
| Table 5, Fig. 5, Supplementary Tables S19–S20 (clinical review) | `python scripts_phase5/expert_results_v3.py` · `python scripts_phase5/fig_expert_two_raters.py` |
| Cost of abstention and top-1 relevance by regime (Results) | `python scripts_phase5/cost_of_abstention.py` |
| Baseline lexical audit (Table 1, lexical column) | `python scripts_phase5/audit_baseline_leaks.py` |
| Dec-2026 revision re-analysis: matched wide detector, bounds, pool composition, self-preference, NLI on baselines | `python scripts_phase5/revision_dec2026.py` → `outputs/phase5/revision_dec2026/` |
| Referee checks: complete-pair judge counts, design-case exclusion, paired story-cluster bootstrap (no API calls) | `python scripts_phase5/astra63_checks.py` → `outputs/phase5/revision_dec2026/astra63_checks.json` |
| Baseline comparison, taxonomy and safety–utility figures (Figs. 2, 4, 6) | `python scripts_phase5/build_phase5_figures.py` |
| Per-gate ablation (Table 3) | `python scripts_phase4/per_gate_ablation.py` |
| Adversarial subset (Table 4) | `python scripts_phase4/adversarial_subset_analysis.py` |
| Six-backbone lexical audit (Table 2) | `python scripts_phase4/reviewer_revision_analytics.py` |
| Evidence ablation (Supplementary Table S16) | `python scripts_phase5/evidence_ablation.py` |

Steps that call model APIs (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) or a GPU regenerate the bundle; outputs of
closed-API models are not deterministic, so the frozen bundle is the reference:

```bash
python -u scripts_phase4/semantic_leak_judge.py --judges sonnet gpt4o --min-interval 6.0 \
    --out-dir outputs/phase4/reviewer_fixes                                   # semantic detector
python scripts_phase5/build_evidence_pools.py && python scripts_phase5/run_baselines.py   # GPU
python scripts_phase5/run_baseline_semantic_taxonomy.py --judges sonnet gpt4o
python scripts_phase5/nli_redact.py --calibrate && python scripts_phase5/nli_redact.py --apply 684
```

Self-tests: `python scripts_phase5/expert_results_v3.py --selftest`,
`python scripts_phase5/audit_baseline_leaks.py --selftest`, `python scripts_phase5/nli_redact.py --selftest`.

### Build the manuscript

```bash
cd outputs/paper_v2
latexmk -pdf main_npj.tex && latexmk -pdf supplement_npj.tex      # npj version
latexmk -pdf main.tex && latexmk -pdf supplement.tex              # extended version
```

## Citation

If you use this code or data, please cite the paper (see [CITATION.cff](CITATION.cff)). A Zenodo DOI for this
repository will be added on acceptance.
