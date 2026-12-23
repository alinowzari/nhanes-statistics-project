# Phase 4 assignment and verification checklist

The requirements below come from the Phase 4 section of the assignment,
pages 13–15. The page numbers in the table refer to the six-page report.

| Requirement | Where to find it |
| --- | --- |
| 1. Define and justify the response and predictors | Page 1, cohort and variable table |
| 2. Plot the data and fit the least-squares line | Page 2, fitted line, units and intercept interpretation |
| 3. Report the simple slope, interval and test | Page 2, coefficient table and two-sided test |
| 4. Fit and interpret a multiple regression | Page 3, model equation and profile comparisons |
| 5. Compare slope, R² and residual error | Page 3, fit comparison on the same adults |
| 6. Include a 0/1 categorical variable | Pages 1 and 3, recorded-sex coding and interpretation |
| 7. Examine residuals and influential observations | Page 4, four diagnostic plots and Cook's-distance sensitivity |
| 8. Investigate a transformation if warranted | Page 5, residual spread comparison and validation on the mmHg scale |
| 9. Contrast confidence and prediction intervals | Page 5, age 50 and BMI 30 example |
| 10. Report correlation and relate it to regression | Page 2, Pearson r and R² |
| 11. Check multicollinearity | Page 3, predictor correlations and VIFs |
| Track A. Use a quantitative health outcome | Page 1, first SBP in mmHg |
| Track A. Compare simple and adjusted models | Page 3, same cohort and carefully interpreted slope change |
| Track A. Diagnose the model and evaluate transformation | Pages 4–5 |
| Track A. Explain and compare complex survey regression | Page 6, slopes, weights, strata, clusters and design uncertainty |

All seven analysis scripts reproduced the saved numerical tables and figures
byte for byte in an isolated copy. The independent script checks the raw data
hashes, rebuilds the cohort, and verifies the model results using separate
least-squares calculations. It verifies VIFs from the correlation matrix,
Cook's distances through deletion refits, and the survey covariance for BMI
slopes by perturbing weights in opposite directions within each stratum.
The report was rebuilt, rendered and checked against the generated results.

## Submission files

The Phase 4 deliverables are the [report PDF](../reports/phase4.pdf),
the regression code, the coefficient tables and the diagnostic plots. The
assignment requires the Git tag `phase-4` and a separate CW ZIP archive. The
archive includes the project files and the data download guide. Raw data stay
out of the archive.
