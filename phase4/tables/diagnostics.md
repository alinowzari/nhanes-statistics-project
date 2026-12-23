# Task 6 · Residual diagnostics and influence

Diagnostics concern the unweighted Task 4 model fitted to 5,805 adults.
The plot's reference line in the Q–Q panel is for standard normal quantiles.
All observations remain in the main fit.

![Adjusted model diagnostics](../figures/adjusted_diagnostics.png)

## Mean and spread across the original fitted values

| Fitted quintile | Mean fitted SBP (mmHg) | Mean residual (mmHg) | Residual SD (mmHg) | Log-model residual SD (log units) |
| --- | ---: | ---: | ---: | ---: |
| 1 | 112.04 | -0.81 | 11.88 | 0.1045 |
| 2 | 118.46 | +0.11 | 14.24 | 0.1170 |
| 3 | 123.97 | +0.71 | 16.98 | 0.1325 |
| 4 | 127.97 | +0.52 | 18.62 | 0.1426 |
| 5 | 132.64 | -0.53 | 21.23 | 0.1587 |

The mean residuals show little pooled curvature by fitted quintile. The
residual spread rises substantially, and the right tail is longer than a
normal reference would suggest. Residual skewness is 0.76.
The constant-variance assumption for conventional OLS warrants caution.

## Influence screening

| Cook's distance rank | Residual (mmHg) | Leverage | Cook's distance |
| --- | ---: | ---: | ---: |
| 1 | +85.24 | 0.00131 | 0.00832 |
| 2 | +92.20 | 0.00073 | 0.00541 |
| 3 | +69.37 | 0.00122 | 0.00513 |
| 4 | +75.27 | 0.00103 | 0.00512 |
| 5 | +35.04 | 0.00336 | 0.00363 |

A total of 305 observations exceed the screening
guide of 4/n. This guide flags cases for inspection. The maximum Cook's
distance is 0.00832. In a sensitivity fit excluding only the five
largest values, the BMI slope changes from +0.07423 to
+0.06785 mmHg per BMI unit.

## Alternatives

Use the same fitted-value groups for both sets of spread summaries. The
ratio of highest- to lowest-quintile residual SD falls from
1.79 to
1.52 with a log outcome.
Logging reduces the increase in spread, with an increase still visible.

| Model | Five-fold out-of-fold RMSE (mmHg) |
| --- | ---: |
| Task 4 additive model on original SBP | 16.927 |
| Additive model on log SBP, back-transformed | 16.948 |
| Original SBP with exploratory age × recorded sex term | 16.760 |

The comparison uses the same randomly shuffled participant folds (seed
2026). Log predictions are back-transformed with a smearing correction
calculated from training residuals. This is a within-sample diagnostic
comparison under the unweighted analysis, without a cluster-level validation.

The exploratory interaction checks whether a shared age slope masks different
age trends. It gives age slopes of 0.257 mmHg per
recorded year for males and
0.539 for females.
Keep the Task 4 model on the original mmHg scale for the primary analysis.
The log alternative leaves uneven spread and gives a similar prediction error.
Record the interaction as a sensitivity check and carry the variance concern
forward to the interpretation of intervals and survey-based inference.
