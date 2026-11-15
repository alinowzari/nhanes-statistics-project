# Statistical Foundations to Reproducible Research — NHANES 2021–2023

* **Author:** Ali Nowzari
* **Student ID:** 403100292
* **Course:** Statistics (Fall 1405 / 2026)
* **Dataset Track:** Track A — CDC/NCHS National Health and Nutrition Examination Survey (NHANES August 2021–August 2023)

---

## Project overview

This five-phase statistics project uses NHANES August 2021–August 2023 to study how body mass index (BMI) and first systolic blood pressure (SBP) vary by age and sex. The first two phases use the same 5,805 examined adults aged 20 or older with both measurements available.

The [project card](PROJECT_CARD.md) describes the research question, variables, and target population. The [data guide](data/README.md) documents the three shared CDC source files.

| Phase | Scope | Files |
| --- | --- | --- |
| 1 · Descriptive analysis | Cohort construction, summary statistics, and exploratory plots | [Phase guide](phase1/README.md) · [Submission PDF](reports/phase1.pdf) |
| 2 · Probability and distributions | Raw and survey-weighted probabilities, conditional probabilities, count and normal models, covariance, and Bayes' theorem | [Phase guide](phase2/README.md) · [Submission PDF](reports/phase2.pdf) · [LaTeX source](phase2/reports/phase2.tex) · [Numerical tables](phase2/reports/computed_metrics.txt) |

## Set up the shared data

From the repository root, install the Python dependencies and download the three public-use data files:

~~~sh
python -m pip install -r requirements.txt
python src/download_data.py
~~~

## Reproduce the analyses

Run either phase from the repository root after setup.

**Phase 1**

~~~sh
python phase1/src/phase1_analysis.py
~~~

The script writes [figures](phase1/figures/) and a [numerical ledger](phase1/reports/computed_metrics.txt). The archived Phase 1 submission reflects the original analysis. The Phase 2 report documents the corrections to the BMI 18.5 boundary and the weighted sex percentages.

**Phase 2**

~~~sh
python phase2/src/phase2_analysis.py
python phase2/validate_analysis.py
~~~

The analysis writes [tables](phase2/tables/) and [figures](phase2/figures/). The audit verifies the cohort and selected calculations and records the source file hashes and software versions in [analysis_audit.json](phase2/tables/analysis_audit.json).

See the [Phase 2 guide](phase2/README.md#rebuild-the-pdf) for LaTeX build instructions. The report and TXT ledger are snapshots of the audited analysis.
