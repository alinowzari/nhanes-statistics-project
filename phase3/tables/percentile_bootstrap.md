# Task 6 · Bootstrap interval for the 95th percentile of first SBP

The 95th percentile of the 5,805 unweighted first systolic blood pressure
(SBP) readings is **156.8 mmHg**, using linear interpolation between
adjacent ordered readings. This is a cutoff near the upper 5% of the readings.

| Method | 95% confidence interval (mmHg) | Interval width (mmHg) |
| --- | ---: | ---: |
| Percentile bootstrap | 155.0 to 158.0 | 3.0 |
| Binomial order-statistic interval | 155.0 to 158.0 | 3.0 |

**Bootstrap.** We drew 5,000 samples of 5,805 participants with
replacement and equal selection probabilities (NumPy seed 2026). We
recomputed the 95th percentile in each sample and used the 2.5th and 97.5th
percentiles of those replicate estimates as the interval endpoints.

**Rank interval.** For independent draws from a continuous distribution, the
count below its true 95th percentile is binomial with n = 5,805 and p = 0.95.
The binomial tails select ranks 5,482 and 5,548 in the sorted
readings, with rank 1 as the smallest. The resulting binomial coverage is
95.32% in that continuous model. In this cohort,
25 readings equal the lower rank endpoint
and 22 equal the upper rank endpoint.
Whole-mmHg readings can repeat, so adjacent ranks or different methods can
give the same endpoint.

Both intervals use an independent, equal-weight sampling model for the
classroom comparison. They describe uncertainty about a cutoff under that
model. Task 3 gives the design-based NHANES population intervals.

Method reference: [SAS documentation on rank-based percentile intervals](https://support.sas.com/documentation/cdl/en/procstat/68142/HTML/default/procstat_univariate_details14.htm).
