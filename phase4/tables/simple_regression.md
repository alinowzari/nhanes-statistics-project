# Task 3 · Simple linear regression and the BMI slope

The unweighted model estimates mean first SBP from BMI in 5,805 adults.
The BMI coefficient measures a fitted difference in mmHg per one-unit higher
BMI (kg/m²). The intercept is in mmHg and corresponds to BMI 0, outside the
observed range.

| Term | Estimate | Standard error | 95% CI | t statistic | Two-sided p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Intercept at BMI 0 | 121.38471 | 1.03659 | [119.35260, 123.41682] | 117.100 | < 1e-300 |
| BMI | 0.05489 | 0.03390 | [-0.01156, 0.12135] | 1.619 | 0.1054 |

Residual standard error is 18.46 mmHg, R² is 0.045%, and
the t tests use 5,803 residual degrees of freedom.

The two-sided BMI test compares a zero slope with a nonzero slope at α = 0.05.
If the underlying slope were zero and the reference model held, the chance of
getting an absolute t statistic at least as large as 1.619
would be about 10.5%. The interval includes zero, and the test
does not reject a zero slope at the 5% level.

For a comparison across five BMI units, the estimated difference is
+0.27 mmHg, with a 95% interval from
-0.06 to +0.61 mmHg.

These are conventional OLS standard errors and intervals. The reference model
uses a linear conditional mean, independent errors, and constant error variance.
Normally distributed errors give the exact t reference distribution under these
assumptions. NHANES uses stratified cluster sampling, so this classroom analysis
does not give design-based population inference. The slope describes a linear
association without adjustment for age or recorded sex.
