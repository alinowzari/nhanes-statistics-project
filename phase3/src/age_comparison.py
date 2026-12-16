"""Compare first systolic blood pressure across three NHANES age groups."""

from itertools import combinations
from pathlib import Path
import sys

from matplotlib.figure import Figure
import numpy as np
import pandas as pd
from scipy.stats import f, levene, skew, t


PHASE_DIR = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(PHASE_DIR.parent))

from phase3.src.population_intervals import (
    domain_design,
    linearized_mean,
    load_exam_domain,
    survey_covariance,
)


ALPHA = 0.05
LABELS = ("20–39", "40–59", "60+")


def welch_anova(sizes, means, sds):
    """Compute Welch's F statistic and denominator df from the group summaries."""
    weights = sizes / sds**2
    center = np.average(means, weights=weights)
    k = len(sizes)
    correction = np.sum((1 - weights / weights.sum()) ** 2 / (sizes - 1))
    between = np.sum(weights * (means - center) ** 2) / (k - 1)
    statistic = between / (1 + 2 * (k - 2) * correction / (k**2 - 1))
    denominator_df = (k**2 - 1) / (3 * correction)
    return statistic, denominator_df, f.sf(statistic, k - 1, denominator_df)


def plot_weighted_means(means, margins):
    """Draw pointwise survey intervals using the same margins as the table."""
    figure = Figure(figsize=(7.4, 2.62), layout="constrained")
    axis = figure.subplots()
    positions = np.arange(len(LABELS))
    axis.errorbar(means, positions, xerr=margins, fmt="o", color="#226a93",
                  markersize=7, capsize=5, capthick=1.6, elinewidth=2)
    for position, mean, margin in zip(positions, means, margins):
        axis.annotate(f"{mean:.2f}", (mean + margin, position), xytext=(8, 0),
                      textcoords="offset points", va="center", color="#173d5a",
                      weight="bold", fontsize=10)
    axis.set_yticks(positions, LABELS)
    axis.set_ylim(len(LABELS) - 0.5, -0.5)
    axis.set_xlim(110, 135)
    axis.set_xlabel("Mean first SBP (mmHg)")
    axis.set_ylabel("Age (years)")
    axis.set_title("Survey-weighted mean first SBP by age group", weight="bold", pad=9)
    axis.set_axisbelow(True)
    axis.grid(axis="x", color="#d6dfe5", linewidth=0.8)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.tick_params(axis="y", length=0)
    path = PHASE_DIR / "figures" / "age_sbp_intervals.png"
    path.parent.mkdir(exist_ok=True)
    figure.savefig(path, dpi=260)
    print(path.relative_to(PHASE_DIR.parent))


def main():
    exam = load_exam_domain()
    age = exam["RIDAGEYR"]
    sbp = exam["BPXOSY1"]
    outcomes = [sbp.where(group) for group in (age.lt(40), age.between(40, 59), age.ge(60))]
    raw_groups = [outcome.dropna().to_numpy() for outcome in outcomes]
    sizes = np.array([len(group) for group in raw_groups])
    if sizes.sum() != sbp.notna().sum() or np.any(sizes < 2):
        raise ValueError("The age groups must partition the complete-case cohort.")
    raw_means = np.array([group.mean() for group in raw_groups])
    raw_sds = np.array([group.std(ddof=1) for group in raw_groups])
    welch_f, welch_df, welch_p = welch_anova(sizes, raw_means, raw_sds)
    variance_check = levene(*raw_groups, center="median")

    means, contributions = zip(*(linearized_mean(exam, outcome) for outcome in outcomes))
    means = np.array(means)
    covariance = survey_covariance(exam, pd.concat(contributions, axis=1))
    psus, strata, design_df = domain_design(exam, sbp.notna())

    # Two differences from the youngest group jointly test equality of all three means.
    contrasts = np.array([[-1, 1, 0], [-1, 0, 1]])
    differences = contrasts @ means
    contrast_cov = contrasts @ covariance @ contrasts.T
    wald = differences @ np.linalg.solve(contrast_cov, differences)
    numerator_df = len(contrasts)
    denominator_df = design_df - numerator_df + 1
    survey_f = wald * denominator_df / (numerator_df * design_df)
    survey_p = f.sf(survey_f, numerator_df, denominator_df)

    margins = []
    mean_rows = []
    shape_rows = []
    for i, (label, outcome, group) in enumerate(zip(LABELS, outcomes, raw_groups)):
        se = np.sqrt(covariance[i, i])
        _, _, group_df = domain_design(exam, outcome.notna())
        width = t.ppf(1 - ALPHA / 2, group_df) * se
        margins.append(width)
        mean_rows.append(
            f"| {label} | {sizes[i]:,} | {raw_means[i]:.2f} | {raw_sds[i]:.2f} "
            f"| {means[i]:.2f} | {se:.3f} | {means[i] - width:.2f} to {means[i] + width:.2f} |"
        )
        lower, upper = np.percentile(group, [25, 75])
        iqr = upper - lower
        beyond_fences = np.count_nonzero((group < lower - 1.5 * iqr) | (group > upper + 1.5 * iqr))
        shape_rows.append(
            f"| {label} | {np.median(group):.0f} | {group.min():.0f}–{group.max():.0f} "
            f"| {skew(group, bias=False):.2f} | {beyond_fences} |"
        )

    plot_weighted_means(means, margins)

    pair_rows = []
    age_pairs = list(combinations(range(len(LABELS)), 2))
    for younger, older in age_pairs:
        difference = means[older] - means[younger]
        variance = covariance[older, older] + covariance[younger, younger] - 2 * covariance[older, younger]
        se = np.sqrt(variance)
        _, _, pair_df = domain_design(exam, outcomes[younger].notna() | outcomes[older].notna())
        width = t.ppf(1 - ALPHA / (2 * len(age_pairs)), pair_df) * se
        adjusted_p = min(1.0, 2 * t.sf(abs(difference / se), pair_df) * len(age_pairs))
        pair_rows.append(
            f"| {LABELS[older]} minus {LABELS[younger]} | {difference:+.2f} "
            f"| {difference - width:+.2f} to {difference + width:+.2f} | {adjusted_p:.3g} |"
        )

    # Give the unweighted ANOVA an effect in mmHg on the same sampling model.
    # Protect the oldest-versus-youngest interval across all three possible pairs.
    variances = raw_sds[[0, 2]]**2 / sizes[[0, 2]]
    raw_df = variances.sum()**2 / np.sum(variances**2 / (sizes[[0, 2]] - 1))
    raw_margin = t.isf(ALPHA / (2 * len(age_pairs)), raw_df) * np.sqrt(variances.sum())
    raw_gap = raw_means[2] - raw_means[0]

    mean_table = "\n".join(mean_rows)
    shape_table = "\n".join(shape_rows)
    pair_table = "\n".join(pair_rows)
    output = PHASE_DIR / "tables" / "age_comparison.md"
    output.parent.mkdir(exist_ok=True)
    output.write_text(
        f"""# Task 5 · Mean first SBP by age group

The null hypothesis is that all three population means are equal. The alternative
is that at least one differs. This supporting analysis uses the same adult
complete-case cohort and a significance level of {ALPHA:.2f}.

## Group estimates

All readings, means, standard deviations (SDs), standard errors (SEs), and
intervals shown in the tables are in mmHg where applicable.

| Age (years) | Participants | Raw mean | Raw SD | MEC-weighted mean | Design SE | Pointwise 95% CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
{mean_table}

![Weighted means with pointwise 95% intervals](../figures/age_sbp_intervals.png)

## Assumptions and unweighted ANOVA

| Age (years) | Raw median | Raw range | Raw skewness | Outside 1.5×IQR fences |
| --- | ---: | ---: | ---: | ---: |
{shape_table}

Raw spreads grow with age and all three distributions have right tails.
The Brown–Forsythe diagnostic for equal spreads gives F = {variance_check.statistic:.2f}
and p = {variance_check.pvalue:.3g} under the independent-observation assumption.
Welch's one-way ANOVA allows unequal variances and gives
F({numerator_df}, {welch_df:.2f}) = {welch_f:.2f}, p = {welch_p:.3g}.
The unweighted mean difference for ages 60+ minus ages 20–39 is
{raw_gap:+.2f} mmHg (Welch interval with Bonferroni adjustment for three
pairs, 95% family confidence, {raw_gap - raw_margin:+.2f} to {raw_gap + raw_margin:+.2f} mmHg).
The large groups support the approximation for their means despite individual
right skew. Welch's result is an unweighted classroom comparison under
independent-observation assumptions. The population tests below account for
participants sampled in the same cluster. All valid readings contribute.

## Survey-adjusted overall test

Taylor linearization supplies the joint covariance of the three weighted means
using {psus} primary sampling units in {strata} strata (design df = {design_df}).
The small-sample-adjusted Wald test jointly compares both older groups with
the youngest group. It gives **F({numerator_df}, {denominator_df}) =
{survey_f:.2f}, p = {survey_p:.3g}**. This tests whether there is a difference
among the means. The following contrasts locate the differences.

## Survey-weighted pairwise comparisons

| Comparison (years) | Mean difference (mmHg) | Simultaneous 95% CI (mmHg) | Adjusted p-value |
| --- | ---: | ---: | ---: |
{pair_table}

Bonferroni adjustment controls the family-wise error rate for the three
two-sided comparisons. It widens each interval and multiplies each
unadjusted p-value by three, capped at one. The comparisons use the first
recorded SBP and reflect unadjusted age-group associations. Complete-case
selection can affect population estimates.

Methods: [CDC NHANES variance estimation](https://wwwn.cdc.gov/nchs/nhanes/tutorials/varianceestimation.aspx),
[Stata survey Wald adjustment](https://www.stata.com/manuals14/rtest.pdf#page=6),
and [SciPy Welch ANOVA reference](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.f_oneway.html).
""",
        encoding="utf-8",
    )
    print(output.relative_to(PHASE_DIR.parent))


if __name__ == "__main__":
    main()
