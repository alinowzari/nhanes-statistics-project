"""Empirical moments, covariance, and Bayes' theorem for Phase 2."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def empirical_covariance(group):
    bmi = group["BMXBMI"].to_numpy()
    sbp = group["BPXOSY1"].to_numpy()
    return np.mean((bmi - bmi.mean()) * (sbp - sbp.mean()))


def write_moments_and_bayes(cohort, raw, weighted, phase_dir):
    sbp = cohort["BPXOSY1"].to_numpy()
    mean = sbp.mean()
    variance = sbp.var(ddof=0)
    age = cohort["RIDAGEYR"]
    groups = [
        ("All adults", cohort),
        ("Age 20–39", cohort.loc[age.between(20, 39)]),
        ("Age 40–59", cohort.loc[age.between(40, 59)]),
        ("Age 60+", cohort.loc[age.ge(60)]),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(9, 7.2), sharex=True, sharey=True,
                             layout="constrained")
    covariance_rows = []
    for ax, (label, group) in zip(axes.flat, groups):
        covariance = empirical_covariance(group)
        covariance_rows.append(f"| {label} | {len(group):,} | {covariance:.2f} |")
        ax.scatter(group["BMXBMI"], group["BPXOSY1"], s=8, alpha=0.23,
                   color="#176d96", linewidths=0)
        ax.set_title(f"{label} (n = {len(group):,})", loc="left")
        ax.grid(alpha=0.2)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("BMI and first systolic blood pressure")
    fig.supxlabel("BMI (kg/m²)")
    fig.supylabel("First systolic BP (mmHg)")
    fig.savefig(phase_dir / "figures" / "bmi_sbp_scatter.png", dpi=240)
    plt.close(fig)

    bayes_rows = []
    for label, table in [("Raw", raw), ("Survey-weighted", weighted)]:
        p_a = table.loc[True].sum()
        p_b = table[True].sum()
        joint = table.loc[True, True]
        p_b_given_a = joint / p_a
        bayes = p_b_given_a * p_a / p_b
        direct = joint / p_b
        if not np.isclose(bayes, direct):
            raise ValueError(f"Bayes and direct conditional probability differ ({label}).")
        bayes_rows.append(
            f"| {label} | {p_a:.2%} | {p_b:.2%} | {p_b_given_a:.2%} "
            f"| {bayes:.2%} | {direct:.2%} |"
        )

    covariance_table = "\n".join(covariance_rows)
    bayes_table = "\n".join(bayes_rows)
    (phase_dir / "tables" / "moments_covariance_and_bayes.md").write_text(
        f"""# Phase 2 empirical moments, covariance, and Bayes' theorem

## Task 7 — First systolic blood pressure

For a participant drawn uniformly from the {len(cohort):,} adults, the empirical
mean is the average reading and the empirical variance is the average squared
deviation from that mean. Both use the full cohort size as the denominator.

| Empirical moment | Value |
|---|---:|
| Mean | {mean:.2f} mmHg |
| Variance | {variance:.2f} mmHg² |
| Standard deviation | {np.sqrt(variance):.2f} mmHg |

## Task 8 — Covariance of BMI and first systolic blood pressure

Each row uses the group's own mean BMI and mean SBP. Covariance is the average
product of the paired deviations from those means, dividing by the group size.
These are unweighted empirical covariances.

| Group | Participants | Empirical covariance (kg/m² × mmHg) |
|---|---:|---:|
{covariance_table}

![Scatterplots of BMI and first SBP overall and by age group](../figures/bmi_sbp_scatter.png)

## Task 9 — Bayes' theorem

A is BMI ≥ 30 kg/m² and B is first SBP ≥ 130 mmHg. The Bayes estimate is
P(B given A) × P(A) ÷ P(B). The direct check is P(A and B) ÷ P(B).
Calculations use the full precision of the joint probabilities.

| Estimate | P(A) | P(B) | P(B given A) | P(A given B), Bayes | P(A given B), direct |
|---|---:|---:|---:|---:|---:|
{bayes_table}
""",
        encoding="utf-8",
    )
