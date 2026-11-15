# Phase 2 SBP model diagnostics

## Task 5 and NHANES A2 — Distribution of the number of threshold events

The cohort contains **1,817 of 5,805** first SBP readings at or above
130 mmHg, so the raw
probability used by the model is **p = 0.313006**. The simulation takes
10,000 uniform random subsets of size 50 (seed 2026).
Participants are distinct within each subset. Each new subset starts from the
full cohort.

| Distribution | Mean count | Variance (count squared) |
|---|---:|---:|
| Simulated subsets | 15.648 | 10.774 |
| Binomial | 15.650 | 10.752 |
| Exact hypergeometric | 15.650 | 10.661 |

The subset is 0.86% of the cohort. The largest absolute
difference between the exact and binomial probabilities for a single count is
0.052 percentage points.

![Simulated and model count distributions](../figures/sbp_binomial_counts.png)

## Task 6 and NHANES A3 — Normal approximation for individual SBP readings

The normal model fits unweighted individual readings. Its fitted variance uses
the denominator N (maximum likelihood), consistent with Task 7.

| Diagnostic | Value |
|---|---:|
| Fitted normal mean | 123.02 mmHg |
| Fitted normal SD | 18.47 mmHg |
| Sample median | 121.00 mmHg |
| Adjusted sample skewness | 0.904 |
| Observed range | 75–225 mmHg |
| Tukey fences (1.5 × IQR) | 75.5–167.5 mmHg |
| Readings below lower fence | 2 |
| Readings above upper fence | 132 |
| Observed proportion at or above 160 mmHg | 4.00% |
| Fitted normal probability at or above 160 mmHg | 2.26% |

| Percentile | Observed (mmHg) | Fitted normal (mmHg) |
|---|---:|---:|
| 1% | 88.0 | 80.1 |
| 5% | 98.0 | 92.6 |
| 50% | 121.0 | 123.0 |
| 95% | 156.8 | 153.4 |
| 99% | 180.0 | 166.0 |

![SBP histogram and normal Q–Q plot](../figures/sbp_normal_diagnostics.png)
