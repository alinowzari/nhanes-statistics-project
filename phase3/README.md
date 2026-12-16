# Phase 3 · Sampling, estimation and inference

## Tasks

1. Confirm the starting point and choose the Phase 3 question.
   - [x] Rebuild the Phase 1–2 cohort and reproduce the baseline.
   - [x] Choose the BMI question and identify the supporting age comparison.
2. [x] Simulate the sampling distribution of average first SBP and explain its standard error.
3. [x] Estimate mean first SBP and the proportion with first SBP ≥130 mmHg with NHANES survey-based confidence intervals.
4. [x] Test and estimate the difference in threshold proportions between BMI groups.
5. [x] Compare mean first SBP across the three age groups with an overall ANOVA, a survey-adjusted test, and three pairwise comparisons.
6. [x] Bootstrap the 95th percentile of first SBP and compare with a standard rank-based interval.
7. [ ] Complete the [verification and release checklist](task7-plan.md).
   - [x] Independently check the calculations and plan the report.
   - [x] Write and verify [the Phase 3 report](../reports/phase3.pdf).
   - [ ] Tag the finished version and prepare both submissions.

## Task 1 · Verified baseline

The three raw XPT files matched the Phase 2 audit hashes. The shared loader reconstructed 6,064 examined adults aged 20 or older. Excluding 259 adults missing BMI, first SBP or both left 5,805 unique complete cases.

| Quantity | Raw estimate | MEC-weighted estimate |
| --- | ---: | ---: |
| Mean first SBP | 123.02 mmHg | 121.22 mmHg |
| Proportion with first SBP ≥130 mmHg | 31.30% (1,817/5,805) | 27.06% |
| Proportion with first SBP ≥130 mmHg, BMI <30 | 30.41% (1,043/3,430) | 25.15% |
| Proportion with first SBP ≥130 mmHg, BMI ≥30 | 32.59% (774/2,375) | 29.92% |

The raw BMI gap is +2.181310 percentage points. The weighted gap is +4.772589 percentage points. Both differences use BMI ≥30 minus BMI <30 and were computed before rounding. These are baseline point estimates. Tasks 3–5 give the corresponding intervals and tests.

The examination weights are stored per person as `WTMEC2YR` in `DEMO_L.XPT`. The threshold estimate divides the weight sum of participants with first SBP ≥130 mmHg by the total weight in the same group.

| Group | Weight sum at or above 130 mmHg | Total weight sum |
| --- | ---: | ---: |
| All complete cases | 63,660,569.84 | 235,252,545.96 |
| BMI <30 | 35,421,989.13 | 140,866,908.88 |
| BMI ≥30 | 28,238,580.71 | 94,385,637.08 |

Reproduce these calculations from the repository root with Python and the project dependencies installed.

```sh
python - <<'PY'
import numpy as np
from src.cohort import load_analytical_cohort

cohort, adults, _ = load_analytical_cohort()
assert len(adults) == 6064 and len(cohort) == 5805 and cohort.SEQN.is_unique
reading = cohort["BPXOSY1"]
at_threshold = reading >= 130
weights = cohort["WTMEC2YR"]
assert at_threshold.sum() == 1817
bmi_ge_30 = cohort["BMXBMI"] >= 30
print(f"Mean SBP: {reading.mean():.2f} raw, {np.average(reading, weights=weights):.2f} weighted mmHg")
for label, group in (
    ("All complete cases", reading.notna()),
    ("BMI <30", ~bmi_ge_30),
    ("BMI ≥30", bmi_ge_30),
):
    event_weight = weights[group & at_threshold].sum()
    total_weight = weights[group].sum()
    print(
        f"{label}: {at_threshold[group].sum():,}/{group.sum():,} = {at_threshold[group].mean():.2%} raw, "
        f"{event_weight:,.2f}/{total_weight:,.2f} = {event_weight / total_weight:.2%} weighted"
    )
PY
```

## Phase 3 research question and hypotheses

**Main question.** Among civilian, noninstitutionalized US adults aged 20 or older, how much does the proportion with a first systolic blood pressure reading of at least 130 mmHg differ between people with BMI ≥30 kg/m² and people with BMI <30 kg/m²?

- **Population and outcome.** Civilian, noninstitutionalized US adults aged 20 or older. Use the first recorded systolic reading, `BPXOSY1`. Interpret estimates in light of complete-case selection and the single-reading measurement.
- **Two target quantities.** The population mean first SBP and the population proportion whose first SBP is at least 130 mmHg. Estimate them using MEC-weighted means of the reading and the threshold indicator, respectively.
- **BMI hypothesis.** Compare the proportion in the BMI ≥30 group with the proportion in the BMI <30 group. The null says the difference is zero. The two-sided alternative says it differs from zero. These are unpaired groups. Use the survey design for the covariance of the group estimates and report the difference in percentage points with a confidence interval.
- **Supporting age comparison.** Compare mean first SBP in ages 20–39, 40–59 and 60+ for the multi-group requirement. The null says all three means are equal. The alternative says at least one differs. Use a one-factor comparison and make population claims using survey-based uncertainty. Check spread and unusual observations within each group. Distinguish the overall test from any pairwise follow-up.
- **Analysis choices.** Use 95% confidence intervals and 0.05 as the significance level for each planned test. The observed Phase 1–2 patterns motivated these unadjusted comparisons. Report their magnitudes and discuss potential confounding.
- **Simulation and bootstrap.** Use fixed seeds and document the sampling mechanism. For the classroom bootstrap, compare the unweighted percentile interval for the 95th percentile of SBP with a rank-based interval for the same quantity.

## Task 2 · Sampling distribution of mean first SBP

From the repository root, run Task 2 with the project virtual environment.

```sh
.venv/bin/python -m phase3.src.sampling_distribution
```

The script also works by path with the same interpreter. In VS Code, select
`.venv/bin/python` if this checkout already has an interpreter selected.

Each histogram shows the means from 5,000 samples drawn with replacement from
the 5,805 observed first SBP readings. Each draw gives every recorded participant
the same probability. The spread of the simulated means estimates the standard
error for that sampling exercise. Under independent draws, the theoretical
standard error is the cohort SD divided by the square root of the sample size.
The population estimates in Task 3 use the NHANES survey design.

See the [generated summary table](tables/sampling_distribution.md) and
[sampling-distribution figure](figures/sbp_sampling_distribution.png).

## Task 3 · Survey-based population estimates

From the repository root, run the analysis with the project virtual environment.

```sh
.venv/bin/python -m phase3.src.population_intervals
```

The analysis defines the design using all examined participants, then uses the
verified adult complete cases as the analysis domain. The MEC weights determine
the point estimates. Taylor linearization uses the strata and primary sampling
units to estimate their standard errors. A t multiplier based on 15 design
degrees of freedom converts those standard errors to 95% confidence intervals.

For example, the weighted threshold proportion is 27.06%. Its survey
standard error is about 0.87 percentage points. The 95% multiplier of 2.13
gives a margin of about 1.85 percentage points, producing an interval from
25.21% to 28.91%.

See the [generated estimates and confidence intervals](tables/population_intervals.md).

## Task 4 · Compare the BMI groups

From the repository root, run the BMI comparison with the project virtual environment.

```sh
.venv/bin/python -m phase3.src.bmi_comparison
```

Estimate the survey-weighted threshold proportion in each BMI group, then
subtract BMI <30 from BMI ≥30. Calculate the standard error of that gap using
the groups' joint variation across sampling clusters. Apply the two-sided
survey Wald t test against a gap of zero and report the 95% confidence
interval in percentage points.

See the [generated BMI group comparison](tables/bmi_comparison.md).

## Task 5 · Compare the age groups

From the repository root, run the age comparison with the project virtual environment.

```sh
.venv/bin/python -m phase3.src.age_comparison
```

Check the raw spreads and distributions, then use Welch's ANOVA for the
unweighted comparison. Estimate the three group means with the NHANES
examination weights. Use their shared survey covariance for the overall
Wald F test and for the three pairwise contrasts. The contrasts use
Bonferroni-adjusted p-values and simultaneous 95% confidence intervals.

See the [age-group comparison](tables/age_comparison.md) and the
[plot of weighted means and pointwise 95% intervals](figures/age_sbp_intervals.png).

## Task 6 · Bootstrap the 95th percentile

From the repository root, run the percentile comparison with the project's virtual environment.

```sh
.venv/bin/python -m phase3.src.percentile_bootstrap
```

Resample the complete-case first SBP readings with replacement 5,000 times,
calculate the 95th percentile each time, and use the middle 95% of the
replicate estimates as the bootstrap interval. Compare it with an interval
based on two binomial ranks in the original sorted readings. Both intervals
use the same unweighted classroom sampling model.

See the [generated percentile comparison](tables/percentile_bootstrap.md).

## Task 7 · Verify the generated results

From the repository root, after obtaining the three XPT files as described in
[data/README.md](../data/README.md), run the following in order. The independent
Welch check needs SciPy 1.16 or newer for `equal_var=False`. The verified run used
Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1 and Matplotlib 3.11.2.

```sh
(
  set -e
  for analysis in sampling_distribution population_intervals bmi_comparison age_comparison percentile_bootstrap verify_results
  do
    .venv/bin/python -m "phase3.src.$analysis"
  done
)
```

The last command checks the Phase 2 hashes, reconstructs the sample independently,
and compares recalculated results with displayed numbers. It also prints the
weighted age composition of each BMI group for the discussion of confounding.
See the [report outline and remaining steps](task7-plan.md).

## Build the report

The editable LaTeX source is in [`phase3/reports/phase3.tex`](reports/phase3.tex).
With Tectonic installed, run from the repository root.

```sh
(cd phase3/reports && tectonic --outdir ../../reports phase3.tex)
```

The build uses the sampling and age-group figures from Tasks 2 and 5. It writes
`reports/phase3.pdf`. If the analysis changes, regenerate the outputs and verify
the values in the LaTeX tables before building a new PDF.
