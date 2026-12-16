"""Estimate overall first-SBP statistics with the NHANES examination design."""

from pathlib import Path
import sys

import numpy as np
from scipy.stats import t


PHASE_DIR = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(PHASE_DIR.parent))

from src.cohort import DATA_DIR, DEMO_COLUMNS, load_analytical_cohort, read_component


WEIGHT = "WTMEC2YR"
STRATUM = "SDMVSTRA"
PSU = "SDMVPSU"
DESIGN_COLUMNS = [STRATUM, PSU]


def linearized_mean(exam, outcome):
    """Return a weighted mean and each exam record's linearized contribution."""
    in_domain = outcome.notna()
    weights = exam[WEIGHT].where(in_domain, 0.0)
    values = outcome.fillna(0.0)
    total_weight = weights.sum()
    if total_weight <= 0:
        raise ValueError("The analysis domain must have positive total weight.")

    point = np.average(values, weights=weights)
    return point, weights * (values - point) / total_weight


def survey_covariance(exam, linearized):
    """Estimate covariance from centered PSU totals within each stratum."""
    psu_totals = linearized.groupby([exam[STRATUM], exam[PSU]]).sum()
    within_strata = psu_totals.groupby(level=STRATUM)
    n_psus = within_strata.size()
    if n_psus.lt(2).any():
        raise ValueError("The variance estimator requires at least two PSUs per stratum.")

    # Multiply each within-stratum sample covariance by its number of PSUs.
    scale = np.sqrt(n_psus / (n_psus - 1)).reindex(psu_totals.index, level=STRATUM)
    centered = psu_totals - within_strata.transform("mean")
    scaled = centered.mul(scale, axis=0).to_numpy()
    return scaled.T @ scaled


def survey_se(exam, linearized):
    return np.sqrt(survey_covariance(exam, linearized.to_frame())[0, 0])


def survey_mean(exam, outcome):
    point, linearized = linearized_mean(exam, outcome)
    return point, survey_se(exam, linearized)


def load_exam_domain():
    cohort, _, _ = load_analytical_cohort()
    demo = read_component(DATA_DIR / "DEMO_L.XPT", DEMO_COLUMNS)
    exam = demo.loc[demo["RIDSTATR"].eq(2), ["SEQN", WEIGHT, *DESIGN_COLUMNS]]
    if not np.isfinite(exam[[WEIGHT, *DESIGN_COLUMNS]].to_numpy()).all() or not exam[WEIGHT].gt(1).all():
        raise ValueError("An examined participant has an invalid MEC weight or design identifier.")

    # Preserve all exam PSUs. Rows outside the domain receive zero linearized contribution.
    exam = exam.merge(
        cohort[["SEQN", "RIDAGEYR", "BMXBMI", "BPXOSY1"]], on="SEQN", how="left", validate="one_to_one"
    )
    if exam["BPXOSY1"].notna().sum() != len(cohort):
        raise ValueError("The survey design did not retain every complete-case participant.")
    return exam


def domain_design(exam, in_domain):
    """Count the represented PSUs and strata and compute design degrees of freedom."""
    domain_psus = exam.loc[in_domain, DESIGN_COLUMNS].drop_duplicates()
    strata = domain_psus[STRATUM].nunique()
    df = len(domain_psus) - strata
    if df <= 0:
        raise ValueError("The domain must have positive design degrees of freedom.")
    return len(domain_psus), strata, df


def main():
    exam = load_exam_domain()
    sbp = exam["BPXOSY1"]
    in_domain = sbp.notna()
    threshold = sbp.ge(130).astype(float).where(in_domain)
    psus, strata, df = domain_design(exam, in_domain)
    critical = t.ppf(0.975, df)

    sbp_mean, sbp_se = survey_mean(exam, sbp)
    threshold_share, threshold_se = survey_mean(exam, threshold)
    sbp_half_width = critical * sbp_se
    threshold_half_width = critical * threshold_se
    output = PHASE_DIR / "tables" / "population_intervals.md"
    output.parent.mkdir(exist_ok=True)
    output.write_text(
        f"""# Task 3 · Survey-based population estimates

NHANES August 2021–August 2023. The examination design includes {len(exam):,}
examined participants. The analysis domain contains {in_domain.sum():,} adults aged
20 or older with both BMI and first SBP recorded. The target population is
civilian, noninstitutionalized U.S. adults aged 20 or older.

| Quantity | Raw estimate | MEC-weighted estimate | Design SE | 95% confidence interval |
| --- | ---: | ---: | ---: | ---: |
| Mean first SBP | {sbp.mean():.2f} mmHg | {sbp_mean:.2f} mmHg | {sbp_se:.3f} mmHg | {sbp_mean - sbp_half_width:.2f} to {sbp_mean + sbp_half_width:.2f} mmHg |
| Proportion with first SBP ≥130 mmHg | {threshold.mean():.2%} | {threshold_share:.2%} | {100 * threshold_se:.3f} percentage points | {threshold_share - threshold_half_width:.2%} to {threshold_share + threshold_half_width:.2%} |

The point estimates are weighted means using `WTMEC2YR`. For the proportion,
a reading at or above 130 contributes a 1 and a lower reading contributes a 0.
Taylor linearization estimates each standard error using primary sampling unit
(PSU) totals within the survey strata. The PSU is identified by the pair of
`SDMVSTRA` and `SDMVPSU`. Records outside the domain contribute zero to the totals
while preserving the examination design.

The domain represents {psus} PSUs across {strata} strata, giving
{df} design degrees of freedom and a two-sided 95% t multiplier of {critical:.3f}.
Each interval is the weighted estimate plus or minus that multiplier times its
design standard error. Across repeated surveys using the same design and
analysis, approximately 95% of such intervals would cover the corresponding
target quantity under the method's assumptions.

These estimates use complete cases. If adults missing BMI or SBP differ from
those retained, the estimates can be affected. The SBP threshold refers to a
single recorded reading.

Methods: [CDC NHANES variance estimation](https://wwwn.cdc.gov/nchs/nhanes/tutorials/varianceestimation.aspx)
and [SAS SURVEYMEANS calculation for weighted means](https://support.sas.com/documentation/cdl/en/statug/65328/HTML/default/statug_surveymeans_details09.htm).
""",
        encoding="utf-8",
    )
    print(output.relative_to(PHASE_DIR.parent))


if __name__ == "__main__":
    main()
