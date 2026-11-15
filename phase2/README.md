# Phase 2 — Probability and Probability Distributions

## Final report

- [LaTeX report source](reports/phase2.tex)
- [Compiled report](reports/phase2.pdf) ([submission copy](../reports/phase2.pdf))
- [Numerical tables and audit snapshot](reports/computed_metrics.txt)

The report covers Tasks 1–9 and NHANES A1–A4 using the same 5,805 adults as Phase 1. It documents the BMI boundary and weighted sex corrections and explains the limits of the descriptive results.

## Rebuild the PDF

To rebuild the PDF with a LaTeX installation, run from `phase2/reports/`:

~~~sh
pdflatex phase2.tex
pdflatex phase2.tex
~~~

Alternatively, run `tectonic phase2.tex` from the same directory. The source
loads the existing figures from `../figures/`. Copy the rebuilt PDF to
`reports/phase2.pdf` at the repository root for submission.

The report and text ledger are snapshots of the audited analysis. If the
analysis changes, refresh their tables and narrative after rerunning both
the analysis and the audit; compilation alone does not update statistics.

## Task notes and tables

See the [project card](../PROJECT_CARD.md) and the [shared NHANES data](../data/README.md). Phase 2 builds on the same analytical cohort as Phase 1.

[Tasks 1 and 2 and NHANES requirement A4](reports/tasks_1_and_2.md) define the BMI and SBP events, interpret their marginal and joint probabilities, and document the Phase 1 corrections. The [generated probability tables](tables/event_probabilities.md) show the four event combinations and compare raw and weighted estimates.

[Tasks 3 and 4 and NHANES requirement A1](reports/tasks_3_and_4.md) interpret the [conditional probability and independence tables](tables/conditional_probabilities_and_independence.md).

[Tasks 5 and 6 and NHANES requirements A2 and A3](reports/tasks_5_and_6.md) compare threshold counts with a binomial model and assess a normal approximation for individual SBP readings. The [model diagnostics](tables/sbp_model_diagnostics.md) link to the generated figures.

[Tasks 7, 8, and 9](reports/tasks_7_8_and_9.md) interpret the [empirical moments, covariance, and Bayes calculations](tables/moments_covariance_and_bayes.md).

## Reproduce the analysis

Follow the [shared setup](../README.md#set-up-the-shared-data), then run the analysis from the repository root.

~~~sh
python phase2/src/phase2_analysis.py
~~~

The script reads the shared data and writes tables to `phase2/tables/` and plots to `phase2/figures/`. The course submission PDF belongs at `reports/phase2.pdf` relative to the repository root.

## Verify the analysis

After running the analysis, run the independent audit from the repository root.

~~~sh
python phase2/validate_analysis.py
~~~

The audit reconstructs the cohort with left joins, checks the Phase 1 BMI boundaries and sex-weight alignment using small fixtures, and verifies event counts, subgroup denominators, moments, and model formulas. It writes `phase2/tables/analysis_audit.json` with input file hashes and the package versions used.

The main script runs all nine tasks. It uses `src/cohort.py` for shared data preparation, `sbp_distributions.py` for the simulation and normal diagnostics, and `moments_and_bayes.py` for the final three tasks. Paths are resolved relative to the scripts, so the main command also works when invoked by absolute path from another directory.

Eligibility uses examination status together with the recorded measurements and examination weight. Some XPORT readers turn stored zero weights into tiny positive values, so a positive weight alone is insufficient to identify examined participants. All 6,064 examined adults appear in the merged cohort, and 259 have missing BMI or first SBP, leaving 5,805.
