"""Describe the unweighted BMI–first SBP relationship in the Phase 4 cohort."""
from pathlib import Path
import sys

import numpy as np
from matplotlib.figure import Figure

PHASE = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(PHASE.parent))

from phase4.src.prepare_data import load_regression_data


def fit_line(bmi, sbp):
    """Return the OLS intercept, slope and Pearson r from centered sums."""
    x = bmi - bmi.mean()
    y = sbp - sbp.mean()
    sxx = x @ x
    syy = y @ y
    sxy = x @ y
    slope = sxy / sxx
    return sbp.mean() - slope * bmi.mean(), slope, sxy / np.sqrt(sxx * syy)


def main():
    data = load_regression_data()
    bmi = data.BMXBMI.to_numpy()
    sbp = data.BPXOSY1.to_numpy()
    intercept, slope, correlation = fit_line(bmi, sbp)
    fitted = intercept + slope * bmi
    squared_error = np.sum((sbp - fitted)**2)
    total_squared_error = np.sum((sbp - sbp.mean())**2)
    r_squared = 1 - squared_error / total_squared_error

    figure = Figure(figsize=(8.4, 4.5), layout="constrained")
    axis = figure.subplots()
    axis.scatter(bmi, sbp, color="#286685", s=9, alpha=0.20, linewidths=0,
                 label="One dot per adult")
    endpoints = np.array([bmi.min(), bmi.max()])
    axis.plot(endpoints, intercept + slope * endpoints, color="#b84915",
              linewidth=2.4, label="Least-squares line")
    axis.set_xlabel("BMI (kg/m²)")
    axis.set_ylabel("First systolic blood pressure (mmHg)")
    axis.set_title("BMI and first systolic blood pressure", loc="left", weight="bold", pad=20)
    axis.text(0, 1.015, f"NHANES 2021–2023  |  {len(data):,} adults  |  Unweighted",
              transform=axis.transAxes, color="#355769", fontsize=9)
    axis.set_axisbelow(True)
    axis.grid(axis="y", color="#e1e8ed")
    axis.spines[["right", "top"]].set_visible(False)
    axis.legend(frameon=False, loc="upper right")
    plot = PHASE / "figures" / "bmi_sbp_line.png"
    plot.parent.mkdir(exist_ok=True)
    figure.savefig(plot, dpi=220)

    table = PHASE / "tables" / "bmi_sbp_line.md"
    table.parent.mkdir(exist_ok=True)
    table.write_text(f"""# Task 2 · Correlation and least squares

The scatterplot and ordinary least-squares line use {len(data):,} adults
with valid BMI and first SBP. Every participant contributes equally.

| Quantity | Result |
| --- | ---: |
| Pearson r | {correlation:.5f} |
| Intercept at BMI zero (mmHg) | {intercept:.3f} |
| Fitted difference per BMI unit (mmHg) | {slope:+.5f} |
| Fitted difference per 5 BMI units (mmHg) | {5 * slope:+.3f} |
| Fitted mean SBP at BMI 25 (mmHg) | {intercept + 25 * slope:.2f} |
| Fitted mean SBP at BMI 30 (mmHg) | {intercept + 30 * slope:.2f} |
| R² | {r_squared:.6f} ({r_squared:.3%}) |

The residual is observed first SBP minus fitted first SBP. The line minimizes
the sum of squared residuals. BMI zero lies outside the observed range
({bmi.min():.1f}–{bmi.max():.1f} kg/m²). The fitted mean at BMI 25 gives the
line a reference point within the sample range.

The near-zero Pearson r describes a weak linear association in this sample.
In simple least squares with an intercept, R² equals Pearson r squared.
The fit summarizes the recorded readings before adjustment and survey weighting.

![BMI and first systolic blood pressure](../figures/bmi_sbp_line.png)
""", encoding="utf-8")
    print(table.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
