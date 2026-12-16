"""Simulate the unweighted sampling distribution of mean first SBP."""

from pathlib import Path
import sys

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt


PHASE_DIR = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(PHASE_DIR.parent))

from src.cohort import load_analytical_cohort


SAMPLE_SIZES = (50, 200)
REPLICATES = 5_000
SEED = 2026


def main():
    cohort, _, _ = load_analytical_cohort()
    readings = cohort["BPXOSY1"].to_numpy()
    reference_mean = readings.mean()
    reference_sd = readings.std(ddof=0)
    rng = np.random.default_rng(SEED)
    sample_means = {
        size: rng.choice(readings, size=(REPLICATES, size), replace=True).mean(axis=1)
        for size in SAMPLE_SIZES
    }

    figure_dir = PHASE_DIR / "figures"
    table_dir = PHASE_DIR / "tables"
    figure_dir.mkdir(exist_ok=True)
    table_dir.mkdir(exist_ok=True)

    all_means = np.concatenate(list(sample_means.values()))
    bins = np.arange(np.floor(all_means.min()), np.ceil(all_means.max()) + 0.5, 0.5)
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.1), sharex=True, sharey=True, layout="constrained")
    fig.suptitle("Sampling distributions of mean first systolic blood pressure", fontweight="bold")
    rows = []
    simulated_se = []
    for ax, (size, means), color in zip(axes, sample_means.items(), ("#226a93", "#b65523")):
        se = means.std(ddof=1)
        simulated_se.append(se)
        theoretical_se = reference_sd / np.sqrt(size)
        rows.append(f"| {size} | {means.mean():.3f} | {se:.3f} | {theoretical_se:.3f} |")
        ax.hist(means, bins=bins, color=color, edgecolor="white", linewidth=0.45)
        ax.axvline(reference_mean, color="#272c32", linestyle="--", linewidth=1.4,
                   label=f"Cohort mean = {reference_mean:.2f}")
        ax.set(title=f"n = {size}, simulated SE = {se:.2f} mmHg", xlabel="Sample mean first SBP (mmHg)")
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Number of simulated means per bin")
    axes[0].legend(loc="upper left", frameon=False, fontsize=8)
    fig.savefig(figure_dir / "sbp_sampling_distribution.png", dpi=240)
    plt.close(fig)

    rows_text = "\n".join(rows)
    theoretical_ratio = np.sqrt(SAMPLE_SIZES[0] / SAMPLE_SIZES[1])
    (table_dir / "sampling_distribution.md").write_text(
        f"""# Sampling distribution of mean first SBP

For each sample size, {REPLICATES:,} samples were drawn with replacement from the
{len(readings):,} observed first SBP readings, giving every participant an equal
chance per draw. NumPy generator seed: {SEED}. Each sample contributes one mean.

The empirical reference distribution has mean {reference_mean:.3f} mmHg and SD
{reference_sd:.3f} mmHg (denominator N). Its theoretical standard error for n
independent draws with replacement is {reference_sd:.3f}/sqrt(n) mmHg. The
simulated standard error is the sample SD across the {REPLICATES:,} replicated means.

| Sample size | Average of sample means (mmHg) | Simulated SE (mmHg) | Theoretical SE (mmHg) |
| ---: | ---: | ---: | ---: |
{rows_text}

The simulated SE at n = {SAMPLE_SIZES[1]} is {simulated_se[1] / simulated_se[0]:.1%}
of the SE at n = {SAMPLE_SIZES[0]}. The theoretical ratio is {theoretical_ratio:.0%}. The dashed line
marks the cohort mean, and both panels use the same axes and bin boundaries.
These standard errors apply to the equal-probability simulation. Population
inference will use the NHANES survey design in Task 3.

![Sampling distributions of mean first SBP at n = 50 and n = 200](../figures/sbp_sampling_distribution.png)
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
