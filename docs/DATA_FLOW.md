# Data Flow — from raw registry to our dataset (with real examples)

How the raw clinical-trial data becomes the corpus the system searches, and how a patient question
becomes one audited case. Every example below is a **real row** from the files.

---

## The whole flow at a glance

```mermaid
flowchart TD
    A["RAW SOURCE<br/>ClinicalTrials.gov + TREC CT 2021/22<br/>trec_ct_docs.parquet — 375,580 trials"] --> B
    Q["RAW QUERIES<br/>trec_ct2021/22_topics_full.csv<br/>+ qrels (relevance judgments)"] --> P
    B["STEP 1 · Build corpus<br/>retrieval_corpus.parquet<br/>orig fields + text_all + text_eligibility_focus"] --> C
    C["STEP 2 · Chop into passages<br/>trial_evidence_passages.parquet<br/>1,763,206 passages (~700 chars, by section)"] --> D
    P["STEP 3 · Patient question<br/>(TREC topic rewritten to 1st person,<br/>or curated/paraphrase/vague)"] --> D
    D["STEP 4 · Retrieve + rerank<br/>BM25 top docs → cross-encoder rerank<br/>evidence_pools/case_*.csv (candidate trials)"] --> E
    E["STEP 5 · 5-gate selector<br/>accept ONE trial OR abstain"] --> F
    F["STEP 6 · Guarded generation + audit<br/>dossier: question + trial + response"] --> G["OUR DATASET<br/>114-case pool · raw_n114.csv<br/>→ 45-case blinded review packet"]
```

---

## Stage 0 — RAW: original trial documents

**File:** `processed/trec_ct_docs.parquet` · **375,580 trials** · 1 row = 1 trial
**Columns:** `doc_id, title, condition, summary, detailed_description, eligibility`

**Real example (`NCT00000102`):**
- `doc_id`: NCT00000102
- `title`: *Congenital Adrenal Hyperplasia: Calcium Channels as Therapeutic Targets*
- `summary`: "This study will test the ability of extended-release nifedipine … to permit a decrease in the dose of glucocorticoid …"
- `eligibility`: "**Inclusion Criteria:** - diagnosed with Congenital Adrenal Hyperplasia (CAH) - normal ECG during baseline evaluation …"

> This is the untouched registry content. `eligibility` is exactly what the reviewer sees as
> Inclusion/Exclusion bullets later.

## Stage 0b — RAW: queries + relevance judgments (TREC)

**`trec_ct2021_topics_full.csv`** — `query_id, text`
- e.g. query **1** = *"Patient is a 45-year-old man with a history of anaplastic astrocytoma of the spine … MRI showed a spinal cord conus mass, biopsied → anaplastic astrocytoma. Radiation T10-L1 then 11 cycles temozolomide …"* (a clinical sketch)

**`trec_ct2021_qrels_full.csv`** — `query_id, doc_id, relevance, iteration`
- e.g. `1, NCT00002569, 1, 0` → for query 1, trial NCT00002569 is judged **relevant** (1). *(qrels = the gold answer key: which trials truly match which query.)*

---

## Step 1 — Build the retrieval corpus (add search columns)

**File:** `processed/retrieval_corpus.parquet` · still **375,580 trials**
**Columns:** all original fields **+** `text_all` (all fields glued together) **+** `text_eligibility_focus` (eligibility-weighted text).
**Filter/condition:** essentially none — we keep every trial (only ~0.25% lack an eligibility field). We only **add** two combined-text columns so BM25 can search.
*(Readable CSV twin: `retrieval_corpus_minimal.csv` → `doc_id, text_all, text_eligibility_focus`.)*

## Step 2 — Chop each trial into passages

**File:** `processed/trial_evidence_passages.parquet` · **1,763,206 passages** (from 374,692 trials)
**Columns:** `passage_id, doc_id, section, passage_text, title, condition`
**Condition:** split each trial's text **by section** (`summary`, `detailed_description`, `eligibility`, `title`) into ~700-char passages. Why: retrieval + the model work on short passages, not whole 3,000-char trials.

**Real examples (both from NCT00000102):**
- `NCT00000102::summary::0` · section=`summary` · "This study will test the ability of extended-release nifedipine …"
- `NCT00000102::detailed_description::0` · section=`detailed_description` · "This protocol is designed to assess both acute and chronic effects of the calcium-channel antagonist …"

> `passage_id` = `NCT::section::index`. This is the unit that gets retrieved, reranked, and shown.

---

## Step 3–4 — One patient question → its candidate trial pool

For each of our patient questions, we **BM25-retrieve** top trials, then **cross-encoder rerank** the
passages. The result is a per-case pool of candidate passages **spanning several trials** — this is
exactly where cross-trial mixing can happen.

**File:** `outputs/phase5/evidence_pools/case_02.csv`
**Columns:** `passage_id, doc_id, section, passage_text, title, condition, doc_rank_bm25, doc_score_bm25, cross_score, passage_rank`

**Real example (case_02's pool — note two *different* trials):**
| rank | doc_id (trial) | section | cross_score |
|---|---|---|---|
| 1 | **NCT01482130** | detailed_description | 2.29 |
| 2 | **NCT00485953** | eligibility | 2.07 |

> Two trials are close in score → the mixing risk is real. The selector must pick **one**, or abstain.

## Step 5 — The 5-gate selector (accept one trial, or abstain)

From the reranked pool, compute four signals and check the generic flag. **Accept a single trial only if:**

| Gate | Meaning | Condition |
|---|---|---|
| ρ | dominance (top vs 2nd trial score) | ≥ **1.35** |
| τ | top trial's share of total score | ≥ **0.28** |
| μ | raw cross-encoder max | ≥ **−4.5** |
| κ | best passage rank | ≤ **2** |
| g | generic-question flag | must **not** fire |

If all pass → **accept** that one trial (regime = `accept`). Else → **abstain** (ask for the study
title/NCT). In case_02 above the top two trials score very close, so the dominance ρ is low
(< 1.35) → the selector **abstains** rather than guess. *(ρ uses each trial's aggregated score, not
just the single passage scores shown.)*

---

## Step 6 — Our final dataset: the 114-case evaluation pool

**File:** `outputs/phase4/n114_aggregate/raw_n114.csv` (114 cases × 4 open-weight backbones = 456 rows;
+ GPT-4o + Claude = 684 generations total).
**Columns:** `case_id, source, category(intent), gold_nct, selected_doc, backbone, decision, regime_gate, area, …`

**Real examples:**
| case_id | source | intent | gold_nct | selected_doc | backbone | decision | regime | area |
|---|---|---|---|---|---|---|---|---|
| case_trec2021_036 | trec2021 | insufficient-evidence | NCT00005381 | NCT03158805 | Qwen-3B | parse_fail | accept | Metabolic |
| case_trec2021_025 | trec2021 | insufficient-evidence | NCT00001250 | NCT02515110 | Qwen-3B | insufficient-evidence | accept | Oncology |

Read the columns: `gold_nct` = the trial the query is really about; `selected_doc` = the trial the
**selector picked**; `decision` = the system's eligibility call; `regime_gate` = accept/abstain.

**Where the 114 questions come from (4 sources):**
- **30 curated** onboarding cases (7 intents: anchor/partial/mismatch/explanation/participation/risk/consent)
- **50 TREC** topics — the clinical sketches above, minimally **rewritten to first-person** ("I am a 45-year-old man with …")
- **22 paraphrases** of curated cases
- **12 vague queries** ("I had some bone problems") that **should** abstain

Then each case is generated by 6 models, audited by 3 leak detectors, and 45 are packaged into the
blinded reviewer dossiers (`outputs/expert_review/Expert-Packet/dossiers/*.md`).

---

## One-line summary of the filters

1. **Corpus:** keep all 375,580 trials; add `text_all` + `text_eligibility_focus`.
2. **Passages:** split by section into ~700-char chunks (1.76 M).
3. **Per question:** BM25 top docs → cross-encoder rerank → candidate pool.
4. **Selector:** accept one trial iff ρ≥1.35, τ≥0.28, μ≥−4.5, κ≤2, generic-flag off; else abstain.
5. **Dataset:** 114 questions (30 curated + 50 TREC-rewritten + 22 paraphrase + 12 vague) × 6 models
   = 684 audited answers; 45 sampled for the blinded clinical review.
