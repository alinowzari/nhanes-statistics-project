# Phase 1 — Descriptive Statistics

Phase 1 builds the NHANES 2021–2023 analytical cohort of 5,805 adults and describes BMI and first systolic blood pressure by age and sex.

- [Project card](../PROJECT_CARD.md) defines the research question, variables, and analytical cohort.
- [Shared data guide](../data/README.md) documents the source files and how to download them.
- [Analysis code](src/phase1_analysis.py) builds the cohort and generates the descriptive outputs.
- [Statistical tables](reports/computed_metrics.txt) and [figures](figures/) contain the analysis outputs.
- [Report PDF](reports/phase1.pdf) and [LaTeX source](reports/phase1.tex) document the methods and results.

To reproduce the analysis, follow the setup in the [root README](../README.md), then run this command from the repository root:

```sh
python phase1/src/phase1_analysis.py
```

The script writes the statistical tables to `phase1/reports/` and the plots to `phase1/figures/`. The [submission PDF](../reports/phase1.pdf) is at the course-required path.

The [Phase 2 README](../phase2/README.md) records two corrections identified in the Phase 1 results for the probability analysis.

The Phase 1 PDFs preserve the original report. The regenerated ledger and BMI-by-sex boxplot reflect the corrections documented in [the Phase 2 report draft](../phase2/reports/tasks_1_and_2.md).
