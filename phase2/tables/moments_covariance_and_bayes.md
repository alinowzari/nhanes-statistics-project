# Phase 2 empirical moments, covariance, and Bayes' theorem

## Task 7 — First systolic blood pressure

For a participant drawn uniformly from the 5,805 adults, the empirical
mean is the average reading and the empirical variance is the average squared
deviation from that mean. Both use the full cohort size as the denominator.

| Empirical moment | Value |
|---|---:|
| Mean | 123.02 mmHg |
| Variance | 340.98 mmHg² |
| Standard deviation | 18.47 mmHg |

## Task 8 — Covariance of BMI and first systolic blood pressure

Each row uses the group's own mean BMI and mean SBP. Covariance is the average
product of the paired deviations from those means, dividing by the group size.
These are unweighted empirical covariances.

| Group | Participants | Empirical covariance (kg/m² × mmHg) |
|---|---:|---:|
| All adults | 5,805 | 2.81 |
| Age 20–39 | 1,482 | 11.64 |
| Age 40–59 | 1,668 | 9.24 |
| Age 60+ | 2,655 | -5.87 |

![Scatterplots of BMI and first SBP overall and by age group](../figures/bmi_sbp_scatter.png)

## Task 9 — Bayes' theorem

A is BMI ≥ 30 kg/m² and B is first SBP ≥ 130 mmHg. The Bayes estimate is
P(B given A) × P(A) ÷ P(B). The direct check is P(A and B) ÷ P(B).
Calculations use the full precision of the joint probabilities.

| Estimate | P(A) | P(B) | P(B given A) | P(A given B), Bayes | P(A given B), direct |
|---|---:|---:|---:|---:|---:|
| Raw | 40.91% | 31.30% | 32.59% | 42.60% | 42.60% |
| Survey-weighted | 40.12% | 27.06% | 29.92% | 44.36% | 44.36% |
