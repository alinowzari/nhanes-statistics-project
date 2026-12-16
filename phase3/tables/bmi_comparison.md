# Task 4 · First SBP threshold by BMI group

The outcome is a first systolic blood pressure reading of at least 130 mmHg.
The comparison uses adults aged 20 or older with both BMI and first SBP
recorded in NHANES August 2021–August 2023.

| BMI group (kg/m²) | Adults | At or above 130 mmHg | Raw proportion | MEC-weighted proportion |
| --- | ---: | ---: | ---: | ---: |
| BMI <30 | 3,430 | 1,043 | 30.41% | 25.15% |
| BMI ≥30 | 2,375 | 774 | 32.59% | 29.92% |

The raw difference is **+2.18 percentage points**.
The weighted contrast below subtracts BMI <30 from BMI ≥30, before rounding.

| Weighted difference | Design SE | 95% confidence interval | Test statistic | Two-sided p-value |
| ---: | ---: | ---: | ---: | ---: |
| +4.77 percentage points | 1.426 percentage points | +1.73 to +7.81 percentage points | t(15) = 3.347 | 0.0044 |

The null hypothesis is that the two population proportions are equal. The
two-sided alternative is that they differ, with a significance level of
0.05. The groups contain distinct participants. Both can be represented
in the same sampling clusters. We subtract the groups' Taylor-linearized
contributions before aggregating by cluster and stratum. This accounts for
covariance between the estimates. The resulting Wald t test assumes the
linearized contrast has an approximately t-distributed standardized error
with 15 design degrees of freedom (30 PSUs across 15 strata).

The association is unadjusted. Age and other factors can differ between the
BMI groups. The threshold applies to one recorded first SBP reading, and the
estimates depend on which participants had both measurements available.

Methods: [CDC NHANES variance estimation](https://wwwn.cdc.gov/nchs/nhanes/tutorials/varianceestimation.aspx)
and [SAS survey-based difference of proportions](https://support.sas.com/documentation/onlinedoc/stat/142/surveyfreq.pdf#page=73).
