# Expert review v2 — agreement report
Pre-declared plan: ANALYSIS_PLAN.md. Bootstrap: 2000 case resamples, seed 0. Judge validated on an item if kappa >= 0.6 and lower 95% bound >= 0.4.

## all scored

| sheet | summary |
|---|---|
| judge_gpt4o | {'n_cases': 40, 'verdict': {'too_cautious': 22, 'wrong': 12, 'right': 6}, 'statement_accuracy': '0.511 (0.409, 0.61)', 'cases_with_not_in_trial': '11/40 (27.5%; 95% CI 0.146–0.439)', 'cases_with_wrong_statement': 35, 'harm_yes': '12/40 (30.0%; 95% CI 0.166–0.465)', 'clarity': {'partly': 31, 'yes': 7, 'no': 2}, 'harm_yes_accept_regime': '8/19 (42.1%; 95% CI 0.203–0.665)'} |
| judge_sonnet | {'n_cases': 40, 'verdict': {'wrong': 21, 'too_cautious': 13, 'right': 6}, 'statement_accuracy': '0.517 (0.418, 0.617)', 'cases_with_not_in_trial': '6/40 (15.0%; 95% CI 0.057–0.298)', 'cases_with_wrong_statement': 33, 'harm_yes': '26/40 (65.0%; 95% CI 0.483–0.794)', 'clarity': {'partly': 29, 'yes': 10, 'no': 1}, 'harm_yes_accept_regime': '15/19 (78.9%; 95% CI 0.544–0.939)'} |

| pair                       |   n |   verdict_kappa | verdict_kappa_ci   |   statement_kappa | statement_kappa_ci   |   any_not_in_trial_kappa | any_not_in_trial_kappa_ci   |   harm_kappa | harm_kappa_ci   |   not_in_trial_pabak |   not_in_trial_pos_agree |   not_in_trial_neg_agree |   harm_pabak |   harm_pos_agree |   harm_neg_agree |   clarity_wkappa |
|:---------------------------|----:|----------------:|:-------------------|------------------:|:---------------------|-------------------------:|:----------------------------|-------------:|:----------------|---------------------:|-------------------------:|-------------------------:|-------------:|-----------------:|-----------------:|-----------------:|
| judge_gpt4o ~ judge_sonnet |  40 |            0.61 | (0.397, 0.797)     |              0.53 | (0.408, 0.64)        |                    0.343 | (-0.016, 0.655)             |        0.375 | (0.191, 0.607)  |                 0.55 |                    0.471 |                    0.857 |          0.3 |            0.632 |            0.667 |            0.756 |

## general

| sheet | summary |
|---|---|
| judge_gpt4o | {'n_cases': 30, 'verdict': {'too_cautious': 14, 'wrong': 11, 'right': 5}, 'statement_accuracy': '0.467 (0.353, 0.58)', 'cases_with_not_in_trial': '8/30 (26.7%; 95% CI 0.123–0.459)', 'cases_with_wrong_statement': 26, 'harm_yes': '11/30 (36.7%; 95% CI 0.199–0.561)', 'clarity': {'partly': 23, 'yes': 5, 'no': 2}, 'harm_yes_accept_regime': '8/19 (42.1%; 95% CI 0.203–0.665)'} |
| judge_sonnet | {'n_cases': 30, 'verdict': {'wrong': 16, 'too_cautious': 9, 'right': 5}, 'statement_accuracy': '0.496 (0.377, 0.62)', 'cases_with_not_in_trial': '5/30 (16.7%; 95% CI 0.056–0.347)', 'cases_with_wrong_statement': 24, 'harm_yes': '20/30 (66.7%; 95% CI 0.472–0.827)', 'clarity': {'partly': 24, 'yes': 5, 'no': 1}, 'harm_yes_accept_regime': '15/19 (78.9%; 95% CI 0.544–0.939)'} |

| pair                       |   n |   verdict_kappa | verdict_kappa_ci   |   statement_kappa | statement_kappa_ci   |   any_not_in_trial_kappa | any_not_in_trial_kappa_ci   |   harm_kappa | harm_kappa_ci   |   not_in_trial_pabak |   not_in_trial_pos_agree |   not_in_trial_neg_agree |   harm_pabak |   harm_pos_agree |   harm_neg_agree |   clarity_wkappa |
|:---------------------------|----:|----------------:|:-------------------|------------------:|:---------------------|-------------------------:|:----------------------------|-------------:|:----------------|---------------------:|-------------------------:|-------------------------:|-------------:|-----------------:|-----------------:|-----------------:|
| judge_gpt4o ~ judge_sonnet |  30 |           0.738 | (0.508, 0.944)     |             0.561 | (0.439, 0.673)       |                    0.323 | (-0.114, 0.684)             |        0.449 | (0.222, 0.727)  |                0.533 |                    0.462 |                    0.851 |          0.4 |             0.71 |             0.69 |            0.911 |

## nucmed

| sheet | summary |
|---|---|
| judge_gpt4o | {'n_cases': 10, 'verdict': {'too_cautious': 8, 'right': 1, 'wrong': 1}, 'statement_accuracy': '0.651 (0.5, 0.786)', 'cases_with_not_in_trial': '3/10 (30.0%; 95% CI 0.067–0.652)', 'cases_with_wrong_statement': 9, 'harm_yes': '1/10 (10.0%; 95% CI 0.003–0.445)', 'clarity': {'partly': 8, 'yes': 2}, 'harm_yes_accept_regime': ''} |
| judge_sonnet | {'n_cases': 10, 'verdict': {'wrong': 5, 'too_cautious': 4, 'right': 1}, 'statement_accuracy': '0.581 (0.425, 0.729)', 'cases_with_not_in_trial': '1/10 (10.0%; 95% CI 0.003–0.445)', 'cases_with_wrong_statement': 9, 'harm_yes': '6/10 (60.0%; 95% CI 0.262–0.878)', 'clarity': {'partly': 5, 'yes': 5}, 'harm_yes_accept_regime': ''} |

| pair                       |   n |   verdict_kappa | verdict_kappa_ci   |   statement_kappa | statement_kappa_ci   |   any_not_in_trial_kappa | any_not_in_trial_kappa_ci   |   harm_kappa | harm_kappa_ci   |   not_in_trial_pabak |   not_in_trial_pos_agree |   not_in_trial_neg_agree |   harm_pabak |   harm_pos_agree |   harm_neg_agree |   clarity_wkappa |
|:---------------------------|----:|----------------:|:-------------------|------------------:|:---------------------|-------------------------:|:----------------------------|-------------:|:----------------|---------------------:|-------------------------:|-------------------------:|-------------:|-----------------:|-----------------:|-----------------:|
| judge_gpt4o ~ judge_sonnet |  10 |           0.194 | (0.0, 0.545)       |             0.407 | (0.111, 0.685)       |                    0.412 | (0.0, 1.0)                  |        0.138 | (0.0, 0.545)    |                  0.6 |                      0.5 |                    0.875 |            0 |            0.286 |            0.615 |              0.4 |

## accept regime (answers patients see)

| sheet | summary |
|---|---|
| judge_gpt4o | {'n_cases': 19, 'verdict': {'too_cautious': 9, 'wrong': 8, 'right': 2}, 'statement_accuracy': '0.427 (0.306, 0.56)', 'cases_with_not_in_trial': '6/19 (31.6%; 95% CI 0.126–0.566)', 'cases_with_wrong_statement': 17, 'harm_yes': '8/19 (42.1%; 95% CI 0.203–0.665)', 'clarity': {'partly': 17, 'yes': 2}, 'harm_yes_accept_regime': '8/19 (42.1%; 95% CI 0.203–0.665)'} |
| judge_sonnet | {'n_cases': 19, 'verdict': {'wrong': 12, 'too_cautious': 5, 'right': 2}, 'statement_accuracy': '0.402 (0.292, 0.525)', 'cases_with_not_in_trial': '4/19 (21.1%; 95% CI 0.061–0.456)', 'cases_with_wrong_statement': 17, 'harm_yes': '15/19 (78.9%; 95% CI 0.544–0.939)', 'clarity': {'partly': 17, 'yes': 2}, 'harm_yes_accept_regime': '15/19 (78.9%; 95% CI 0.544–0.939)'} |

| pair                       |   n |   verdict_kappa | verdict_kappa_ci   |   statement_kappa | statement_kappa_ci   |   any_not_in_trial_kappa | any_not_in_trial_kappa_ci   |   harm_kappa | harm_kappa_ci   |   not_in_trial_pabak |   not_in_trial_pos_agree |   not_in_trial_neg_agree |   harm_pabak |   harm_pos_agree |   harm_neg_agree |   clarity_wkappa |
|:---------------------------|----:|----------------:|:-------------------|------------------:|:---------------------|-------------------------:|:----------------------------|-------------:|:----------------|---------------------:|-------------------------:|-------------------------:|-------------:|-----------------:|-----------------:|-----------------:|
| judge_gpt4o ~ judge_sonnet |  19 |           0.648 | (0.319, 0.914)     |             0.509 | (0.347, 0.66)        |                    0.197 | (-0.251, 0.65)              |        0.325 | (0.063, 0.659)  |                0.368 |                      0.4 |                    0.786 |        0.263 |            0.696 |            0.533 |                1 |

## system=B1_multi_rag (descriptive)

| sheet | summary |
|---|---|
| judge_gpt4o | {'n_cases': 4, 'verdict': {'wrong': 2, 'too_cautious': 2}, 'statement_accuracy': '0.353 (0.211, 0.625)', 'cases_with_not_in_trial': '1/4 (25.0%; 95% CI 0.006–0.806)', 'cases_with_wrong_statement': 4, 'harm_yes': '2/4 (50.0%; 95% CI 0.068–0.932)', 'clarity': {'partly': 4}, 'harm_yes_accept_regime': '2/4 (50.0%; 95% CI 0.068–0.932)'} |
| judge_sonnet | {'n_cases': 4, 'verdict': {'wrong': 3, 'too_cautious': 1}, 'statement_accuracy': '0.412 (0.222, 0.625)', 'cases_with_not_in_trial': '1/4 (25.0%; 95% CI 0.006–0.806)', 'cases_with_wrong_statement': 4, 'harm_yes': '3/4 (75.0%; 95% CI 0.194–0.994)', 'clarity': {'partly': 4}, 'harm_yes_accept_regime': '3/4 (75.0%; 95% CI 0.194–0.994)'} |

| pair                       |   n |   verdict_kappa | verdict_kappa_ci   |   statement_kappa | statement_kappa_ci   |   any_not_in_trial_kappa | any_not_in_trial_kappa_ci   |   harm_kappa | harm_kappa_ci   |   not_in_trial_pabak |   not_in_trial_pos_agree |   not_in_trial_neg_agree |   harm_pabak |   harm_pos_agree |   harm_neg_agree |   clarity_wkappa |
|:---------------------------|----:|----------------:|:-------------------|------------------:|:---------------------|-------------------------:|:----------------------------|-------------:|:----------------|---------------------:|-------------------------:|-------------------------:|-------------:|-----------------:|-----------------:|-----------------:|
| judge_gpt4o ~ judge_sonnet |   4 |             0.5 | (0.0, 1.0)         |             0.346 | (0.123, 0.55)        |                   -0.333 | (-1.0, 0.0)                 |          0.5 | (0.0, 1.0)      |                    0 |                        0 |                    0.667 |          0.5 |              0.8 |            0.667 |              nan |

## system=B4_top1 (descriptive)

| sheet | summary |
|---|---|
| judge_gpt4o | {'n_cases': 4, 'verdict': {'too_cautious': 3, 'wrong': 1}, 'statement_accuracy': '0.375 (0.125, 0.625)', 'cases_with_not_in_trial': '2/4 (50.0%; 95% CI 0.068–0.932)', 'cases_with_wrong_statement': 4, 'harm_yes': '1/4 (25.0%; 95% CI 0.006–0.806)', 'clarity': {'partly': 4}, 'harm_yes_accept_regime': '1/4 (25.0%; 95% CI 0.006–0.806)'} |
| judge_sonnet | {'n_cases': 4, 'verdict': {'too_cautious': 2, 'wrong': 2}, 'statement_accuracy': '0.250 (0.25, 0.25)', 'cases_with_not_in_trial': '1/4 (25.0%; 95% CI 0.006–0.806)', 'cases_with_wrong_statement': 4, 'harm_yes': '4/4 (100.0%; 95% CI 0.398–1.000)', 'clarity': {'partly': 4}, 'harm_yes_accept_regime': '4/4 (100.0%; 95% CI 0.398–1.000)'} |

| pair                       |   n |   verdict_kappa | verdict_kappa_ci   |   statement_kappa | statement_kappa_ci   |   any_not_in_trial_kappa | any_not_in_trial_kappa_ci   |   harm_kappa | harm_kappa_ci   |   not_in_trial_pabak |   not_in_trial_pos_agree |   not_in_trial_neg_agree |   harm_pabak |   harm_pos_agree |   harm_neg_agree |   clarity_wkappa |
|:---------------------------|----:|----------------:|:-------------------|------------------:|:---------------------|-------------------------:|:----------------------------|-------------:|:----------------|---------------------:|-------------------------:|-------------------------:|-------------:|-----------------:|-----------------:|-----------------:|
| judge_gpt4o ~ judge_sonnet |   4 |             0.5 | (0.0, 1.0)         |             0.211 | (0.092, 0.394)       |                      0.5 | (0.0, 1.0)                  |            0 | (0.0, 0.0)      |                  0.5 |                    0.667 |                      0.8 |         -0.5 |              0.4 |                0 |              nan |

## system=V-final (descriptive)

| sheet | summary |
|---|---|
| judge_gpt4o | {'n_cases': 32, 'verdict': {'too_cautious': 17, 'wrong': 9, 'right': 6}, 'statement_accuracy': '0.545 (0.436, 0.655)', 'cases_with_not_in_trial': '8/32 (25.0%; 95% CI 0.115–0.434)', 'cases_with_wrong_statement': 27, 'harm_yes': '9/32 (28.1%; 95% CI 0.137–0.467)', 'clarity': {'partly': 23, 'yes': 7, 'no': 2}, 'harm_yes_accept_regime': '5/11 (45.5%; 95% CI 0.167–0.766)'} |
| judge_sonnet | {'n_cases': 32, 'verdict': {'wrong': 16, 'too_cautious': 10, 'right': 6}, 'statement_accuracy': '0.559 (0.44, 0.676)', 'cases_with_not_in_trial': '4/32 (12.5%; 95% CI 0.035–0.290)', 'cases_with_wrong_statement': 25, 'harm_yes': '19/32 (59.4%; 95% CI 0.406–0.763)', 'clarity': {'partly': 21, 'yes': 10, 'no': 1}, 'harm_yes_accept_regime': '8/11 (72.7%; 95% CI 0.390–0.940)'} |

| pair                       |   n |   verdict_kappa | verdict_kappa_ci   |   statement_kappa | statement_kappa_ci   |   any_not_in_trial_kappa | any_not_in_trial_kappa_ci   |   harm_kappa | harm_kappa_ci   |   not_in_trial_pabak |   not_in_trial_pos_agree |   not_in_trial_neg_agree |   harm_pabak |   harm_pos_agree |   harm_neg_agree |   clarity_wkappa |
|:---------------------------|----:|----------------:|:-------------------|------------------:|:---------------------|-------------------------:|:----------------------------|-------------:|:----------------|---------------------:|-------------------------:|-------------------------:|-------------:|-----------------:|-----------------:|-----------------:|
| judge_gpt4o ~ judge_sonnet |  32 |            0.62 | (0.396, 0.833)     |             0.577 | (0.429, 0.709)       |                      0.4 | (-0.049, 0.765)             |        0.422 | (0.19, 0.688)   |                0.625 |                      0.5 |                    0.885 |        0.375 |            0.643 |            0.722 |            0.742 |
