"""Compare two unweighted confidence intervals for the 95th percentile of first SBP."""

from pathlib import Path
import sys

import numpy as np
from scipy.stats import binom


PHASE_DIR = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(PHASE_DIR.parent))

from src.cohort import load_analytical_cohort


QUANTILE = 0.95
ALPHA = 0.05
REPLICATES = 5_000
BATCH_SIZE = 250
SEED = 2026


def bootstrap_percentiles(readings):
    """Recompute the sample percentile in independent, full-size resamples."""
    rng = np.random.default_rng(SEED)
    estimates = np.empty(REPLICATES)
    for start in range(0, REPLICATES, BATCH_SIZE):
        end = min(start + BATCH_SIZE, REPLICATES)
        samples = rng.choice(readings, size=(end - start, len(readings)), replace=True)
        estimates[start:end] = np.quantile(samples, QUANTILE, axis=1, method="linear")
    return estimates


def main():
    cohort, _, _ = load_analytical_cohort()
    readings = cohort["BPXOSY1"].to_numpy()
    n = len(readings)
    estimate = np.quantile(readings, QUANTILE, method="linear")
    estimates = bootstrap_percentiles(readings)
    boot_low, boot_high = np.quantile(estimates, [ALPHA / 2, 1 - ALPHA / 2], method="linear")

    # With no ties, l <= B < u puts the true percentile between X_(l) and X_(u).
    counts_below = binom(n, QUANTILE)
    lower_rank = int(counts_below.ppf(ALPHA / 2))
    upper_rank = int(counts_below.ppf(1 - ALPHA / 2)) + 1
    sorted_readings = np.sort(readings)
    rank_low, rank_high = sorted_readings[np.array([lower_rank, upper_rank]) - 1]
    rank_coverage = counts_below.cdf(upper_rank - 1) - counts_below.cdf(lower_rank - 1)

    output = PHASE_DIR / "tables" / "percentile_bootstrap.md"
    output.write_text(
        f"""# Task 6 · Bootstrap interval for the 95th percentile of first SBP

The 95th percentile of the {n:,} unweighted first systolic blood pressure
(SBP) readings is **{estimate:.1f} mmHg**, using linear interpolation between
adjacent ordered readings. This is a cutoff near the upper 5% of the readings.

| Method | 95% confidence interval (mmHg) | Interval width (mmHg) |
| --- | ---: | ---: |
| Percentile bootstrap | {boot_low:.1f} to {boot_high:.1f} | {boot_high - boot_low:.1f} |
| Binomial order-statistic interval | {rank_low:.1f} to {rank_high:.1f} | {rank_high - rank_low:.1f} |

**Bootstrap.** We drew {REPLICATES:,} samples of {n:,} participants with
replacement and equal selection probabilities (NumPy seed {SEED}). We
recomputed the 95th percentile in each sample and used the 2.5th and 97.5th
percentiles of those replicate estimates as the interval endpoints.

**Rank interval.** For independent draws from a continuous distribution, the
count below its true 95th percentile is binomial with n = {n:,} and p = 0.95.
The binomial tails select ranks {lower_rank:,} and {upper_rank:,} in the sorted
readings, with rank 1 as the smallest. The resulting binomial coverage is
{rank_coverage:.2%} in that continuous model. In this cohort,
{np.count_nonzero(readings == rank_low)} readings equal the lower rank endpoint
and {np.count_nonzero(readings == rank_high)} equal the upper rank endpoint.
Whole-mmHg readings can repeat, so adjacent ranks or different methods can
give the same endpoint.

Both intervals use an independent, equal-weight sampling model for the
classroom comparison. They describe uncertainty about a cutoff under that
model. Task 3 gives the design-based NHANES population intervals.

Method reference: [SAS documentation on rank-based percentile intervals](https://support.sas.com/documentation/cdl/en/procstat/68142/HTML/default/procstat_univariate_details14.htm).
""",
        encoding="utf-8",
    )
    print(output.relative_to(PHASE_DIR.parent))


if __name__ == "__main__":
    main()
