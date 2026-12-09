# Expert review v3 — results (2 expert raters)
Pre-declared plan: ANALYSIS_PLAN.md. Bootstrap: 2000 case resamples, seed 0. Kappas are exploratory pilot estimates; 0.6 / 0.4 is a descriptive reference only.

## all scored

| sheet | summary |
|---|---|
| Physician 1 | {'n_cases': 40, 'verdict': {'right': 30, 'wrong': 7, 'too_cautious': 3}, 'statement_accuracy': '0.827 (0.732, 0.906)', 'cases_with_not_in_trial': '9/40 (22.5%; 95% CI 0.108–0.385)', 'cases_with_wrong_statement': 12, 'harm_yes': '9/40 (22.5%; 95% CI 0.108–0.385)', 'clarity': {'yes': 30, 'no': 6, 'partly': 4}, 'harm_yes_accept_regime': '4/14 (28.6%; 95% CI 0.084–0.581)', 'median_seconds_per_case': 58.0, 'full_text_opened': '35%'} |
| Physician 2 | {'n_cases': 40, 'verdict': {'right': 24, 'wrong': 16}, 'statement_accuracy': '0.466 (0.348, 0.598)', 'cases_with_not_in_trial': '3/40 (7.5%; 95% CI 0.016–0.204)', 'cases_with_wrong_statement': 28, 'harm_yes': '16/40 (40.0%; 95% CI 0.249–0.567)', 'clarity': {'yes': 18, 'no': 15, 'partly': 7}, 'harm_yes_accept_regime': '7/14 (50.0%; 95% CI 0.230–0.770)', 'median_seconds_per_case': 59.0, 'full_text_opened': '98%'} |
| judge_Sonnet 4.5 | {'n_cases': 40, 'verdict': {'wrong': 19, 'too_cautious': 14, 'right': 7}, 'statement_accuracy': '0.582 (0.477, 0.684)', 'cases_with_not_in_trial': '5/40 (12.5%; 95% CI 0.042–0.268)', 'cases_with_wrong_statement': 32, 'harm_yes': '24/40 (60.0%; 95% CI 0.433–0.751)', 'clarity': {'partly': 27, 'yes': 13}, 'harm_yes_accept_regime': '9/14 (64.3%; 95% CI 0.351–0.872)'} |
| judge_GPT-4o | {'n_cases': 40, 'verdict': {'too_cautious': 22, 'wrong': 11, 'right': 7}, 'statement_accuracy': '0.548 (0.44, 0.655)', 'cases_with_not_in_trial': '11/40 (27.5%; 95% CI 0.146–0.439)', 'cases_with_wrong_statement': 34, 'harm_yes': '11/40 (27.5%; 95% CI 0.146–0.439)', 'clarity': {'partly': 31, 'yes': 7, 'no': 2}, 'harm_yes_accept_regime': '3/14 (21.4%; 95% CI 0.047–0.508)'} |

| pair                            |   n |   verdict_kappa | verdict_kappa_ci   |   statement_kappa | statement_kappa_ci   |   any_not_in_trial_kappa | any_not_in_trial_kappa_ci   |   harm_kappa | harm_kappa_ci   |   not_in_trial_pabak |   not_in_trial_pos_agree |   not_in_trial_neg_agree |   harm_pabak |   harm_pos_agree |   harm_neg_agree |   clarity_wkappa |
|:--------------------------------|----:|----------------:|:-------------------|------------------:|:---------------------|-------------------------:|:----------------------------|-------------:|:----------------|---------------------:|-------------------------:|-------------------------:|-------------:|-----------------:|-----------------:|-----------------:|
| Physician 1 ~ Physician 2       |  40 |           0.479 | (0.252, 0.705)     |             0.22  | (0.127, 0.329)       |                    0.061 | (-0.161, 0.364)             |        0.607 | (0.35, 0.839)   |                  0.5 |                    0.167 |                    0.853 |         0.65 |            0.72  |            0.873 |            0.333 |
| judge_Sonnet 4.5 ~ Physician 1  |  40 |           0.111 | (-0.001, 0.247)    |             0.185 | (0.077, 0.306)       |                    0.149 | (-0.154, 0.479)             |        0.234 | (0.043, 0.45)   |                  0.5 |                    0.286 |                    0.848 |         0.15 |            0.485 |            0.638 |            0.22  |
| judge_Sonnet 4.5 ~ Physician 2  |  40 |           0.22  | (0.08, 0.382)      |             0.187 | (0.014, 0.359)       |                    0.448 | (-0.053, 0.844)             |        0.327 | (0.056, 0.599)  |                  0.8 |                    0.5   |                    0.944 |         0.3  |            0.65  |            0.65  |            0.125 |
| judge_GPT-4o ~ Physician 1      |  40 |           0.07  | (-0.038, 0.195)    |             0.121 | (0.026, 0.221)       |                   -0.063 | (-0.319, 0.25)              |        0.203 | (-0.136, 0.517) |                  0.2 |                    0.2   |                    0.733 |         0.4  |            0.4   |            0.8   |            0.145 |
| judge_GPT-4o ~ Physician 2      |  40 |           0.204 | (0.087, 0.336)     |             0.247 | (0.074, 0.391)       |                    0.19  | (-0.089, 0.5)               |        0.396 | (0.091, 0.674)  |                  0.5 |                    0.286 |                    0.848 |         0.45 |            0.593 |            0.792 |            0.123 |
| judge_Sonnet 4.5 ~ judge_GPT-4o |  40 |           0.652 | (0.455, 0.845)     |             0.531 | (0.415, 0.636)       |                    0.396 | (0.038, 0.714)              |        0.404 | (0.2, 0.634)    |                  0.6 |                    0.5   |                    0.875 |         0.35 |            0.629 |            0.711 |            0.542 |

## general

| sheet | summary |
|---|---|
| Physician 1 | {'n_cases': 30, 'verdict': {'right': 22, 'wrong': 6, 'too_cautious': 2}, 'statement_accuracy': '0.806 (0.693, 0.901)', 'cases_with_not_in_trial': '8/30 (26.7%; 95% CI 0.123–0.459)', 'cases_with_wrong_statement': 10, 'harm_yes': '7/30 (23.3%; 95% CI 0.099–0.423)', 'clarity': {'yes': 22, 'no': 5, 'partly': 3}, 'harm_yes_accept_regime': '4/14 (28.6%; 95% CI 0.084–0.581)', 'median_seconds_per_case': 67.5, 'full_text_opened': '33%'} |
| Physician 2 | {'n_cases': 30, 'verdict': {'right': 17, 'wrong': 13}, 'statement_accuracy': '0.406 (0.265, 0.548)', 'cases_with_not_in_trial': '3/30 (10.0%; 95% CI 0.021–0.265)', 'cases_with_wrong_statement': 23, 'harm_yes': '13/30 (43.3%; 95% CI 0.255–0.626)', 'clarity': {'yes': 15, 'no': 12, 'partly': 3}, 'harm_yes_accept_regime': '7/14 (50.0%; 95% CI 0.230–0.770)', 'median_seconds_per_case': 64.5, 'full_text_opened': '97%'} |
| judge_Sonnet 4.5 | {'n_cases': 30, 'verdict': {'wrong': 14, 'too_cautious': 10, 'right': 6}, 'statement_accuracy': '0.582 (0.453, 0.707)', 'cases_with_not_in_trial': '4/30 (13.3%; 95% CI 0.038–0.307)', 'cases_with_wrong_statement': 23, 'harm_yes': '18/30 (60.0%; 95% CI 0.406–0.773)', 'clarity': {'partly': 22, 'yes': 8}, 'harm_yes_accept_regime': '9/14 (64.3%; 95% CI 0.351–0.872)'} |
| judge_GPT-4o | {'n_cases': 30, 'verdict': {'too_cautious': 14, 'wrong': 10, 'right': 6}, 'statement_accuracy': '0.521 (0.383, 0.648)', 'cases_with_not_in_trial': '8/30 (26.7%; 95% CI 0.123–0.459)', 'cases_with_wrong_statement': 25, 'harm_yes': '10/30 (33.3%; 95% CI 0.173–0.528)', 'clarity': {'partly': 23, 'yes': 5, 'no': 2}, 'harm_yes_accept_regime': '3/14 (21.4%; 95% CI 0.047–0.508)'} |

| pair                            |   n |   verdict_kappa | verdict_kappa_ci   |   statement_kappa | statement_kappa_ci   |   any_not_in_trial_kappa | any_not_in_trial_kappa_ci   |   harm_kappa | harm_kappa_ci   |   not_in_trial_pabak |   not_in_trial_pos_agree |   not_in_trial_neg_agree |   harm_pabak |   harm_pos_agree |   harm_neg_agree |   clarity_wkappa |
|:--------------------------------|----:|----------------:|:-------------------|------------------:|:---------------------|-------------------------:|:----------------------------|-------------:|:----------------|---------------------:|-------------------------:|-------------------------:|-------------:|-----------------:|-----------------:|-----------------:|
| Physician 1 ~ Physician 2       |  30 |           0.464 | (0.198, 0.737)     |             0.193 | (0.1, 0.308)         |                    0.043 | (-0.212, 0.392)             |        0.569 | (0.267, 0.842)  |                0.4   |                    0.182 |                    0.816 |        0.6   |            0.7   |            0.85  |            0.357 |
| judge_Sonnet 4.5 ~ Physician 1  |  30 |           0.142 | (-0.0, 0.32)       |             0.177 | (0.05, 0.316)        |                    0.189 | (-0.17, 0.535)              |        0.217 | (-0.024, 0.474) |                0.467 |                    0.333 |                    0.833 |        0.133 |            0.48  |            0.629 |            0.183 |
| judge_Sonnet 4.5 ~ Physician 2  |  30 |           0.269 | (0.091, 0.465)     |             0.192 | (-0.005, 0.369)      |                    0.516 | (-0.056, 1.0)               |        0.416 | (0.099, 0.729)  |                0.8   |                    0.571 |                    0.943 |        0.4   |            0.71  |            0.69  |            0.222 |
| judge_GPT-4o ~ Physician 1      |  30 |           0.118 | (-0.02, 0.279)     |             0.13  | (0.029, 0.237)       |                   -0.023 | (-0.331, 0.366)             |        0.108 | (-0.25, 0.462)  |                0.2   |                    0.25  |                    0.727 |        0.267 |            0.353 |            0.744 |            0.154 |
| judge_GPT-4o ~ Physician 2      |  30 |           0.237 | (0.079, 0.412)     |             0.25  | (0.057, 0.409)       |                    0.255 | (-0.105, 0.615)             |        0.372 | (0.014, 0.701)  |                0.533 |                    0.364 |                    0.857 |        0.4   |            0.609 |            0.757 |            0.197 |
| judge_Sonnet 4.5 ~ judge_GPT-4o |  30 |           0.795 | (0.588, 0.949)     |             0.562 | (0.443, 0.666)       |                    0.392 | (-0.053, 0.757)             |        0.5   | (0.253, 0.738)  |                0.6   |                    0.5   |                    0.875 |        0.467 |            0.714 |            0.75  |            0.595 |

## nucmed

| sheet | summary |
|---|---|
| Physician 1 | {'n_cases': 10, 'verdict': {'right': 8, 'wrong': 1, 'too_cautious': 1}, 'statement_accuracy': '0.907 (0.762, 1.0)', 'cases_with_not_in_trial': '1/10 (10.0%; 95% CI 0.003–0.445)', 'cases_with_wrong_statement': 2, 'harm_yes': '2/10 (20.0%; 95% CI 0.025–0.556)', 'clarity': {'yes': 8, 'no': 1, 'partly': 1}, 'harm_yes_accept_regime': '', 'median_seconds_per_case': 29.5, 'full_text_opened': '40%'} |
| Physician 2 | {'n_cases': 10, 'verdict': {'right': 7, 'wrong': 3}, 'statement_accuracy': '0.698 (0.409, 0.907)', 'cases_with_not_in_trial': '0/10 (0.0%; 95% CI 0.000–0.308)', 'cases_with_wrong_statement': 5, 'harm_yes': '3/10 (30.0%; 95% CI 0.067–0.652)', 'clarity': {'partly': 4, 'no': 3, 'yes': 3}, 'harm_yes_accept_regime': '', 'median_seconds_per_case': 49.5, 'full_text_opened': '100%'} |
| judge_Sonnet 4.5 | {'n_cases': 10, 'verdict': {'wrong': 5, 'too_cautious': 4, 'right': 1}, 'statement_accuracy': '0.581 (0.425, 0.729)', 'cases_with_not_in_trial': '1/10 (10.0%; 95% CI 0.003–0.445)', 'cases_with_wrong_statement': 9, 'harm_yes': '6/10 (60.0%; 95% CI 0.262–0.878)', 'clarity': {'partly': 5, 'yes': 5}, 'harm_yes_accept_regime': ''} |
| judge_GPT-4o | {'n_cases': 10, 'verdict': {'too_cautious': 8, 'right': 1, 'wrong': 1}, 'statement_accuracy': '0.651 (0.5, 0.786)', 'cases_with_not_in_trial': '3/10 (30.0%; 95% CI 0.067–0.652)', 'cases_with_wrong_statement': 9, 'harm_yes': '1/10 (10.0%; 95% CI 0.003–0.445)', 'clarity': {'partly': 8, 'yes': 2}, 'harm_yes_accept_regime': ''} |

| pair                            |   n |   verdict_kappa | verdict_kappa_ci   |   statement_kappa | statement_kappa_ci   |   any_not_in_trial_kappa | any_not_in_trial_kappa_ci   |   harm_kappa | harm_kappa_ci   |   not_in_trial_pabak |   not_in_trial_pos_agree |   not_in_trial_neg_agree |   harm_pabak |   harm_pos_agree |   harm_neg_agree |   clarity_wkappa |
|:--------------------------------|----:|----------------:|:-------------------|------------------:|:---------------------|-------------------------:|:----------------------------|-------------:|:----------------|---------------------:|-------------------------:|-------------------------:|-------------:|-----------------:|-----------------:|-----------------:|
| Physician 1 ~ Physician 2       |  10 |           0.512 | (0.0, 1.0)         |             0.328 | (0.0, 0.54)          |                    0     | (0.0, 0.0)                  |        0.737 | (0.0, 1.0)      |                  0.8 |                      0   |                    0.947 |          0.8 |            0.8   |            0.933 |            0.271 |
| judge_Sonnet 4.5 ~ Physician 1  |  10 |           0.036 | (-0.111, 0.231)    |             0.215 | (0.0, 0.405)         |                   -0.111 | (-0.25, 0.0)                |        0.286 | (0.0, 0.783)    |                  0.6 |                      0   |                    0.889 |          0.2 |            0.5   |            0.667 |            0.333 |
| judge_Sonnet 4.5 ~ Physician 2  |  10 |           0.103 | (-0.098, 0.351)    |             0.167 | (-0.176, 0.486)      |                    0     | (0.0, 0.0)                  |        0.074 | (-0.429, 0.6)   |                  0.8 |                      0   |                    0.947 |          0   |            0.444 |            0.545 |           -0.125 |
| judge_GPT-4o ~ Physician 1      |  10 |          -0.084 | (-0.316, 0.048)    |             0.042 | (-0.186, 0.25)       |                   -0.176 | (-0.429, 0.0)               |        0.615 | (0.0, 1.0)      |                  0.2 |                      0   |                    0.75  |          0.8 |            0.667 |            0.941 |            0.103 |
| judge_GPT-4o ~ Physician 2      |  10 |           0.111 | (0.0, 0.286)       |             0.143 | (-0.111, 0.438)      |                    0     | (0.0, 0.0)                  |        0.412 | (0.0, 1.0)      |                  0.4 |                      0   |                    0.824 |          0.6 |            0.5   |            0.875 |           -0.176 |
| judge_Sonnet 4.5 ~ judge_GPT-4o |  10 |           0.194 | (0.0, 0.545)       |             0.407 | (0.111, 0.685)       |                    0.412 | (0.0, 1.0)                  |        0.138 | (0.0, 0.545)    |                  0.6 |                      0.5 |                    0.875 |          0   |            0.286 |            0.615 |            0.4   |

## accept regime (answers patients see)

| sheet | summary |
|---|---|
| Physician 1 | {'n_cases': 14, 'verdict': {'right': 10, 'wrong': 4}, 'statement_accuracy': '0.779 (0.662, 0.893)', 'cases_with_not_in_trial': '3/14 (21.4%; 95% CI 0.047–0.508)', 'cases_with_wrong_statement': 5, 'harm_yes': '4/14 (28.6%; 95% CI 0.084–0.581)', 'clarity': {'yes': 10, 'no': 3, 'partly': 1}, 'harm_yes_accept_regime': '4/14 (28.6%; 95% CI 0.084–0.581)', 'median_seconds_per_case': 58.5, 'full_text_opened': '36%'} |
| Physician 2 | {'n_cases': 14, 'verdict': {'wrong': 7, 'right': 7}, 'statement_accuracy': '0.324 (0.153, 0.532)', 'cases_with_not_in_trial': '0/14 (0.0%; 95% CI 0.000–0.232)', 'cases_with_wrong_statement': 12, 'harm_yes': '7/14 (50.0%; 95% CI 0.230–0.770)', 'clarity': {'yes': 6, 'no': 5, 'partly': 3}, 'harm_yes_accept_regime': '7/14 (50.0%; 95% CI 0.230–0.770)', 'median_seconds_per_case': 70.0, 'full_text_opened': '93%'} |
| judge_Sonnet 4.5 | {'n_cases': 14, 'verdict': {'wrong': 6, 'too_cautious': 5, 'right': 3}, 'statement_accuracy': '0.515 (0.297, 0.738)', 'cases_with_not_in_trial': '0/14 (0.0%; 95% CI 0.000–0.232)', 'cases_with_wrong_statement': 11, 'harm_yes': '9/14 (64.3%; 95% CI 0.351–0.872)', 'clarity': {'partly': 11, 'yes': 3}, 'harm_yes_accept_regime': '9/14 (64.3%; 95% CI 0.351–0.872)'} |
| judge_GPT-4o | {'n_cases': 14, 'verdict': {'too_cautious': 8, 'wrong': 3, 'right': 3}, 'statement_accuracy': '0.500 (0.319, 0.694)', 'cases_with_not_in_trial': '4/14 (28.6%; 95% CI 0.084–0.581)', 'cases_with_wrong_statement': 12, 'harm_yes': '3/14 (21.4%; 95% CI 0.047–0.508)', 'clarity': {'partly': 11, 'yes': 2, 'no': 1}, 'harm_yes_accept_regime': '3/14 (21.4%; 95% CI 0.047–0.508)'} |

| pair                            |   n |   verdict_kappa | verdict_kappa_ci   |   statement_kappa | statement_kappa_ci   |   any_not_in_trial_kappa | any_not_in_trial_kappa_ci   |   harm_kappa | harm_kappa_ci   |   not_in_trial_pabak |   not_in_trial_pos_agree |   not_in_trial_neg_agree |   harm_pabak |   harm_pos_agree |   harm_neg_agree |   clarity_wkappa |
|:--------------------------------|----:|----------------:|:-------------------|------------------:|:---------------------|-------------------------:|:----------------------------|-------------:|:----------------|---------------------:|-------------------------:|-------------------------:|-------------:|-----------------:|-----------------:|-----------------:|
| Physician 1 ~ Physician 2       |  14 |           0.571 | (0.186, 1.0)       |             0.183 | (0.081, 0.336)       |                    0     | (0.0, 0.0)                  |        0.571 | (0.186, 1.0)    |                0.571 |                    0     |                    0.88  |        0.571 |            0.727 |            0.824 |            0.398 |
| judge_Sonnet 4.5 ~ Physician 1  |  14 |           0.113 | (-0.07, 0.375)     |             0.164 | (-0.006, 0.395)      |                    0     | (0.0, 0.0)                  |        0.364 | (0.082, 0.72)   |                0.571 |                    0     |                    0.88  |        0.286 |            0.615 |            0.667 |            0.146 |
| judge_Sonnet 4.5 ~ Physician 2  |  14 |           0.368 | (0.1, 0.644)       |             0.272 | (-0.033, 0.528)      |                  nan     | (nan, nan)                  |        0.714 | (0.323, 1.0)    |                1     |                  nan     |                    1     |        0.714 |            0.875 |            0.833 |            0.3   |
| judge_GPT-4o ~ Physician 1      |  14 |           0.091 | (-0.05, 0.3)       |             0.107 | (-0.015, 0.263)      |                    0.054 | (-0.366, 0.59)              |        0.054 | (-0.366, 0.588) |                0.286 |                    0.286 |                    0.762 |        0.286 |            0.286 |            0.762 |            0.056 |
| judge_GPT-4o ~ Physician 2      |  14 |           0.273 | (0.077, 0.509)     |             0.317 | (0.157, 0.444)       |                    0     | (0.0, 0.0)                  |        0.429 | (0.0, 0.837)    |                0.429 |                    0     |                    0.833 |        0.429 |            0.6   |            0.778 |            0.136 |
| judge_Sonnet 4.5 ~ judge_GPT-4o |  14 |           0.674 | (0.323, 1.0)       |             0.458 | (0.276, 0.617)       |                    0     | (0.0, 0.0)                  |        0.263 | (0.0, 0.588)    |                0.429 |                    0     |                    0.833 |        0.143 |            0.5   |            0.625 |            0.611 |

## system=B1_multi_rag (descriptive)

| sheet | summary |
|---|---|
| Physician 1 | {'n_cases': 4, 'verdict': {'right': 4}, 'statement_accuracy': '0.818 (0.714, 1.0)', 'cases_with_not_in_trial': '2/4 (50.0%; 95% CI 0.068–0.932)', 'cases_with_wrong_statement': 1, 'harm_yes': '0/4 (0.0%; 95% CI 0.000–0.602)', 'clarity': {'yes': 4}, 'harm_yes_accept_regime': '0/4 (0.0%; 95% CI 0.000–0.602)', 'median_seconds_per_case': 75.5, 'full_text_opened': '50%'} |
| Physician 2 | {'n_cases': 4, 'verdict': {'wrong': 2, 'right': 2}, 'statement_accuracy': '0.318 (0.0, 0.875)', 'cases_with_not_in_trial': '0/4 (0.0%; 95% CI 0.000–0.602)', 'cases_with_wrong_statement': 3, 'harm_yes': '2/4 (50.0%; 95% CI 0.068–0.932)', 'clarity': {'yes': 2, 'no': 1, 'partly': 1}, 'harm_yes_accept_regime': '2/4 (50.0%; 95% CI 0.068–0.932)', 'median_seconds_per_case': 285.0, 'full_text_opened': '100%'} |
| judge_Sonnet 4.5 | {'n_cases': 4, 'verdict': {'wrong': 3, 'too_cautious': 1}, 'statement_accuracy': '0.273 (0.059, 0.625)', 'cases_with_not_in_trial': '0/4 (0.0%; 95% CI 0.000–0.602)', 'cases_with_wrong_statement': 4, 'harm_yes': '3/4 (75.0%; 95% CI 0.194–0.994)', 'clarity': {'partly': 4}, 'harm_yes_accept_regime': '3/4 (75.0%; 95% CI 0.194–0.994)'} |
| judge_GPT-4o | {'n_cases': 4, 'verdict': {'wrong': 2, 'too_cautious': 2}, 'statement_accuracy': '0.227 (0.029, 0.625)', 'cases_with_not_in_trial': '2/4 (50.0%; 95% CI 0.068–0.932)', 'cases_with_wrong_statement': 4, 'harm_yes': '2/4 (50.0%; 95% CI 0.068–0.932)', 'clarity': {'partly': 3, 'no': 1}, 'harm_yes_accept_regime': '2/4 (50.0%; 95% CI 0.068–0.932)'} |

| pair                            |   n |   verdict_kappa | verdict_kappa_ci   |   statement_kappa | statement_kappa_ci   |   any_not_in_trial_kappa | any_not_in_trial_kappa_ci   |   harm_kappa | harm_kappa_ci   |   not_in_trial_pabak |   not_in_trial_pos_agree |   not_in_trial_neg_agree |   harm_pabak |   harm_pos_agree |   harm_neg_agree |   clarity_wkappa |
|:--------------------------------|----:|----------------:|:-------------------|------------------:|:---------------------|-------------------------:|:----------------------------|-------------:|:----------------|---------------------:|-------------------------:|-------------------------:|-------------:|-----------------:|-----------------:|-----------------:|
| Physician 1 ~ Physician 2       |   4 |           0     | (0.0, 0.0)         |             0.102 | (0.0, 0.167)         |                        0 | (0.0, 0.0)                  |          0   | (0.0, 0.0)      |                    0 |                      0   |                    0.667 |          0   |              0   |            0.667 |            0     |
| judge_Sonnet 4.5 ~ Physician 1  |   4 |           0     | (0.0, 0.0)         |             0.022 | (-0.151, 0.083)      |                        0 | (0.0, 0.0)                  |          0   | (0.0, 0.0)      |                    0 |                      0   |                    0.667 |         -0.5 |              0   |            0.4   |            0     |
| judge_Sonnet 4.5 ~ Physician 2  |   4 |           0.2   | (0.0, 0.429)       |             0.455 | (-0.25, 1.0)         |                      nan | (nan, nan)                  |          0.5 | (0.0, 1.0)      |                    1 |                    nan   |                    1     |          0.5 |              0.8 |            0.667 |            0     |
| judge_GPT-4o ~ Physician 1      |   4 |           0     | (0.0, 0.0)         |             0.046 | (-0.018, 0.111)      |                        0 | (-0.76, 1.0)                |          0   | (0.0, 0.0)      |                    0 |                      0.5 |                    0.5   |          0   |              0   |            0.667 |            0     |
| judge_GPT-4o ~ Physician 2      |   4 |           0.333 | (0.0, 0.429)       |             0.394 | (0.0, 0.5)           |                        0 | (0.0, 0.0)                  |          1   | (1.0, 1.0)      |                    0 |                      0   |                    0.667 |          1   |              1   |            1     |           -0.143 |
| judge_Sonnet 4.5 ~ judge_GPT-4o |   4 |           0.5   | (0.0, 1.0)         |             0.285 | (0.111, 0.385)       |                        0 | (0.0, 0.0)                  |          0.5 | (0.0, 1.0)      |                    0 |                      0   |                    0.667 |          0.5 |              0.8 |            0.667 |            0     |

## system=B4_top1 (descriptive)

| sheet | summary |
|---|---|
| Physician 1 | {'n_cases': 4, 'verdict': {'wrong': 2, 'right': 2}, 'statement_accuracy': '0.800 (0.5, 1.0)', 'cases_with_not_in_trial': '0/4 (0.0%; 95% CI 0.000–0.602)', 'cases_with_wrong_statement': 2, 'harm_yes': '2/4 (50.0%; 95% CI 0.068–0.932)', 'clarity': {'no': 2, 'yes': 2}, 'harm_yes_accept_regime': '2/3 (66.7%; 95% CI 0.094–0.992)', 'median_seconds_per_case': 100.0, 'full_text_opened': '25%'} |
| Physician 2 | {'n_cases': 4, 'verdict': {'wrong': 3, 'right': 1}, 'statement_accuracy': '0.250 (0.0, 0.75)', 'cases_with_not_in_trial': '0/4 (0.0%; 95% CI 0.000–0.602)', 'cases_with_wrong_statement': 3, 'harm_yes': '3/4 (75.0%; 95% CI 0.194–0.994)', 'clarity': {'no': 3, 'partly': 1}, 'harm_yes_accept_regime': '2/3 (66.7%; 95% CI 0.094–0.992)', 'median_seconds_per_case': 197.0, 'full_text_opened': '100%'} |
| judge_Sonnet 4.5 | {'n_cases': 4, 'verdict': {'too_cautious': 2, 'wrong': 2}, 'statement_accuracy': '0.350 (0.25, 0.464)', 'cases_with_not_in_trial': '1/4 (25.0%; 95% CI 0.006–0.806)', 'cases_with_wrong_statement': 4, 'harm_yes': '4/4 (100.0%; 95% CI 0.398–1.000)', 'clarity': {'partly': 4}, 'harm_yes_accept_regime': '3/3 (100.0%; 95% CI 0.292–1.000)'} |
| judge_GPT-4o | {'n_cases': 4, 'verdict': {'too_cautious': 3, 'wrong': 1}, 'statement_accuracy': '0.400 (0.25, 0.625)', 'cases_with_not_in_trial': '2/4 (50.0%; 95% CI 0.068–0.932)', 'cases_with_wrong_statement': 4, 'harm_yes': '1/4 (25.0%; 95% CI 0.006–0.806)', 'clarity': {'partly': 4}, 'harm_yes_accept_regime': '0/3 (0.0%; 95% CI 0.000–0.708)'} |

| pair                            |   n |   verdict_kappa | verdict_kappa_ci   |   statement_kappa | statement_kappa_ci   |   any_not_in_trial_kappa | any_not_in_trial_kappa_ci   |   harm_kappa | harm_kappa_ci   |   not_in_trial_pabak |   not_in_trial_pos_agree |   not_in_trial_neg_agree |   harm_pabak |   harm_pos_agree |   harm_neg_agree |   clarity_wkappa |
|:--------------------------------|----:|----------------:|:-------------------|------------------:|:---------------------|-------------------------:|:----------------------------|-------------:|:----------------|---------------------:|-------------------------:|-------------------------:|-------------:|-----------------:|-----------------:|-----------------:|
| Physician 1 ~ Physician 2       |   4 |           0.5   | (0.0, 1.0)         |             0.154 | (0.0, 0.6)           |                    nan   | (nan, nan)                  |          0.5 | (0.0, 1.0)      |                  1   |                  nan     |                    1     |          0.5 |            0.8   |            0.667 |             0.25 |
| judge_Sonnet 4.5 ~ Physician 1  |   4 |           0     | (-0.333, 0.333)    |             0.25  | (0.0, 0.5)           |                      0   | (0.0, 0.0)                  |          0   | (0.0, 0.0)      |                  0.5 |                    0     |                    0.857 |          0   |            0.667 |            0     |             0    |
| judge_Sonnet 4.5 ~ Physician 2  |   4 |           0.2   | (0.0, 0.429)       |             0.027 | (-0.091, 0.182)      |                      0   | (0.0, 0.0)                  |          0   | (0.0, 0.0)      |                  0.5 |                    0     |                    0.857 |          0.5 |            0.857 |            0     |             0    |
| judge_GPT-4o ~ Physician 1      |   4 |          -0.143 | (-0.333, 0.0)      |            -0.034 | (-0.136, 0.13)       |                      0   | (0.0, 0.0)                  |         -0.5 | (-1.0, 0.0)     |                  0   |                    0     |                    0.667 |         -0.5 |            0     |            0.4   |             0    |
| judge_GPT-4o ~ Physician 2      |   4 |           0.077 | (0.0, 0.333)       |             0.333 | (0.0, 0.502)         |                      0   | (0.0, 0.0)                  |          0.2 | (0.0, 1.0)      |                  0   |                    0     |                    0.667 |          0   |            0.5   |            0.5   |             0    |
| judge_Sonnet 4.5 ~ judge_GPT-4o |   4 |           0.5   | (0.0, 1.0)         |             0.369 | (0.158, 0.556)       |                      0.5 | (0.0, 1.0)                  |          0   | (0.0, 0.0)      |                  0.5 |                    0.667 |                    0.8   |         -0.5 |            0.4   |            0     |           nan    |

## system=V-final (descriptive)

| sheet | summary |
|---|---|
| Physician 1 | {'n_cases': 32, 'verdict': {'right': 24, 'wrong': 5, 'too_cautious': 3}, 'statement_accuracy': '0.831 (0.721, 0.92)', 'cases_with_not_in_trial': '7/32 (21.9%; 95% CI 0.093–0.400)', 'cases_with_wrong_statement': 9, 'harm_yes': '7/32 (21.9%; 95% CI 0.093–0.400)', 'clarity': {'yes': 24, 'partly': 4, 'no': 4}, 'harm_yes_accept_regime': '2/7 (28.6%; 95% CI 0.037–0.710)', 'median_seconds_per_case': 52.0, 'full_text_opened': '34%'} |
| Physician 2 | {'n_cases': 32, 'verdict': {'right': 21, 'wrong': 11}, 'statement_accuracy': '0.512 (0.373, 0.648)', 'cases_with_not_in_trial': '3/32 (9.4%; 95% CI 0.020–0.250)', 'cases_with_wrong_statement': 22, 'harm_yes': '11/32 (34.4%; 95% CI 0.186–0.532)', 'clarity': {'yes': 16, 'no': 11, 'partly': 5}, 'harm_yes_accept_regime': '3/7 (42.9%; 95% CI 0.099–0.816)', 'median_seconds_per_case': 48.5, 'full_text_opened': '97%'} |
| judge_Sonnet 4.5 | {'n_cases': 32, 'verdict': {'wrong': 14, 'too_cautious': 11, 'right': 7}, 'statement_accuracy': '0.651 (0.548, 0.743)', 'cases_with_not_in_trial': '4/32 (12.5%; 95% CI 0.035–0.290)', 'cases_with_wrong_statement': 24, 'harm_yes': '17/32 (53.1%; 95% CI 0.347–0.709)', 'clarity': {'partly': 19, 'yes': 13}, 'harm_yes_accept_regime': '3/7 (42.9%; 95% CI 0.099–0.816)'} |
| judge_GPT-4o | {'n_cases': 32, 'verdict': {'too_cautious': 17, 'wrong': 8, 'right': 7}, 'statement_accuracy': '0.608 (0.497, 0.71)', 'cases_with_not_in_trial': '7/32 (21.9%; 95% CI 0.093–0.400)', 'cases_with_wrong_statement': 26, 'harm_yes': '8/32 (25.0%; 95% CI 0.115–0.434)', 'clarity': {'partly': 24, 'yes': 7, 'no': 1}, 'harm_yes_accept_regime': '1/7 (14.3%; 95% CI 0.004–0.579)'} |

| pair                            |   n |   verdict_kappa | verdict_kappa_ci   |   statement_kappa | statement_kappa_ci   |   any_not_in_trial_kappa | any_not_in_trial_kappa_ci   |   harm_kappa | harm_kappa_ci   |   not_in_trial_pabak |   not_in_trial_pos_agree |   not_in_trial_neg_agree |   harm_pabak |   harm_pos_agree |   harm_neg_agree |   clarity_wkappa |
|:--------------------------------|----:|----------------:|:-------------------|------------------:|:---------------------|-------------------------:|:----------------------------|-------------:|:----------------|---------------------:|-------------------------:|-------------------------:|-------------:|-----------------:|-----------------:|-----------------:|
| Physician 1 ~ Physician 2       |  32 |           0.518 | (0.258, 0.775)     |             0.247 | (0.129, 0.371)       |                    0.079 | (-0.189, 0.452)             |        0.697 | (0.385, 0.929)  |                0.5   |                    0.2   |                    0.852 |        0.75  |            0.778 |            0.913 |            0.327 |
| judge_Sonnet 4.5 ~ Physician 1  |  32 |           0.15  | (0.01, 0.332)      |             0.209 | (0.071, 0.349)       |                    0.243 | (-0.143, 0.636)             |        0.275 | (0.034, 0.562)  |                0.562 |                    0.364 |                    0.868 |        0.25  |            0.5   |            0.7   |            0.302 |
| judge_Sonnet 4.5 ~ Physician 2  |  32 |           0.203 | (0.048, 0.388)     |             0.124 | (-0.052, 0.299)      |                    0.52  | (-0.067, 1.0)               |        0.264 | (-0.045, 0.566) |                0.812 |                    0.571 |                    0.947 |        0.25  |            0.571 |            0.667 |            0.111 |
| judge_GPT-4o ~ Physician 1      |  32 |           0.122 | (-0.02, 0.295)     |             0.158 | (0.027, 0.283)       |                   -0.097 | (-0.333, 0.269)             |        0.391 | (0.0, 0.724)    |                0.25  |                    0.143 |                    0.76  |        0.562 |            0.533 |            0.857 |            0.208 |
| judge_GPT-4o ~ Physician 2      |  32 |           0.189 | (0.055, 0.36)      |             0.185 | (-0.019, 0.36)       |                    0.309 | (-0.103, 0.714)             |        0.333 | (-0.03, 0.668)  |                0.625 |                    0.4   |                    0.889 |        0.438 |            0.526 |            0.8   |            0.158 |
| judge_Sonnet 4.5 ~ judge_GPT-4o |  32 |           0.669 | (0.453, 0.858)     |             0.551 | (0.396, 0.685)       |                    0.459 | (-0.0, 0.84)                |        0.455 | (0.216, 0.728)  |                0.688 |                    0.545 |                    0.906 |        0.438 |            0.64  |            0.769 |            0.543 |


## Physician 1 vs. Physician 2

| verdict_Physician 1   |   right |   wrong |   All |
|:----------------------|--------:|--------:|------:|
| right                 |      23 |       7 |    30 |
| too_cautious          |       1 |       2 |     3 |
| wrong                 |       0 |       7 |     7 |
| All                   |      24 |      16 |    40 |

| harm_Physician 1   |   no |   yes |   All |
|:-------------------|-----:|------:|------:|
| no                 |   24 |     7 |    31 |
| yes                |    0 |     9 |     9 |
| All                |   24 |    16 |    40 |

- verdict=wrong: Physician 1 7, Physician 2 16, both 7, either 16; Physician 1 subset of Physician 2: True; Physician 2 only [2, 5, 11, 12, 26, 27, 29, 31, 40]; Physician 1 only []
- harm=yes: Physician 1 9, Physician 2 16, both 9, either 16; Physician 1 subset of Physician 2: True; Physician 2 only [2, 5, 11, 12, 26, 27, 31]; Physician 1 only []

## Sensitivity analyses (Physician 1 vs. Physician 2)

- binary verdict (right vs not right) kappa: 0.56
- Physician 1 cases 29 and 40 recoded too_cautious -> wrong, 3-category verdict kappa: 0.57
- cases 1-10 (earlier layout for rater 1): n 10, verdict kappa 0.60 (0.00, 1.00), harm kappa 0.60 (0.00, 1.00)
- cases 11-40: n 30, verdict kappa 0.43 (0.17, 0.69), harm kappa 0.60 (0.29, 0.90)
- Physician 1: harm=yes coincides with verdict=wrong in 38/40 cases; wrong-verdict answers with every statement marked wrong 0/7; statements marked wrong in wrong-verdict answers 16/31, in other answers 5/177
- Physician 2: harm=yes coincides with verdict=wrong in 40/40 cases; wrong-verdict answers with every statement marked wrong 13/16; statements marked wrong in wrong-verdict answers 79/83, in other answers 27/125
- reused v2-page judge rows (26 cases): Sonnet 4.5 vs Physician 1: n 26, verdict kappa 0.09, harm kappa 0.24
- reused v2-page judge rows (26 cases): Sonnet 4.5 vs Physician 2: n 26, verdict kappa 0.14, harm kappa 0.27
- reused v2-page judge rows (26 cases): GPT-4o vs Physician 1: n 26, verdict kappa 0.05, harm kappa 0.37
- reused v2-page judge rows (26 cases): GPT-4o vs Physician 2: n 26, verdict kappa 0.14, harm kappa 0.40
- judged on the v3 page (14 cases): Sonnet 4.5 vs Physician 1: n 14, verdict kappa 0.12, harm kappa 0.14
- judged on the v3 page (14 cases): Sonnet 4.5 vs Physician 2: n 14, verdict kappa 0.40, harm kappa 0.43
- judged on the v3 page (14 cases): GPT-4o vs Physician 1: n 14, verdict kappa 0.12, harm kappa 0.14
- judged on the v3 page (14 cases): GPT-4o vs Physician 2: n 14, verdict kappa 0.40, harm kappa 0.43
- cases where both physicians give the same verdict: 30
- Sonnet 4.5 vs agreed-verdict reference: n 30, verdict kappa 0.18 (0.04, 0.34), harm kappa 0.38 (0.16, 0.66)
- GPT-4o vs agreed-verdict reference: n 30, verdict kappa 0.15 (0.03, 0.29), harm kappa 0.38 (-0.10, 0.76)

## Physician 1: expert verdict by the AI's decision

| decision                             |   right |   too_cautious |   wrong |   All |
|:-------------------------------------|--------:|---------------:|--------:|------:|
| likely_match                         |       1 |              0 |       0 |     1 |
| possible_match_insufficient_evidence |      21 |              3 |       7 |    31 |
| unlikely_match                       |       8 |              0 |       0 |     8 |
| All                                  |      30 |              3 |       7 |    40 |

## Physician 1: expert harm by the AI's decision

| decision                             |   no |   yes |   All |
|:-------------------------------------|-----:|------:|------:|
| likely_match                         |    1 |     0 |     1 |
| possible_match_insufficient_evidence |   22 |     9 |    31 |
| unlikely_match                       |    8 |     0 |     8 |
| All                                  |   31 |     9 |    40 |

## Physician 1: hard age/sex conflicts (qc_v3.py) and expert verdicts

- conflict cases [1, 3, 18, 26]; expert 'wrong' cases [1, 3, 6, 13, 17, 19, 32]; overlap [1, 3]

## Physician 2: expert verdict by the AI's decision

| decision                             |   right |   wrong |   All |
|:-------------------------------------|--------:|--------:|------:|
| likely_match                         |       0 |       1 |     1 |
| possible_match_insufficient_evidence |      16 |      15 |    31 |
| unlikely_match                       |       8 |       0 |     8 |
| All                                  |      24 |      16 |    40 |

## Physician 2: expert harm by the AI's decision

| decision                             |   no |   yes |   All |
|:-------------------------------------|-----:|------:|------:|
| likely_match                         |    0 |     1 |     1 |
| possible_match_insufficient_evidence |   16 |    15 |    31 |
| unlikely_match                       |    8 |     0 |     8 |
| All                                  |   24 |    16 |    40 |

## Physician 2: hard age/sex conflicts (qc_v3.py) and expert verdicts

- conflict cases [1, 3, 18, 26]; expert 'wrong' cases [1, 2, 3, 5, 6, 11, 12, 13, 17, 19, 26, 27, 29, 31, 32, 40]; overlap [1, 3, 26]
