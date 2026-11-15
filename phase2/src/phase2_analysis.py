from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")

import numpy as np
import pandas as pd

from sbp_distributions import write_distribution_outputs
from moments_and_bayes import write_moments_and_bayes


PHASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PHASE_DIR.parent / "src"))
from cohort import load_analytical_cohort


BMI_THRESHOLD = 30
SBP_THRESHOLD = 130
BMI_LABELS = [f"BMI < {BMI_THRESHOLD}", f"BMI ≥ {BMI_THRESHOLD}"]
SBP_LABELS = [f"SBP < {SBP_THRESHOLD}", f"SBP ≥ {SBP_THRESHOLD}"]


def write_probability_tables(cohort, event_a, event_b, path):
    levels = [False, True]
    counts = pd.crosstab(event_a, event_b).reindex(
        index=levels, columns=levels, fill_value=0
    )
    weights = cohort["WTMEC2YR"]
    weighted_counts = (
        weights.groupby([event_a, event_b]).sum().unstack(fill_value=0)
        .reindex(index=levels, columns=levels, fill_value=0)
    )

    n = len(cohort)
    raw = counts / n
    weighted = weighted_counts / weights.sum()

    if not np.isclose(raw.to_numpy().sum(), 1) or not np.isclose(weighted.to_numpy().sum(), 1):
        raise ValueError("Joint probability tables do not sum to one.")

    joint_rows = []
    for a, bmi_label in zip(levels, BMI_LABELS):
        for b, sbp_label in zip(levels, SBP_LABELS):
            joint_rows.append(
                f"| {bmi_label} | {sbp_label} | {counts.loc[a, b]:,} "
                f"| {raw.loc[a, b]:.2%} | {weighted.loc[a, b]:.2%} |"
            )

    marginal_rows = []
    for label, count, sample_p, weighted_p in [
        ("A · BMI ≥ 30", counts.loc[True].sum(), raw.loc[True].sum(),
         weighted.loc[True].sum()),
        ("B · SBP ≥ 130 mmHg", counts[True].sum(), raw[True].sum(),
         weighted[True].sum()),
        ("A ∩ B · Both thresholds", counts.loc[True, True], raw.loc[True, True],
         weighted.loc[True, True]),
    ]:
        difference = 100 * (weighted_p - sample_p)
        marginal_rows.append(
            f"| {label} | {count:,} | {sample_p:.2%} | {weighted_p:.2%} "
            f"| {difference:+.2f} pp |"
        )

    joint_table = "\n".join(joint_rows)
    marginal_table = "\n".join(marginal_rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"""# Phase 2 probability tables

Analytical sample size: **{n:,} adults**.

## Joint distribution

Each percentage uses the full analytical sample as its denominator. For the raw
probability, divide the cell count by {n:,}. For the weighted probability, divide
the sum of examination weights (`WTMEC2YR`) in the cell by the sum across the cohort.

| BMI group | First systolic BP group (mmHg) | Count | Raw probability | Weighted probability |
|---|---|---:|---:|---:|
{joint_table}
| **Total** | | **{n:,}** | **100.00%** | **100.00%** |

## Marginal and joint event probabilities

| Event | Count | Raw probability | Weighted probability | Weighted − raw |
|---|---:|---:|---:|---:|
{marginal_table}
""",
        encoding="utf-8",
    )
    return raw, weighted


def write_conditional_and_independence_tables(cohort, event_a, event_b, raw, weighted, path):
    age = cohort["RIDAGEYR"]
    sex = cohort["RIAGENDR"]
    weights = cohort["WTMEC2YR"]
    groups = [
        ("BMI", BMI_LABELS[0], ~event_a),
        ("BMI", BMI_LABELS[1], event_a),
        ("Age", "20–39 years", age.between(20, 39)),
        ("Age", "40–59 years", age.between(40, 59)),
        ("Age", "60 years or older", age.ge(60)),
        ("Sex", "Male", sex.eq(1)),
        ("Sex", "Female", sex.eq(2)),
    ]

    conditional_rows = []
    for variable, label, group in groups:
        total = int(group.sum())
        events_in_group = group & event_b
        count = int(events_in_group.sum())
        group_weight = weights[group].sum()
        raw_probability = f"{count / total:.2%}" if total else "Undefined"
        weighted_probability = (
            f"{weights[events_in_group].sum() / group_weight:.2%}"
            if group_weight else "Undefined"
        )
        conditional_rows.append(
            f"| {variable} | {label} | {total:,} | {count:,} "
            f"| {raw_probability} | {weighted_probability} |"
        )

    independence_rows = []
    for label, table in [("Raw", raw), ("Survey-weighted", weighted)]:
        p_a = table.loc[True].sum()
        p_b = table[True].sum()
        observed = table.loc[True, True]
        expected = p_a * p_b
        gap = 100 * (observed - expected)
        independence_rows.append(
            f"| {label} | {observed:.2%} | {expected:.2%} | {gap:+.2f} pp |"
        )

    conditional_table = "\n".join(conditional_rows)
    independence_table = "\n".join(independence_rows)
    path.write_text(
        f"""# Phase 2 conditional probabilities and independence

## Task 3 and NHANES A1 — Probability of first SBP ≥ 130 mmHg within each group

The raw probability divides the number with SBP ≥ 130 mmHg in the group by
the number of participants in the group. The weighted probability divides the
sum of examination weights for those events by the sum of weights in that same
group. Each set of groups describes a separate comparison.

| Grouping variable | Group | Participants | SBP ≥ 130 count | Raw probability | Weighted probability |
|---|---|---:|---:|---:|---:|
{conditional_table}

## Task 4 — Observed joint probability versus the product of marginal probabilities

For A = BMI ≥ 30 and B = first SBP ≥ 130 mmHg, independence implies
P(A ∩ B) = P(A) × P(B). The observed joint probability and both marginals
are calculated using the same weighting convention within each row. Gaps are
in percentage points and are calculated before rounding.

| Estimate | Observed P(A ∩ B) | P(A) × P(B) under independence | Observed − expected |
|---|---:|---:|---:|
{independence_table}
""",
        encoding="utf-8",
    )


def main():
    cohort, _, _ = load_analytical_cohort()
    event_a = cohort["BMXBMI"].ge(BMI_THRESHOLD)
    event_b = cohort["BPXOSY1"].ge(SBP_THRESHOLD)
    if not event_a.any() or not event_b.any():
        raise ValueError("Bayes calculations require nonzero A and B event counts.")
    tables = PHASE_DIR / "tables"
    raw, weighted = write_probability_tables(
        cohort, event_a, event_b, tables / "event_probabilities.md"
    )
    write_conditional_and_independence_tables(
        cohort, event_a, event_b, raw, weighted,
        tables / "conditional_probabilities_and_independence.md",
    )
    write_distribution_outputs(event_b, cohort["BPXOSY1"], SBP_THRESHOLD, PHASE_DIR)
    write_moments_and_bayes(cohort, raw, weighted, PHASE_DIR)
    print(f"Wrote tables and figures for {len(cohort):,} participants to {PHASE_DIR}")


if __name__ == "__main__":
    main()
