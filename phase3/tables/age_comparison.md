# Task 5 · Mean first SBP by age group

The null hypothesis is that all three population means are equal. The alternative
is that at least one differs. This supporting analysis uses the same adult
complete-case cohort and a significance level of 0.05.

## Group estimates

All readings, means, standard deviations (SDs), standard errors (SEs), and
intervals shown in the tables are in mmHg where applicable.

| Age (years) | Participants | Raw mean | Raw SD | MEC-weighted mean | Design SE | Pointwise 95% CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20–39 | 1,482 | 113.42 | 12.60 | 113.51 | 0.487 | 112.47 to 114.54 |
| 40–59 | 1,668 | 121.38 | 16.73 | 121.44 | 0.455 | 120.47 to 122.41 |
| 60+ | 2,655 | 129.40 | 19.69 | 129.66 | 0.597 | 128.38 to 130.93 |

![Weighted means with pointwise 95% intervals](../figures/age_sbp_intervals.png)

## Assumptions and unweighted ANOVA

| Age (years) | Raw median | Raw range | Raw skewness | Outside 1.5×IQR fences |
| --- | ---: | ---: | ---: | ---: |
| 20–39 | 112 | 78–168 | 0.54 | 20 |
| 40–59 | 120 | 80–210 | 0.88 | 41 |
| 60+ | 127 | 75–225 | 0.72 | 54 |

Raw spreads grow with age and all three distributions have right tails.
The Brown–Forsythe diagnostic for equal spreads gives F = 112.61
and p = 1.04e-48 under the independent-observation assumption.
Welch's one-way ANOVA allows unequal variances and gives
F(2, 3672.46) = 507.68, p = 2.16e-195.
The unweighted mean difference for ages 60+ minus ages 20–39 is
+15.98 mmHg (Welch interval with Bonferroni adjustment for three
pairs, 95% family confidence, +14.78 to +17.19 mmHg).
The large groups support the approximation for their means despite individual
right skew. Welch's result is an unweighted classroom comparison under
independent-observation assumptions. The population tests below account for
participants sampled in the same cluster. All valid readings contribute.

## Survey-adjusted overall test

Taylor linearization supplies the joint covariance of the three weighted means
using 30 primary sampling units in 15 strata (design df = 15).
The small-sample-adjusted Wald test jointly compares both older groups with
the youngest group. It gives **F(2, 14) =
416.96, p = 3.34e-13**. This tests whether there is a difference
among the means. The following contrasts locate the differences.

## Survey-weighted pairwise comparisons

| Comparison (years) | Mean difference (mmHg) | Simultaneous 95% CI (mmHg) | Adjusted p-value |
| --- | ---: | ---: | ---: |
| 40–59 minus 20–39 | +7.93 | +6.61 to +9.25 | 1.97e-10 |
| 60+ minus 20–39 | +16.15 | +14.44 to +17.86 | 2.88e-13 |
| 60+ minus 40–59 | +8.22 | +6.07 to +10.36 | 9.81e-08 |

Bonferroni adjustment controls the family-wise error rate for the three
two-sided comparisons. It widens each interval and multiplies each
unadjusted p-value by three, capped at one. The comparisons use the first
recorded SBP and reflect unadjusted age-group associations. Complete-case
selection can affect population estimates.

Methods: [CDC NHANES variance estimation](https://wwwn.cdc.gov/nchs/nhanes/tutorials/varianceestimation.aspx),
[Stata survey Wald adjustment](https://www.stata.com/manuals14/rtest.pdf#page=6),
and [SciPy Welch ANOVA reference](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.f_oneway.html).
