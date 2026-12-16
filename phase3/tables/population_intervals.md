# Task 3 · Survey-based population estimates

NHANES August 2021–August 2023. The examination design includes 8,860
examined participants. The analysis domain contains 5,805 adults aged
20 or older with both BMI and first SBP recorded. The target population is
civilian, noninstitutionalized U.S. adults aged 20 or older.

| Quantity | Raw estimate | MEC-weighted estimate | Design SE | 95% confidence interval |
| --- | ---: | ---: | ---: | ---: |
| Mean first SBP | 123.02 mmHg | 121.22 mmHg | 0.348 mmHg | 120.48 to 121.96 mmHg |
| Proportion with first SBP ≥130 mmHg | 31.30% | 27.06% | 0.869 percentage points | 25.21% to 28.91% |

The point estimates are weighted means using `WTMEC2YR`. For the proportion,
a reading at or above 130 contributes a 1 and a lower reading contributes a 0.
Taylor linearization estimates each standard error using primary sampling unit
(PSU) totals within the survey strata. The PSU is identified by the pair of
`SDMVSTRA` and `SDMVPSU`. Records outside the domain contribute zero to the totals
while preserving the examination design.

The domain represents 30 PSUs across 15 strata, giving
15 design degrees of freedom and a two-sided 95% t multiplier of 2.131.
Each interval is the weighted estimate plus or minus that multiplier times its
design standard error. Across repeated surveys using the same design and
analysis, approximately 95% of such intervals would cover the corresponding
target quantity under the method's assumptions.

These estimates use complete cases. If adults missing BMI or SBP differ from
those retained, the estimates can be affected. The SBP threshold refers to a
single recorded reading.

Methods: [CDC NHANES variance estimation](https://wwwn.cdc.gov/nchs/nhanes/tutorials/varianceestimation.aspx)
and [SAS SURVEYMEANS calculation for weighted means](https://support.sas.com/documentation/cdl/en/statug/65328/HTML/default/statug_surveymeans_details09.htm).
