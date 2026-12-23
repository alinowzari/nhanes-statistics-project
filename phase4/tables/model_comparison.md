# Task 5 · Model fit and multicollinearity

Both unweighted models use the same 5,805 adults and the same outcome,
first systolic blood pressure (SBP). Each model includes an intercept.

| Quantity | BMI only | BMI + age + recorded sex |
| --- | ---: | ---: |
| BMI slope (mmHg per BMI unit) | +0.05489 | +0.07423 |
| Conventional standard error of BMI slope | 0.03390 | 0.03112 |
| R² | 0.045% | 16.116% |
| Residual degrees of freedom | 5,803 | 5,801 |
| Residual standard error (mmHg) | 18.46 | 16.92 |

R² measures the fraction of total squared SBP variation accounted for by the
fitted model in this sample. Residual standard error is the square root of
the residual sum of squares divided by the residual degrees of freedom. It
measures the scale of the residuals in mmHg. Adding age and recorded sex
raised R² by 16.07 percentage points and
reduced residual standard error by 1.55 mmHg.
These fit summaries describe the observed sample. The R² gain reflects the two
added predictors jointly. The BMI slope rose slightly after adjustment.

## Pearson correlations between predictors

| Predictor | BMI | Recorded age | Female indicator |
| --- | ---: | ---: | ---: |
| BMI | 1.0000 | 0.0001 | 0.0614 |
| Recorded age | 0.0001 | 1.0000 | -0.0146 |
| Female indicator | 0.0614 | -0.0146 | 1.0000 |

## Variance inflation factors

For each predictor, regress it on the other two predictors with an intercept.
With auxiliary R² from that regression, VIF = 1 / (1 − auxiliary R²).

| Predictor | Auxiliary R² | VIF |
| --- | ---: | ---: |
| BMI | 0.377% | 1.0038 |
| Recorded age | 0.021% | 1.0002 |
| Female indicator | 0.398% | 1.0040 |

All three VIFs are close to 1, so overlap between these predictors adds
little to coefficient variance in this specification. At a fixed residual
variance and predictor spread, the BMI VIF corresponds to a standard-error
multiplier of 1.0019. The actual BMI standard error also
depends on residual variation, which fell when age and recorded sex were added.
