# Expert review v3 — selection report

Seed 20261005. Orders 1-10 and 31-40 and the 5 practice cases are the v2 cases, unchanged. Orders 11-30 re-drawn: 20 cases.

New hard rule for 11-30: the patient and the trial concern the same condition (TREC-2021 qrel 1/2 pass, qrel 0 fails, unjudged pairs screened in `relevance_screen.csv` from patient and trial text only, never the AI answer).

## Orders 11-30

| stratum   | system       | regime   |   n |
|:----------|:-------------|:---------|----:|
| baseline  | B1_multi_rag | accept   |   2 |
| baseline  | B4_top1      | abstain  |   1 |
| clean     | V-final      | abstain  |   6 |
| clean     | V-final      | accept   |   3 |
| consensus | V-final      | abstain  |   2 |
| either    | V-final      | abstain  |   4 |
| either    | V-final      | accept   |   2 |

## Verdicts, all 40

| decision                             |   n |
|:-------------------------------------|----:|
| possible_match_insufficient_evidence |  31 |
| unlikely_match                       |   8 |
| likely_match                         |   1 |

## Patient–trial fit, all 40 (1-10 and 31-40 reported only, not changed)

| order                | relevant     |   n |
|:---------------------|:-------------|----:|
| 1-10                 | yes          |   7 |
| 1-10                 | no           |   3 |
| 11-30                | yes          |  20 |
| 31-40 (oracle trial) | not screened |  10 |

## Shortfalls

- consensus: wanted 3, got 2 (no further related, unused candidate)
- cover:cannot_determine: wanted 1, got 0 (no further related, unused candidate)

Verdict mix is limited by what the system produced: likely_match is rare (one related, unused pair exists) and no cannot_determine output sits on a related patient–trial pair. Outputs are never changed to balance verdict types.
