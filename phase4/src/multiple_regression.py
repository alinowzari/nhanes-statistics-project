"""Fit the unweighted first SBP model with BMI, age and recorded sex."""
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

PHASE = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(PHASE.parent))

from phase4.src.bmi_sbp_line import fit_line
from phase4.src.prepare_data import load_regression_data
from phase4.src.simple_regression import ALPHA

REFERENCE_BMI = 25
REFERENCE_AGE = 50
TERMS = ("Intercept at BMI 25, age 50, male", "BMI", "Recorded age", "Female indicator")


def design_matrix(data):
    """Build the intercept and three predictor columns in coefficient order."""
    return np.column_stack((
        np.ones(len(data)),
        data.BMXBMI.to_numpy() - REFERENCE_BMI,
        data.RIDAGEYR.to_numpy() - REFERENCE_AGE,
        data.female.to_numpy(),
    ))


def fit_multiple_regression(design, sbp):
    """Return estimates, conventional coefficient covariance and residual df."""
    estimates, _, rank, _ = np.linalg.lstsq(design, sbp, rcond=None)
    df = len(sbp) - design.shape[1]
    if df <= 0 or rank != design.shape[1]:
        raise ValueError("The fit requires a full-rank design and positive residual degrees of freedom.")

    residuals = sbp - design @ estimates
    residual_variance = (residuals @ residuals) / df
    # With X = QR, the unscaled coefficient covariance is R^-1 R^-T.
    _, triangular = np.linalg.qr(design)
    inverse = np.linalg.solve(triangular, np.eye(len(estimates)))
    covariance = residual_variance * (inverse @ inverse.T)
    return estimates, covariance, df


def main():
    data = load_regression_data()
    sbp = data.BPXOSY1.to_numpy()
    estimates, covariance, df = fit_multiple_regression(design_matrix(data), sbp)
    errors = np.sqrt(np.diag(covariance))
    statistics = estimates / errors
    p_values = 2 * t.sf(np.abs(statistics), df)
    margins = t.isf(ALPHA / 2, df) * errors
    lower, upper = estimates - margins, estimates + margins

    rows = []
    for term, estimate, error, lo, hi, statistic, p in zip(
        TERMS, estimates, errors, lower, upper, statistics, p_values
    ):
        displayed_p = f"{p:.4g}" if p > 0 else "< 1e-300"
        rows.append(f"| {term} | {estimate:.5f} | {error:.5f} | "
                    f"[{lo:.5f}, {hi:.5f}] | {statistic:.3f} | {displayed_p} |")
    summary = "\n".join(rows)

    _, simple_slope, _ = fit_line(data.BMXBMI.to_numpy(), sbp)
    intercept, bmi_slope, age_slope, female_coefficient = estimates
    output = PHASE / "tables" / "multiple_regression.md"
    output.parent.mkdir(exist_ok=True)
    output.write_text(f"""# Task 4 · Multiple linear regression

The model fits first SBP in {len(data):,} adults, the same sample as the
BMI-only model. Every adult contributes equally. BMI and recorded age are
centered at {REFERENCE_BMI} kg/m² and {REFERENCE_AGE} years. The recorded-sex
indicator is 0 for male and 1 for female. Centering makes the intercept the
fitted mean for the reference profile.

| Term | Estimate | Standard error | 95% CI | t statistic | Two-sided p |
| --- | ---: | ---: | ---: | ---: | ---: |
{summary}

Coefficients are in mmHg for the stated comparison. The BMI and age slopes
are per BMI unit and per recorded year, respectively. The tests use
{df:,} residual degrees of freedom.

| Example profile | Fitted mean first SBP (mmHg) | Difference from reference (mmHg) |
| --- | ---: | ---: |
| Age 50, BMI 25, male | {intercept:.2f} | Reference |
| Age 50, BMI 30, male | {intercept + 5 * bmi_slope:.2f} | {5 * bmi_slope:+.2f} |
| Age 60, BMI 25, male | {intercept + 10 * age_slope:.2f} | {10 * age_slope:+.2f} |
| Age 50, BMI 25, female | {intercept + female_coefficient:.2f} | {female_coefficient:+.2f} |

The BMI slope goes from {simple_slope:+.5f} without adjustment to
{bmi_slope:+.5f} mmHg per BMI unit holding recorded age and sex fixed.
The change is {bmi_slope - simple_slope:+.5f} mmHg per unit. For five BMI
units, the fitted difference goes from {5 * simple_slope:+.2f} to
{5 * bmi_slope:+.2f} mmHg. The adjusted 95% interval for the five-unit
comparison is [{5 * lower[1]:+.2f}, {5 * upper[1]:+.2f}] mmHg.
The additive model estimates the same BMI slope at all ages and for both sexes.

The intervals and tests use conventional OLS assumptions, including
independent errors and constant error variance. This unweighted fit does
not account for NHANES clustering or stratification. These are associations
in an observational study.
""", encoding="utf-8")
    print(output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
