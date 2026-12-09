# Hard age / sex conflicts (deterministic check; internal QC)

Patient age/sex parsed from the patient text; trial min/max age and sex-only rules parsed from the eligibility text the AI was given. A flag is a lead that needs a person to confirm it; no AI output is changed.

## Packet (40 cases)

|   order | decision                             | trial       | conflict                                                                                                                                                             | demotion_would_change   |
|--------:|:-------------------------------------|:------------|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------|:------------------------|
|       1 | possible_match_insufficient_evidence | NCT00119704 | age 17 < trial min 18                                                                                                                                                | True                    |
|       3 | possible_match_insufficient_evidence | NCT04698525 | age 15 < trial min 18                                                                                                                                                | True                    |
|      18 | unlikely_match                       | NCT03791229 | age 31 > trial max 18                                                                                                                                                | False                   |
|      26 | possible_match_insufficient_evidence | NCT01634113 | age 15 > trial max 5 ('Male or female patients between 1 and 5 years of age'); parser skips it because the trial also has a conditional age item [confirmed by hand] | True                    |

Post-hoc demotion (possible/likely -> unlikely when a hard conflict exists) would change 3 of 40 packet verdicts. As-run verdicts stay as they are; raters judge them.

## V-final cohort (all parseable generations in the review pool)

The parser reads only short, plain age/sex items, so these counts are a lower bound (case 26 shows a miss). 
47 of 390 generations have a hard age/sex conflict; 9 of those carry a possible/likely verdict and would be demoted.

| decision                             |   n |
|:-------------------------------------|----:|
| possible_match_insufficient_evidence |   9 |
| unlikely_match                       |  38 |

## Statement audit

`statement_audit.csv`: 168 statements; 33 contain a number or capitalised term found in neither the patient text nor the trial text (leads for "?" marks, not verdicts).
