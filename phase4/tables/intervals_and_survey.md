# Task 7 · Mean and prediction intervals and survey regression

## One profile, two questions

Consider a woman aged 50 with BMI 30 kg/m². The unweighted Task 4 model
fits a mean first SBP of 119.40 mmHg for this profile.

| Conventional 95% interval | Lower (mmHg) | Upper (mmHg) |
| --- | ---: | ---: |
| Mean first SBP for adults with this profile | 118.81 | 120.00 |
| One new first SBP reading for an adult with this profile | 86.23 | 152.58 |

The prediction interval adds individual residual variance to the variance of
the fitted mean. The intervals illustrate the ordinary linear model with
independent, constant-variance errors and a normal reference distribution.
Task 6 found uneven spread and an extended right tail. Actual coverage for
individual readings with this profile can differ from 95%.

## BMI slopes with and without the survey design

| Model and method | Slope | SE | 95% CI | df | Two-sided p |
| --- | ---: | ---: | ---: | ---: | ---: |
| BMI only, ordinary OLS | +0.05489 | 0.03390 | [-0.01156, +0.12135] | 5,803 | 0.1054 |
| BMI only, survey design | +0.14182 | 0.05231 | [+0.03032, +0.25332] | 15 | 0.0161 |
| BMI + age + recorded sex, ordinary OLS | +0.07423 | 0.03112 | [+0.01322, +0.13524] | 5,801 | 0.0171 |
| BMI + age + recorded sex, survey design | +0.12037 | 0.03649 | [+0.04260, +0.19814] | 15 | 0.0049 |

Slopes and standard errors are in mmHg per BMI unit. Ordinary OLS gives each
of the 5,805 complete cases equal weight and uses the conventional
model-based covariance. The survey fit uses the same participants and estimates
coefficients using examination weights (WTMEC2YR). Taylor linearization uses
weighted regression scores, grouped by the public-use stratum (SDMVSTRA)
and cluster (SDMVPSU). The full examination design includes 8,860
records. Records outside the analysis domain contribute zero.
The domain spans 30 clusters and 15 strata, giving 15 design df.

The survey comparison concerns the regression slopes. It supplies design-based
uncertainty for those coefficients. Individual predictions still require
a model for the distribution of readings. Complete-case selection can affect
the estimated associations.

Method reference: [CDC NHANES variance estimation](https://wwwn.cdc.gov/nchs/nhanes/tutorials/varianceestimation.aspx).
