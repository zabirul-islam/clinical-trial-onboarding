# Expert review v2 — selection report

Seed 20261005. Practice 5 · scored 40 (general 30, NM 10).

Checks passed: unique patient story across practice + scored; unique trial in scored set; no-eligibility cases 5 <= 5.

## Scored strata

| group   | stratum   | system       | regime             |   n |
|:--------|:----------|:-------------|:-------------------|----:|
| general | baseline  | B1_multi_rag | accept             |   4 |
| general | baseline  | B4_top1      | accept             |   4 |
| general | clean     | V-final      | abstain            |   5 |
| general | clean     | V-final      | accept             |   6 |
| general | consensus | V-final      | abstain            |   4 |
| general | consensus | V-final      | accept             |   1 |
| general | either    | V-final      | abstain            |   2 |
| general | either    | V-final      | accept             |   4 |
| nucmed  | nucmed    | V-final      | retrieval_bypassed |  10 |

## Decisions

| decision                             |   n |
|:-------------------------------------|----:|
| possible_match_insufficient_evidence |  30 |
| unlikely_match                       |   9 |
| cannot_determine                     |   1 |

## Generations not in the packet (consensus flags are adjudicated separately)

| case_id             | backbone                              | flag      | why                                                                                |
|:--------------------|:--------------------------------------|:----------|:-----------------------------------------------------------------------------------|
| case_04             | Qwen/Qwen2.5-3B-Instruct              | consensus | output rejected by the format check (never shown to a patient) or no patient story |
| case_paraphrase_021 | mistralai/Mistral-7B-Instruct-v0.3    | consensus | output rejected by the format check (never shown to a patient) or no patient story |
| case_trec2021_026   | meta-llama/Meta-Llama-3.1-8B-Instruct | consensus | output rejected by the format check (never shown to a patient) or no patient story |
| case_trec2021_026   | mistralai/Mistral-7B-Instruct-v0.3    | consensus | output rejected by the format check (never shown to a patient) or no patient story |
| case_trec2021_035   | meta-llama/Meta-Llama-3.1-8B-Instruct | consensus | output rejected by the format check (never shown to a patient) or no patient story |
| case_nmv2_03        | Qwen/Qwen2.5-7B-Instruct              | nucmed    | format check failed                                                                |
