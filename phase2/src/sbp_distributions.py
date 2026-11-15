"""Probability models for Phase 2 Tasks 5 and 6."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats


SUBSET_SIZE = 50
NUM_SUBSETS = 10_000
SEED = 2026
UPPER_TAIL = 160


def compare_binomial_counts(event, threshold, figures):
    event = event.to_numpy(dtype=bool)
    n = event.size
    successes = int(event.sum())
    if n < SUBSET_SIZE:
        raise ValueError(f"At least {SUBSET_SIZE} participants are needed for the subset experiment.")
    p = successes / n
    rng = np.random.default_rng(SEED)
    counts = np.array([
        event[rng.choice(n, size=SUBSET_SIZE, replace=False)].sum()
        for _ in range(NUM_SUBSETS)
    ])
    outcomes = np.arange(SUBSET_SIZE + 1)
    observed_pmf = np.bincount(counts, minlength=len(outcomes)) / NUM_SUBSETS
    binomial = stats.binom(SUBSET_SIZE, p)
    exact = stats.hypergeom(n, successes, SUBSET_SIZE)
    binomial_pmf = binomial.pmf(outcomes)
    exact_pmf = exact.pmf(outcomes)

    fig, ax = plt.subplots(figsize=(8, 4.4), layout="constrained")
    ax.bar(outcomes, observed_pmf, width=0.85, color="#94c5dc",
           label=f"{NUM_SUBSETS:,} random subsets")
    ax.plot(outcomes, binomial_pmf, color="#123d63", marker="o", markersize=3,
            label="Binomial model")
    ax.plot(outcomes, exact_pmf, color="#b54a26", linestyle="--",
            label="Exact hypergeometric model")
    ax.set(title=f"Counts of first SBP readings ≥ {threshold} mmHg",
           xlabel=f"Participants meeting the threshold in each subset of {SUBSET_SIZE}",
           ylabel="Probability", xlim=(-0.5, SUBSET_SIZE + 0.5))
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(figures / "sbp_binomial_counts.png", dpi=240)
    plt.close(fig)

    exact_gap = np.abs(exact_pmf - binomial_pmf).max()
    return f"""## Task 5 and NHANES A2 — Distribution of the number of threshold events

The cohort contains **{successes:,} of {n:,}** first SBP readings at or above
{threshold} mmHg, so the raw
probability used by the model is **p = {p:.6f}**. The simulation takes
{NUM_SUBSETS:,} uniform random subsets of size {SUBSET_SIZE} (seed {SEED}).
Participants are distinct within each subset. Each new subset starts from the
full cohort.

| Distribution | Mean count | Variance (count squared) |
|---|---:|---:|
| Simulated subsets | {counts.mean():.3f} | {counts.var():.3f} |
| Binomial | {binomial.mean():.3f} | {binomial.var():.3f} |
| Exact hypergeometric | {exact.mean():.3f} | {exact.var():.3f} |

The subset is {SUBSET_SIZE / n:.2%} of the cohort. The largest absolute
difference between the exact and binomial probabilities for a single count is
{100 * exact_gap:.3f} percentage points.

![Simulated and model count distributions](../figures/sbp_binomial_counts.png)
"""


def assess_normal_sbp(sbp, figures):
    values = np.sort(sbp.to_numpy(dtype=float))
    mean, sd = stats.norm.fit(values)
    if not np.isfinite(sd) or sd <= 0:
        raise ValueError("Normal fitting requires finite readings with positive spread.")
    normal = stats.norm(mean, sd)
    q1, q3 = np.percentile(values, [25, 75])
    lower_fence = q1 - 1.5 * (q3 - q1)
    upper_fence = q3 + 1.5 * (q3 - q1)
    lower_outliers = int((values < lower_fence).sum())
    upper_outliers = int((values > upper_fence).sum())

    fig, (hist, qq) = plt.subplots(1, 2, figsize=(10.5, 4.6), layout="constrained")
    bin_start = 5 * np.floor(values.min() / 5) - 5
    bin_end = 5 * np.ceil(values.max() / 5) + 5
    hist.hist(values, bins=np.arange(bin_start, bin_end + 1, 5), density=True, color="#94c5dc",
              edgecolor="white", label="Observed SBP")
    x = np.linspace(bin_start, bin_end, 400)
    hist.plot(x, normal.pdf(x), color="#123d63", linewidth=2, label="Fitted normal")
    hist.set(title="SBP histogram and fitted normal density",
             xlabel="First systolic BP (mmHg)", ylabel="Density")
    hist.legend(frameon=False)

    plotting_positions = (np.arange(1, values.size + 1) - 0.5) / values.size
    theoretical = normal.ppf(plotting_positions)
    qq.scatter(theoretical, values, s=7, color="#20739b", alpha=0.65)
    low = min(theoretical.min(), values.min())
    high = max(theoretical.max(), values.max())
    qq.plot([low, high], [low, high], "--", color="#b54a26", label="Exact agreement")
    qq.set(title="Normal Q–Q plot", xlabel="Fitted normal quantile (mmHg)",
           ylabel="Observed SBP quantile (mmHg)", xlim=(low - 5, high + 5),
           ylim=(low - 5, high + 5), aspect="equal")
    qq.legend(frameon=False, loc="upper left")
    for ax in (hist, qq):
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(figures / "sbp_normal_diagnostics.png", dpi=240)
    plt.close(fig)

    quantile_rows = "\n".join(
        f"| {q:.0%} | {np.quantile(values, q):.1f} | {normal.ppf(q):.1f} |"
        for q in (0.01, 0.05, 0.50, 0.95, 0.99)
    )
    return f"""## Task 6 and NHANES A3 — Normal approximation for individual SBP readings

The normal model fits unweighted individual readings. Its fitted variance uses
the denominator N (maximum likelihood), consistent with Task 7.

| Diagnostic | Value |
|---|---:|
| Fitted normal mean | {mean:.2f} mmHg |
| Fitted normal SD | {sd:.2f} mmHg |
| Sample median | {np.median(values):.2f} mmHg |
| Adjusted sample skewness | {stats.skew(values, bias=False):.3f} |
| Observed range | {values.min():.0f}–{values.max():.0f} mmHg |
| Tukey fences (1.5 × IQR) | {lower_fence:.1f}–{upper_fence:.1f} mmHg |
| Readings below lower fence | {lower_outliers:,} |
| Readings above upper fence | {upper_outliers:,} |
| Observed proportion at or above {UPPER_TAIL} mmHg | {(values >= UPPER_TAIL).mean():.2%} |
| Fitted normal probability at or above {UPPER_TAIL} mmHg | {normal.sf(UPPER_TAIL):.2%} |

| Percentile | Observed (mmHg) | Fitted normal (mmHg) |
|---|---:|---:|
{quantile_rows}

![SBP histogram and normal Q–Q plot](../figures/sbp_normal_diagnostics.png)
"""


def write_distribution_outputs(event, sbp, threshold, phase_dir: Path):
    figures = phase_dir / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    tables = phase_dir / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    counts = compare_binomial_counts(event, threshold, figures)
    normal = assess_normal_sbp(sbp, figures)
    (tables / "sbp_model_diagnostics.md").write_text(
        f"# Phase 2 SBP model diagnostics\n\n{counts}\n{normal}", encoding="utf-8"
    )
