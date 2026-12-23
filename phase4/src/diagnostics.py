"""Check the Task 4 fit, influence and two exploratory model alternatives."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from scipy.stats import probplot, skew

PHASE = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(PHASE.parent))

from phase4.src.multiple_regression import design_matrix, fit_multiple_regression
from phase4.src.prepare_data import load_regression_data


def influence(design, residuals, df):
    """Compute leverage, internally standardized residuals and Cook's distance."""
    basis, _ = np.linalg.qr(design)
    leverage = np.sum(basis**2, axis=1)
    variance = np.dot(residuals, residuals) / df
    standardized = residuals / np.sqrt(variance * (1 - leverage))
    cook = standardized**2 * leverage / (design.shape[1] * (1 - leverage))
    return leverage, standardized, cook


def comparison_rmse(design, interaction, sbp):
    """Compare out-of-fold errors in mmHg on the same five shuffled folds."""
    validation_folds = np.array_split(np.random.default_rng(2026).permutation(len(sbp)), 5)
    predictions = np.empty((len(sbp), 3))
    log_sbp = np.log(sbp)
    for validation in validation_folds:
        training = np.ones(len(sbp), dtype=bool)
        training[validation] = False
        for column, predictors in enumerate((design, design, interaction)):
            response = log_sbp if column == 1 else sbp
            coefficients = np.linalg.lstsq(predictors[training], response[training], rcond=None)[0]
            predicted = predictors[validation] @ coefficients
            if column == 1:
                # Correct retransformation bias using only the training residuals.
                smearing = np.exp(response[training] - predictors[training] @ coefficients).mean()
                predicted = np.exp(predicted) * smearing
            predictions[validation, column] = predicted
    return np.sqrt(np.mean((sbp[:, None] - predictions)**2, axis=0))


def plot_diagnostics(fitted, residuals, standardized, leverage, cook, bins, top):
    figure = Figure(figsize=(10, 7), layout="constrained")
    axes = figure.subplots(2, 2)
    figure.suptitle("Adjusted SBP model diagnostics", weight="bold")
    color = "#286685"
    accent = "#ae4b17"
    points = dict(s=8, alpha=.2, linewidths=0, color=color)

    ax = axes[0, 0]
    ax.scatter(fitted, residuals, **points)
    ax.axhline(0, color="#777", linewidth=1)
    ax.plot(bins["fit"], bins["mean"], "o-", color=accent, label="Mean by fitted quintile")
    ax.legend(frameon=False, fontsize=8)
    ax.set(title="Residuals versus fitted SBP", xlabel="Fitted SBP (mmHg)", ylabel="Residual (mmHg)")

    ax = axes[0, 1]
    theoretical, ordered = probplot(standardized, fit=False)
    ax.scatter(theoretical, ordered, **points)
    ax.plot([min(theoretical), max(theoretical)], [min(theoretical), max(theoretical)], color=accent)
    ax.set(title="Normal Q–Q plot", xlabel="Expected normal quantile", ylabel="Ordered standardized residual")

    ax = axes[1, 0]
    spread = np.sqrt(np.abs(standardized))
    ax.scatter(fitted, spread, **points)
    ax.plot(bins["fit"], bins["spread"], "o-", color=accent)
    ax.set(title="Scale–location plot", xlabel="Fitted SBP (mmHg)", ylabel="Square root of |standardized residual|")

    ax = axes[1, 1]
    ax.scatter(leverage, cook, **points)
    ax.scatter(leverage[top], cook[top], s=26, color=accent)
    ax.axhline(4 / len(fitted), color="#777", linestyle="--", linewidth=1, label="Screening guide (4/n)")
    ax.legend(frameon=False, fontsize=8)
    ax.set(title="Influence and leverage", xlabel="Leverage", ylabel="Cook’s distance")

    for ax in axes.flat:
        ax.spines[["right", "top"]].set_visible(False)
    output = PHASE / "figures" / "adjusted_diagnostics.png"
    output.parent.mkdir(exist_ok=True)
    figure.savefig(output, dpi=200)


def main():
    data = load_regression_data()
    design = design_matrix(data)
    sbp = data.BPXOSY1.to_numpy()
    coefficients, _, df = fit_multiple_regression(design, sbp)
    fitted = design @ coefficients
    residuals = sbp - fitted
    leverage, standardized, cook = influence(design, residuals, df)
    top = np.argsort(cook)[-5:][::-1]
    retained = np.ones(len(sbp), dtype=bool)
    retained[top] = False
    sensitivity, _, _ = fit_multiple_regression(design[retained], sbp[retained])

    log_sbp = np.log(sbp)
    log_coefficients, _, _ = fit_multiple_regression(design, log_sbp)
    log_residuals = log_sbp - design @ log_coefficients
    interaction = np.column_stack((design, design[:, 2] * design[:, 3]))
    interaction_estimates, _, _ = fit_multiple_regression(interaction, sbp)
    rmse = comparison_rmse(design, interaction, sbp)

    frame = pd.DataFrame(dict(fit=fitted, residual=residuals, log_residual=log_residuals,
                              spread=np.sqrt(np.abs(standardized))))
    bins = frame.groupby(pd.qcut(frame["fit"], 5), observed=True).agg(
        fit=("fit", "mean"), mean=("residual", "mean"), sd=("residual", "std"),
        log_sd=("log_residual", "std"), spread=("spread", "mean")
    )
    plot_diagnostics(fitted, residuals, standardized, leverage, cook, bins, top)
    spread_rows = "\n".join(
        f"| {i} | {row.fit:.2f} | {row.mean:+.2f} | {row.sd:.2f} | {row.log_sd:.4f} |"
        for i, row in enumerate(bins.itertuples(), 1)
    )
    influence_rows = "\n".join(
        f"| {rank} | {residuals[i]:+.2f} | {leverage[i]:.5f} | {cook[i]:.5f} |"
        for rank, i in enumerate(top, 1)
    )
    output = PHASE / "tables" / "diagnostics.md"
    output.parent.mkdir(exist_ok=True)
    output.write_text(f"""# Task 6 · Residual diagnostics and influence

Diagnostics concern the unweighted Task 4 model fitted to {len(sbp):,} adults.
The plot's reference line in the Q–Q panel is for standard normal quantiles.
All observations remain in the main fit.

![Adjusted model diagnostics](../figures/adjusted_diagnostics.png)

## Mean and spread across the original fitted values

| Fitted quintile | Mean fitted SBP (mmHg) | Mean residual (mmHg) | Residual SD (mmHg) | Log-model residual SD (log units) |
| --- | ---: | ---: | ---: | ---: |
{spread_rows}

The mean residuals show little pooled curvature by fitted quintile. The
residual spread rises substantially, and the right tail is longer than a
normal reference would suggest. Residual skewness is {skew(residuals):.2f}.
The constant-variance assumption for conventional OLS warrants caution.

## Influence screening

| Cook's distance rank | Residual (mmHg) | Leverage | Cook's distance |
| --- | ---: | ---: | ---: |
{influence_rows}

A total of {np.sum(cook > 4 / len(sbp))} observations exceed the screening
guide of 4/n. This guide flags cases for inspection. The maximum Cook's
distance is {cook.max():.5f}. In a sensitivity fit excluding only the five
largest values, the BMI slope changes from {coefficients[1]:+.5f} to
{sensitivity[1]:+.5f} mmHg per BMI unit.

## Alternatives

Use the same fitted-value groups for both sets of spread summaries. The
ratio of highest- to lowest-quintile residual SD falls from
{bins.sd.iloc[-1] / bins.sd.iloc[0]:.2f} to
{bins.log_sd.iloc[-1] / bins.log_sd.iloc[0]:.2f} with a log outcome.
Logging reduces the increase in spread, with an increase still visible.

| Model | Five-fold out-of-fold RMSE (mmHg) |
| --- | ---: |
| Task 4 additive model on original SBP | {rmse[0]:.3f} |
| Additive model on log SBP, back-transformed | {rmse[1]:.3f} |
| Original SBP with exploratory age × recorded sex term | {rmse[2]:.3f} |

The comparison uses the same randomly shuffled participant folds (seed
2026). Log predictions are back-transformed with a smearing correction
calculated from training residuals. This is a within-sample diagnostic
comparison under the unweighted analysis, without a cluster-level validation.

The exploratory interaction checks whether a shared age slope masks different
age trends. It gives age slopes of {interaction_estimates[2]:.3f} mmHg per
recorded year for males and
{interaction_estimates[2] + interaction_estimates[-1]:.3f} for females.
Keep the Task 4 model on the original mmHg scale for the primary analysis.
The log alternative leaves uneven spread and gives a similar prediction error.
Record the interaction as a sensitivity check and carry the variance concern
forward to the interpretation of intervals and survey-based inference.
""", encoding="utf-8")
    print(output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
