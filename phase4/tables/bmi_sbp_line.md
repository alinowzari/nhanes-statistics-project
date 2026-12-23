# Task 2 · Correlation and least squares

The scatterplot and ordinary least-squares line use 5,805 adults
with valid BMI and first SBP. Every participant contributes equally.

| Quantity | Result |
| --- | ---: |
| Pearson r | 0.02125 |
| Intercept at BMI zero (mmHg) | 121.385 |
| Fitted difference per BMI unit (mmHg) | +0.05489 |
| Fitted difference per 5 BMI units (mmHg) | +0.274 |
| Fitted mean SBP at BMI 25 (mmHg) | 122.76 |
| Fitted mean SBP at BMI 30 (mmHg) | 123.03 |
| R² | 0.000452 (0.045%) |

The residual is observed first SBP minus fitted first SBP. The line minimizes
the sum of squared residuals. BMI zero lies outside the observed range
(11.1–68.9 kg/m²). The fitted mean at BMI 25 gives the
line a reference point within the sample range.

The near-zero Pearson r describes a weak linear association in this sample.
In simple least squares with an intercept, R² equals Pearson r squared.
The fit summarizes the recorded readings before adjustment and survey weighting.

![BMI and first systolic blood pressure](../figures/bmi_sbp_line.png)
