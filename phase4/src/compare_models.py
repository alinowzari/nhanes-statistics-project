"""Compare the two Phase 4 OLS models and check predictor collinearity."""
from pathlib import Path
import sys

import numpy as np

PHASE = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(PHASE.parent))

from phase4.src.multiple_regression import design_matrix, fit_multiple_regression
from phase4.src.prepare_data import load_regression_data
from phase4.src.simple_regression import regression_inference

PREDICTORS = ("BMI", "Recorded age", "Female indicator")


def predictor_overlap(design):
    """Return the auxiliary R² and VIF for each column after the intercept."""
    auxiliary_r_squared = []
    factors = []
    for column in range(1, design.shape[1]):
        predictor = design[:, column]
        remaining = np.delete(design, column, axis=1)
        estimates = np.linalg.lstsq(remaining, predictor, rcond=None)[0]
        residuals = predictor - remaining @ estimates
        centered = predictor - predictor.mean()
        unexplained_share = (residuals @ residuals) / (centered @ centered)
        auxiliary_r_squared.append(1 - unexplained_share)
        factors.append(1 / unexplained_share)
    return np.array(auxiliary_r_squared), np.array(factors)


def main():
    data = load_regression_data()
    sbp = data.BPXOSY1.to_numpy()
    bmi = data.BMXBMI.to_numpy()
    design = design_matrix(data)

    simple, simple_errors, _, _, _, _, simple_df, simple_rse, simple_r2 = regression_inference(bmi, sbp)
    adjusted, covariance, adjusted_df = fit_multiple_regression(design, sbp)
    residuals = sbp - design @ adjusted
    adjusted_sse = residuals @ residuals
    centered_sbp = sbp - sbp.mean()
    total_squares = centered_sbp @ centered_sbp
    adjusted_r2 = 1 - adjusted_sse / total_squares
    adjusted_rse = np.sqrt(adjusted_sse / adjusted_df)
    adjusted_errors = np.sqrt(np.diag(covariance))

    correlations = np.corrcoef(design[:, 1:], rowvar=False)
    auxiliary_r2, vifs = predictor_overlap(design)
    correlation_rows = "\n".join(
        f"| {name} | " + " | ".join(f"{value:.4f}" for value in row) + " |"
        for name, row in zip(PREDICTORS, correlations)
    )
    vif_rows = "\n".join(
        f"| {name} | {r2:.3%} | {vif:.4f} |"
        for name, r2, vif in zip(PREDICTORS, auxiliary_r2, vifs)
    )
    output = PHASE / "tables" / "model_comparison.md"
    output.parent.mkdir(exist_ok=True)
    output.write_text(f"""# Task 5 · Model fit and multicollinearity

Both unweighted models use the same {len(data):,} adults and the same outcome,
first systolic blood pressure (SBP). Each model includes an intercept.

| Quantity | BMI only | BMI + age + recorded sex |
| --- | ---: | ---: |
| BMI slope (mmHg per BMI unit) | {simple[1]:+.5f} | {adjusted[1]:+.5f} |
| Conventional standard error of BMI slope | {simple_errors[1]:.5f} | {adjusted_errors[1]:.5f} |
| R² | {simple_r2:.3%} | {adjusted_r2:.3%} |
| Residual degrees of freedom | {simple_df:,} | {adjusted_df:,} |
| Residual standard error (mmHg) | {simple_rse:.2f} | {adjusted_rse:.2f} |

R² measures the fraction of total squared SBP variation accounted for by the
fitted model in this sample. Residual standard error is the square root of
the residual sum of squares divided by the residual degrees of freedom. It
measures the scale of the residuals in mmHg. Adding age and recorded sex
raised R² by {(adjusted_r2 - simple_r2) * 100:.2f} percentage points and
reduced residual standard error by {simple_rse - adjusted_rse:.2f} mmHg.
These fit summaries describe the observed sample. The R² gain reflects the two
added predictors jointly. The BMI slope rose slightly after adjustment.

## Pearson correlations between predictors

| Predictor | BMI | Recorded age | Female indicator |
| --- | ---: | ---: | ---: |
{correlation_rows}

## Variance inflation factors

For each predictor, regress it on the other two predictors with an intercept.
With auxiliary R² from that regression, VIF = 1 / (1 − auxiliary R²).

| Predictor | Auxiliary R² | VIF |
| --- | ---: | ---: |
{vif_rows}

All three VIFs are close to 1, so overlap between these predictors adds
little to coefficient variance in this specification. At a fixed residual
variance and predictor spread, the BMI VIF corresponds to a standard-error
multiplier of {np.sqrt(vifs[0]):.4f}. The actual BMI standard error also
depends on residual variation, which fell when age and recorded sex were added.
""", encoding="utf-8")
    print(output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
