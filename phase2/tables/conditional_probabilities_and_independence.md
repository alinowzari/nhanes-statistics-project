# Phase 2 conditional probabilities and independence

## Task 3 and NHANES A1 — Probability of first SBP ≥ 130 mmHg within each group

The raw probability divides the number with SBP ≥ 130 mmHg in the group by
the number of participants in the group. The weighted probability divides the
sum of examination weights for those events by the sum of weights in that same
group. Each set of groups describes a separate comparison.

| Grouping variable | Group | Participants | SBP ≥ 130 count | Raw probability | Weighted probability |
|---|---|---:|---:|---:|---:|
| BMI | BMI < 30 | 3,430 | 1,043 | 30.41% | 25.15% |
| BMI | BMI ≥ 30 | 2,375 | 774 | 32.59% | 29.92% |
| Age | 20–39 years | 1,482 | 155 | 10.46% | 10.36% |
| Age | 40–59 years | 1,668 | 448 | 26.86% | 26.53% |
| Age | 60 years or older | 2,655 | 1,214 | 45.73% | 46.39% |
| Sex | Male | 2,619 | 913 | 34.86% | 30.20% |
| Sex | Female | 3,186 | 904 | 28.37% | 24.06% |

## Task 4 — Observed joint probability versus the product of marginal probabilities

For A = BMI ≥ 30 and B = first SBP ≥ 130 mmHg, independence implies
P(A ∩ B) = P(A) × P(B). The observed joint probability and both marginals
are calculated using the same weighting convention within each row. Gaps are
in percentage points and are calculated before rounding.

| Estimate | Observed P(A ∩ B) | P(A) × P(B) under independence | Observed − expected |
|---|---:|---:|---:|
| Raw | 13.33% | 12.81% | +0.53 pp |
| Survey-weighted | 12.00% | 10.86% | +1.15 pp |
