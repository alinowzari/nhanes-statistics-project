# Phase 3 verification and report outline

Working checklist only. The numbers below are checkpoints for the future PDF.

## Verification

- [x] Match the three XPT hashes to the Phase 2 audit. Start from the demographics file and left-join measurements by unique participant ID. Count 8,860 examined participants, 6,064 examined adults, 259 exclusions and 5,805 complete cases.
- [x] Rerun all five analyses in an isolated copy. All five Markdown tables and the PNG matched the originals byte for byte. Inspect the figure for common axes, labels, units, sample sizes and a visible reference line.
- [x] Recompute weighted ratios separately. Perturb the two cluster weights in opposite directions within each of 15 strata to check the survey standard errors numerically. Check the joint age test with adjacent-group contrasts, Welch's ANOVA with SciPy, and the bootstrap by sorting each resample. See `src/verify_results.py`.
- [x] Keep the raw sample and MEC-weighted population estimates distinct. The simulation and percentile intervals use independent, equally likely draws. Neither estimates uncertainty under the complex survey design.
- [x] Cross-check rendered estimates, units, contrast directions and captions against the verified output tables. Use unrounded values for subtraction.

## Proposed reading order and assignment coverage

Assignment pages 11–13. C1–C9 refer to the nine shared items and A1–A3 to the NHANES items. These are planning notes, with no prescribed page count.

| Section | What to include | Evidence and checks |
| --- | --- | --- |
| 1. Question and sample | Lead with BMI ≥30 versus <30 kg/m² and first SBP ≥130 mmHg. Introduce age as the secondary question about the same continuous reading. Identify the survey cycle, population, person as unit, exclusions and earlier exploratory motivation. | Cohort flow and variable definitions in README. |
| 2. Estimators and hypotheses | Define the population mean and threshold proportion, their weighted estimators, strata, clusters and 15 design df. State both hypotheses, assumptions and α before results. | C1, C5, A1. Use the test plan below. |
| 3. Sampling variability | Place the two-panel histogram next to the simulated and theoretical SEs. Explain why quadrupling n halves the spread of sample means. | C2. sampling_distribution.md and PNG. |
| 4. Population estimates | Pair the raw and weighted estimates with design SEs and 95% intervals. Explain long-run coverage across repeated surveys and possible selection bias. | C3, A1. population_intervals.md. Mean 121.22 [120.48, 121.96] mmHg and threshold 27.06% [25.21%, 28.91%]. |
| 5. Main BMI comparison | Show raw counts and weighted shares. Give the signed difference, interval, test and practical scale of about five more threshold readings per 100 adults in the higher BMI group. | C4–C6, C9, A2. bmi_comparison.md. +4.77 [1.73, 7.81] percentage points, p = 0.0044. |
| 6. Age comparison | Show group sizes, SDs, skew, extreme values and unequal spreads. Keep the unweighted Welch exercise separate from the survey test. Follow the overall test with all three simultaneous intervals and adjusted p-values. | C5, C6, C8, C9, A3. age_comparison.md. Survey F(2,14) = 416.96. Largest difference 60+ minus 20–39, +16.15 [14.44, 17.86] mmHg. |
| 7. Upper tail | Connect the 95th percentile to the Phase 2 upper tail. Explain interpolation, resampling unit, seed, sample size, replicate count, binomial ranks, ties and interval widths. | C7. percentile_bootstrap.md. Estimate 156.8 mmHg. Both intervals 155–158 mmHg. Continuous-model coverage 95.32% applies to the rank method only. |
| 8. Interpretation and limits | Return to the BMI question. Discuss age and sex as possible confounders, missing measurements, a single reading, observational design and generalizability. Finish with sources and reproduction instructions. | C6, C9. Avoid diagnoses, causal claims and claims of adjustment. |

## Test plan and interpretation checks

- BMI, two-sided α = 0.05. Null difference zero, alternative nonzero. Distinct people in unpaired groups can share survey clusters. Use their covariance and a design-based t approximation. Under equality and the test assumptions, the probability of an absolute t statistic at least as large as 3.347 is about 0.44%. Keep the magnitude and interval alongside it.
- Age, α = 0.05. Null all three population means equal, alternative at least one differs. Under equality and the design approximation the upper-tail probability for F ≥416.96 is about 3.34 × 10⁻¹³. This global test alone cannot identify the differing groups. For each pair test equality against a two-sided difference with Bonferroni control across three pairs. Distinguish simultaneous difference intervals from pointwise mean intervals.
- Assumptions. Check positive weights and represented clusters, independence across sampling units as approximated by the survey design, and adequate group sizes. For the classroom Welch comparison, discuss independent draws, unequal variances and approximate normality of group means. Treat the median-based spread test as a diagnostic.
- Link to BMI. Weighted ages 40–59 comprise 30.36% of the BMI <30 group and 38.94% of the BMI ≥30 group. The age mix differs and mean SBP varies across ages. This motivates checking confounding later. The age test does not measure how much age explains the BMI gap. See the verification script for these exploratory shares.

## Release checklist

Assignment pages 13 and 18–19.

- [x] Draft and build reports/phase3.pdf. Check the rendered pages and numerical agreement.
- [ ] Review the Git diff and preserve meaningful commits for analysis and reporting. The current local repository shows only the phase-1 tag. Check the Phase 2 release history separately before adding any earlier tag.
- [ ] Tag the finished verified commit phase-3. Confirm the report, code, tables, figures and run guide are present in GitHub.
- [ ] Create and inspect the separate CW ZIP including the PDF, project code, notebooks used, figures, guides and required outputs. Exclude raw XPT files, virtual environments and local editor files. Confirm both submissions.
