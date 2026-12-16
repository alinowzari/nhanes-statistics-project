"""Compare the NHANES-weighted first SBP threshold proportions by BMI group."""

from pathlib import Path
import sys

from scipy.stats import t


PHASE_DIR = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(PHASE_DIR.parent))

from phase3.src.population_intervals import domain_design, linearized_mean, load_exam_domain, survey_se


ALPHA = 0.05


def main():
    exam = load_exam_domain()
    sbp = exam["BPXOSY1"]
    bmi = exam["BMXBMI"]
    at_threshold = sbp.ge(130).astype(float)
    lower_bmi = at_threshold.where(bmi.lt(30))
    higher_bmi = at_threshold.where(bmi.ge(30))
    lower_share, lower_linearized = linearized_mean(exam, lower_bmi)
    higher_share, higher_linearized = linearized_mean(exam, higher_bmi)

    difference = higher_share - lower_share
    # Form the contrast before computing its variance to account for the shared design.
    difference_se = survey_se(exam, higher_linearized - lower_linearized)
    if difference_se <= 0:
        raise ValueError("The survey contrast must have a positive standard error.")
    psus, strata, df = domain_design(exam, sbp.notna())
    test_stat = difference / difference_se
    p_value = 2 * t.sf(abs(test_stat), df)
    half_width = t.ppf(1 - ALPHA / 2, df) * difference_se

    output = PHASE_DIR / "tables" / "bmi_comparison.md"
    output.parent.mkdir(exist_ok=True)
    output.write_text(
        f"""# Task 4 · First SBP threshold by BMI group

The outcome is a first systolic blood pressure reading of at least 130 mmHg.
The comparison uses adults aged 20 or older with both BMI and first SBP
recorded in NHANES August 2021–August 2023.

| BMI group (kg/m²) | Adults | At or above 130 mmHg | Raw proportion | MEC-weighted proportion |
| --- | ---: | ---: | ---: | ---: |
| BMI <30 | {lower_bmi.count():,} | {lower_bmi.sum():,.0f} | {lower_bmi.mean():.2%} | {lower_share:.2%} |
| BMI ≥30 | {higher_bmi.count():,} | {higher_bmi.sum():,.0f} | {higher_bmi.mean():.2%} | {higher_share:.2%} |

The raw difference is **{100 * (higher_bmi.mean() - lower_bmi.mean()):+.2f} percentage points**.
The weighted contrast below subtracts BMI <30 from BMI ≥30, before rounding.

| Weighted difference | Design SE | 95% confidence interval | Test statistic | Two-sided p-value |
| ---: | ---: | ---: | ---: | ---: |
| {100 * difference:+.2f} percentage points | {100 * difference_se:.3f} percentage points | {100 * (difference - half_width):+.2f} to {100 * (difference + half_width):+.2f} percentage points | t({df}) = {test_stat:.3f} | {p_value:.4f} |

The null hypothesis is that the two population proportions are equal. The
two-sided alternative is that they differ, with a significance level of
{ALPHA:.2f}. The groups contain distinct participants. Both can be represented
in the same sampling clusters. We subtract the groups' Taylor-linearized
contributions before aggregating by cluster and stratum. This accounts for
covariance between the estimates. The resulting Wald t test assumes the
linearized contrast has an approximately t-distributed standardized error
with {df} design degrees of freedom ({psus} PSUs across {strata} strata).

The association is unadjusted. Age and other factors can differ between the
BMI groups. The threshold applies to one recorded first SBP reading, and the
estimates depend on which participants had both measurements available.

Methods: [CDC NHANES variance estimation](https://wwwn.cdc.gov/nchs/nhanes/tutorials/varianceestimation.aspx)
and [SAS survey-based difference of proportions](https://support.sas.com/documentation/onlinedoc/stat/142/surveyfreq.pdf#page=73).
""",
        encoding="utf-8",
    )
    print(output.relative_to(PHASE_DIR.parent))


if __name__ == "__main__":
    main()
