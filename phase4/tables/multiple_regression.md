# Task 4 · Multiple linear regression

The model fits first SBP in 5,805 adults, the same sample as the
BMI-only model. Every adult contributes equally. BMI and recorded age are
centered at 25 kg/m² and 50 years. The recorded-sex
indicator is 0 for male and 1 for female. Centering makes the intercept the
fitted mean for the reference profile.

| Term | Estimate | Standard error | 95% CI | t statistic | Two-sided p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Intercept at BMI 25, age 50, male | 123.57740 | 0.36002 | [122.87162, 124.28317] | 343.251 | < 1e-300 |
| BMI | 0.07423 | 0.03112 | [0.01322, 0.13524] | 2.385 | 0.0171 |
| Recorded age | 0.41059 | 0.01299 | [0.38511, 0.43606] | 31.598 | 2.425e-202 |
| Female indicator | -4.54396 | 0.44713 | [-5.42049, -3.66742] | -10.163 | 4.629e-24 |

Coefficients are in mmHg for the stated comparison. The BMI and age slopes
are per BMI unit and per recorded year, respectively. The tests use
5,801 residual degrees of freedom.

| Example profile | Fitted mean first SBP (mmHg) | Difference from reference (mmHg) |
| --- | ---: | ---: |
| Age 50, BMI 25, male | 123.58 | Reference |
| Age 50, BMI 30, male | 123.95 | +0.37 |
| Age 60, BMI 25, male | 127.68 | +4.11 |
| Age 50, BMI 25, female | 119.03 | -4.54 |

The BMI slope goes from +0.05489 without adjustment to
+0.07423 mmHg per BMI unit holding recorded age and sex fixed.
The change is +0.01934 mmHg per unit. For five BMI
units, the fitted difference goes from +0.27 to
+0.37 mmHg. The adjusted 95% interval for the five-unit
comparison is [+0.07, +0.68] mmHg.
The additive model estimates the same BMI slope at all ages and for both sexes.

The intervals and tests use conventional OLS assumptions, including
independent errors and constant error variance. This unweighted fit does
not account for NHANES clustering or stratification. These are associations
in an observational study.
