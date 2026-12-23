"""Compare OLS intervals and survey-design regression for first SBP."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import t

PHASE = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(PHASE.parent))

from phase3.src.population_intervals import WEIGHT, domain_design, load_exam_domain, survey_covariance
from phase4.src.multiple_regression import (
    REFERENCE_AGE, REFERENCE_BMI, design_matrix, fit_multiple_regression,
)
from phase4.src.prepare_data import load_regression_data
from phase4.src.simple_regression import ALPHA


def profile_intervals(design, sbp, profile):
    """Return the fitted mean and two conventional OLS intervals."""
    estimates, covariance, df = fit_multiple_regression(design, sbp)
    fitted_mean = profile @ estimates
    residuals = sbp - design @ estimates
    residual_variance = (residuals @ residuals) / df
    mean_variance = profile @ covariance @ profile
    critical = t.isf(ALPHA / 2, df)
    mean_margin = critical * np.sqrt(mean_variance)
    prediction_margin = critical * np.sqrt(mean_variance + residual_variance)
    return fitted_mean, mean_margin, prediction_margin


def fit_survey_regression(exam, domain_rows, design, sbp):
    """Fit weighted least squares and linearize the normal equations."""
    weights = exam.loc[domain_rows, WEIGHT].to_numpy()
    weighted_design = design * np.sqrt(weights)[:, None]
    estimates, _, rank, _ = np.linalg.lstsq(weighted_design, sbp * np.sqrt(weights), rcond=None)
    if rank != design.shape[1]:
        raise ValueError("Survey regression requires a full-rank design.")

    residuals = sbp - design @ estimates
    information = weighted_design.T @ weighted_design
    scores = design * (weights * residuals)[:, None]
    linearized = pd.DataFrame(0.0, index=exam.index, columns=range(design.shape[1]))
    # The coefficient contribution is (X'WX)^-1 times the weighted score.
    linearized.loc[domain_rows, :] = np.linalg.solve(information, scores.T).T
    return estimates, survey_covariance(exam, linearized)


def slope_row(label, estimates, covariance, df):
    slope = estimates[1]
    se = np.sqrt(covariance[1, 1])
    margin = t.isf(ALPHA / 2, df) * se
    p = 2 * t.sf(abs(slope / se), df)
    return f"| {label} | {slope:+.5f} | {se:.5f} | [{slope - margin:+.5f}, {slope + margin:+.5f}] | {df:,} | {p:.4f} |"


def main():
    data = load_regression_data()
    sbp = data.BPXOSY1.to_numpy()
    adjusted = design_matrix(data)

    age, bmi, female = 50, 30, 1
    profile = np.array([1, bmi - REFERENCE_BMI, age - REFERENCE_AGE, female])
    mean, mean_margin, prediction_margin = profile_intervals(adjusted, sbp, profile)

    exam = load_exam_domain()
    domain = exam.BPXOSY1.notna()
    domain_rows = exam.reset_index().set_index("SEQN").loc[data.SEQN, "index"].to_numpy()
    if not domain.loc[domain_rows].all() or domain.sum() != len(data):
        raise ValueError("The regression records must match the examination domain.")
    psus, strata, design_df = domain_design(exam, domain)
    rows = []
    for model, design in (("BMI only", adjusted[:, :2]), ("BMI + age + recorded sex", adjusted)):
        estimates, covariance, ols_df = fit_multiple_regression(design, sbp)
        rows.append(slope_row(f"{model}, ordinary OLS", estimates, covariance, ols_df))
        estimates, covariance = fit_survey_regression(exam, domain_rows, design, sbp)
        rows.append(slope_row(f"{model}, survey design", estimates, covariance, design_df))
    summary = "\n".join(rows)

    output = PHASE / "tables" / "intervals_and_survey.md"
    output.parent.mkdir(exist_ok=True)
    output.write_text(f"""# Task 7 · Mean and prediction intervals and survey regression

## One profile, two questions

Consider a woman aged {age} with BMI {bmi} kg/m². The unweighted Task 4 model
fits a mean first SBP of {mean:.2f} mmHg for this profile.

| Conventional 95% interval | Lower (mmHg) | Upper (mmHg) |
| --- | ---: | ---: |
| Mean first SBP for adults with this profile | {mean - mean_margin:.2f} | {mean + mean_margin:.2f} |
| One new first SBP reading for an adult with this profile | {mean - prediction_margin:.2f} | {mean + prediction_margin:.2f} |

The prediction interval adds individual residual variance to the variance of
the fitted mean. The intervals illustrate the ordinary linear model with
independent, constant-variance errors and a normal reference distribution.
Task 6 found uneven spread and an extended right tail. Actual coverage for
individual readings with this profile can differ from 95%.

## BMI slopes with and without the survey design

| Model and method | Slope | SE | 95% CI | df | Two-sided p |
| --- | ---: | ---: | ---: | ---: | ---: |
{summary}

Slopes and standard errors are in mmHg per BMI unit. Ordinary OLS gives each
of the {len(data):,} complete cases equal weight and uses the conventional
model-based covariance. The survey fit uses the same participants and estimates
coefficients using examination weights (WTMEC2YR). Taylor linearization uses
weighted regression scores, grouped by the public-use stratum (SDMVSTRA)
and cluster (SDMVPSU). The full examination design includes {len(exam):,}
records. Records outside the analysis domain contribute zero.
The domain spans {psus} clusters and {strata} strata, giving {design_df} design df.

The survey comparison concerns the regression slopes. It supplies design-based
uncertainty for those coefficients. Individual predictions still require
a model for the distribution of readings. Complete-case selection can affect
the estimated associations.

Method reference: [CDC NHANES variance estimation](https://wwwn.cdc.gov/nchs/nhanes/tutorials/varianceestimation.aspx).
""", encoding="utf-8")
    print(output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
