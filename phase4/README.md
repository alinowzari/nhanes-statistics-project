# Phase 4 · BMI and first systolic blood pressure

## Task 1 · Research question and variables

Among adults aged 20 or older in NHANES August 2021–August 2023, how much does
mean first systolic blood pressure (SBP) differ per one-unit higher BMI?
How does this estimate change after accounting for age and recorded sex?

Use the same 5,805 complete cases as Phase 3. Of 6,064 examined adults,
259 lacked BMI, first SBP or both. Each SEQN represents one adult.
The preliminary exploration informed this plan. The comparisons are observational.

| Field | Role and rationale |
| --- | --- |
| BPXOSY1 | Outcome in mmHg. Keeping the first reading preserves continuity with earlier phases and lets us measure differences in pressure. |
| BMXBMI | Main predictor in kg/m². Use the recorded value to estimate the slope over the observed BMI range. |
| RIDAGEYR | Age in years. Mean SBP varied by age in Phase 3 and age composition differed by BMI group. The public code 80 includes all ages 80 and above. |
| RIAGENDR | Recorded sex. Earlier descriptive results varied by sex. The derived female indicator maps 1 (male) to 0 and 2 (female) to 1. Male is the reference group. |

Start with ordinary least squares including an intercept and BMI. Add age and
the female indicator to the second model. Compare the BMI slopes on identical
rows. The adjusted slope describes a mean difference at a fixed recorded age
and sex. Check whether a common linear slope fits the data in Task 6.

Retain WTMEC2YR, SDMVSTRA and SDMVPSU for survey analysis. For population
inference, define the full examination design before selecting the adult
complete-case domain, as in Phase 3.

From the repository root with the [source files](../data/README.md) available, run

~~~sh
.venv/bin/python -m phase4.src.prepare_data
~~~

The loader returns participant records in memory. The script saves only
[aggregate sample checks](tables/sample.md).

## Task 2 · Correlation and the least-squares line

Plot BMI on the horizontal axis and first SBP on the vertical axis.
Pearson's r summarizes the direction and strength of a straight-line pattern.
The least-squares line minimizes the sum of squared differences between observed
and fitted SBP. The slope measures the fitted SBP difference per BMI unit.
Use BMI 25 as an additional reference point within the observed range.

From the repository root, run

~~~sh
.venv/bin/python -m phase4.src.bmi_sbp_line
~~~

See the [scatterplot](figures/bmi_sbp_line.png) and
[unweighted fit summary](tables/bmi_sbp_line.md).

## Task 3 · Simple linear regression and the BMI slope

Fit the same unweighted BMI-only line and test a zero slope against a
two-sided alternative at the 5% level. Use the residual scatter and spread
in BMI to compute the slope's standard error. Report the coefficient,
conventional t test and confidence interval.

From the repository root, run

~~~sh
.venv/bin/python -m phase4.src.simple_regression
~~~

See the [regression results and assumptions](tables/simple_regression.md).

## Task 4 · Multiple linear regression

Fit first SBP on BMI, recorded age and the female indicator in the same
sample. Use BMI 25, age 50 and male as the intercept reference profile.
Compare the BMI slopes before and after adjustment.

From the repository root, run

~~~sh
.venv/bin/python -m phase4.src.multiple_regression
~~~

See the [coefficient table and worked examples](tables/multiple_regression.md).

## Task 5 · Model fit and multicollinearity

Compare the BMI slopes, R² and residual standard errors on identical rows.
Use Pearson correlations and variance inflation factors to assess how much
the BMI, age and recorded-sex predictors overlap.

From the repository root, run

~~~sh
.venv/bin/python -m phase4.src.compare_models
~~~

See the [model comparison and collinearity results](tables/model_comparison.md).

## Task 6 · Residual diagnostics and influence

Inspect residual patterns and Cook's distance for the adjusted model. Check
how the BMI slope responds to removing the five most influential observations
as a sensitivity analysis. Compare log SBP and an exploratory age by recorded
sex interaction with the original model on shared validation folds.

From the repository root, run

~~~sh
.venv/bin/python -m phase4.src.diagnostics
~~~

See the [diagnostic figure](figures/adjusted_diagnostics.png) and
[diagnostic results](tables/diagnostics.md).

## Task 7 · Confidence intervals, prediction intervals and survey design

Compare the conventional OLS 95% interval for mean first SBP and the interval
for one new reading at age 50, BMI 30 and recorded sex female. Compare the BMI
slopes under ordinary OLS and the full examination survey design.

From the repository root, run

~~~sh
.venv/bin/python -m phase4.src.intervals_and_survey
~~~

See the [profile intervals and survey comparison](tables/intervals_and_survey.md).

## Task 8 · Verification and final report

See the [assignment checklist](verification.md), [final report](../reports/phase4.pdf)
and [editable source](reports/phase4.tex).

Regenerate the analysis and verify the results from the project root.

~~~sh
(
  set -e
  for step in prepare_data bmi_sbp_line simple_regression multiple_regression compare_models diagnostics intervals_and_survey verify_results
  do
    .venv/bin/python -B -m "phase4.src.$step"
  done
)
~~~

The verified run used Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1
and Matplotlib 3.11.2. With Tectonic installed, rebuild the report from
the project root after regenerating the figures.

~~~sh
(cd phase4/reports && tectonic --outdir ../../reports phase4.tex)
~~~

## Progress

- [x] 1. Define the question and verify the analysis sample.
- [x] 2. Plot BMI against SBP and learn correlation and least squares.
- [x] 3. Fit the simple model and test the slope.
- [x] 4. Fit and interpret the adjusted model.
- [x] 5. Compare fit and check multicollinearity.
- [x] 6. Inspect residuals and influence. Investigate transformations if warranted.
- [x] 7. Compare mean and individual intervals and address survey weighting.
- [x] 8a. Verify results against the assignment and draft the report.
- [x] 8b. Review and finalize the report and submission files.
