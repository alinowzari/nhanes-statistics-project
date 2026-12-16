# Sampling distribution of mean first SBP

For each sample size, 5,000 samples were drawn with replacement from the
5,805 observed first SBP readings, giving every participant an equal
chance per draw. NumPy generator seed: 2026. Each sample contributes one mean.

The empirical reference distribution has mean 123.017 mmHg and SD
18.466 mmHg (denominator N). Its theoretical standard error for n
independent draws with replacement is 18.466/sqrt(n) mmHg. The
simulated standard error is the sample SD across the 5,000 replicated means.

| Sample size | Average of sample means (mmHg) | Simulated SE (mmHg) | Theoretical SE (mmHg) |
| ---: | ---: | ---: | ---: |
| 50 | 123.028 | 2.600 | 2.611 |
| 200 | 123.045 | 1.301 | 1.306 |

The simulated SE at n = 200 is 50.0%
of the SE at n = 50. The theoretical ratio is 50%. The dashed line
marks the cohort mean, and both panels use the same axes and bin boundaries.
These standard errors apply to the equal-probability simulation. Population
inference will use the NHANES survey design in Task 3.

![Sampling distributions of mean first SBP at n = 50 and n = 200](../figures/sbp_sampling_distribution.png)
