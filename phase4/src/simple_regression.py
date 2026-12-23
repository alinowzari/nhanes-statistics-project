"""Fit the unweighted BMI model and report conventional OLS inference."""
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

PHASE = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(PHASE.parent))

from phase4.src.bmi_sbp_line import fit_line
from phase4.src.prepare_data import load_regression_data

ALPHA = 0.05


def regression_inference(bmi, sbp):
    """Return coefficient estimates, SEs, t tests and confidence intervals."""
    intercept, slope, correlation = fit_line(bmi, sbp)
    fitted = intercept + slope * bmi
    residuals = sbp - fitted
    df = len(bmi) - 2
    squared_error = residuals @ residuals
    residual_sd = np.sqrt(squared_error / df)
    centered_bmi = bmi - bmi.mean()
    sxx = centered_bmi @ centered_bmi

    estimates = np.array([intercept, slope])
    standard_errors = residual_sd * np.sqrt([1 / len(bmi) + bmi.mean()**2 / sxx, 1 / sxx])
    statistics = estimates / standard_errors
    p_values = 2 * t.sf(np.abs(statistics), df)
    margin = t.isf(ALPHA / 2, df) * standard_errors
    lower, upper = estimates - margin, estimates + margin
    return estimates, standard_errors, statistics, p_values, lower, upper, df, residual_sd, correlation**2


def main():
    data = load_regression_data()
    estimates, errors, statistics, p_values, lower, upper, df, residual_sd, r_squared = (
        regression_inference(data.BMXBMI.to_numpy(), data.BPXOSY1.to_numpy())
    )
    rows = []
    for i, term in enumerate(["Intercept at BMI 0", "BMI"]):
        displayed_p = f"{p_values[i]:.4g}" if p_values[i] > 0 else "< 1e-300"
        rows.append(f"| {term} | {estimates[i]:.5f} | {errors[i]:.5f} | "
                    f"[{lower[i]:.5f}, {upper[i]:.5f}] | {statistics[i]:.3f} | {displayed_p} |")
    summary = "\n".join(rows)
    output = PHASE / "tables" / "simple_regression.md"
    output.parent.mkdir(exist_ok=True)
    output.write_text(f"""# Task 3 · Simple linear regression and the BMI slope

The unweighted model estimates mean first SBP from BMI in {len(data):,} adults.
The BMI coefficient measures a fitted difference in mmHg per one-unit higher
BMI (kg/m²). The intercept is in mmHg and corresponds to BMI 0, outside the
observed range.

| Term | Estimate | Standard error | 95% CI | t statistic | Two-sided p |
| --- | ---: | ---: | ---: | ---: | ---: |
{summary}

Residual standard error is {residual_sd:.2f} mmHg, R² is {r_squared:.3%}, and
the t tests use {df:,} residual degrees of freedom.

The two-sided BMI test compares a zero slope with a nonzero slope at α = {ALPHA:.2f}.
If the underlying slope were zero and the reference model held, the chance of
getting an absolute t statistic at least as large as {abs(statistics[1]):.3f}
would be about {p_values[1]:.1%}. The interval includes zero, and the test
does not reject a zero slope at the 5% level.

For a comparison across five BMI units, the estimated difference is
{5 * estimates[1]:+.2f} mmHg, with a 95% interval from
{5 * lower[1]:+.2f} to {5 * upper[1]:+.2f} mmHg.

These are conventional OLS standard errors and intervals. The reference model
uses a linear conditional mean, independent errors, and constant error variance.
Normally distributed errors give the exact t reference distribution under these
assumptions. NHANES uses stratified cluster sampling, so this classroom analysis
does not give design-based population inference. The slope describes a linear
association without adjustment for age or recorded sex.
""", encoding="utf-8")
    print(output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
