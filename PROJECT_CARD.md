# Project Card: NHANES 2021–2023 Analysis

- **Author:** Ali Nowzari
- **Student ID:** 403100292
- **Track:** Track A — CDC/NCHS National Health and Nutrition Examination Survey
- **Project status:** Phase 1 descriptive analysis and Phase 2 probability analysis complete
- **Verified Git tag:** `phase-1`

## 1. Dataset and Cycle

CDC/NCHS NHANES August 2021–August 2023 public-use files are joined on the participant identifier `SEQN`. The [shared data guide](data/README.md) documents the sources and download command.

| File | Contents used in the project |
| --- | --- |
| `DEMO_L.XPT` | Age and recorded sex, interview and examination status, weights, and survey design variables |
| `BMX_L.XPT` | Body measures, including BMI and waist circumference |
| `BPXO_L.XPT` | Oscillometric blood pressure measurements, including the first systolic and paired diastolic readings |

## 2. Working Title

An Empirical Investigation of Body Mass Index, Systolic Blood Pressure, and Demographic Structure in US Adults (NHANES 2021–2023).

## 3. Primary Statistical Question

Among US adults aged 20 years or older, how do BMI and first systolic blood pressure (SBP) vary by age and recorded sex? How strongly are BMI and first SBP associated after accounting for age and sex, and how do NHANES survey weights affect the estimates?

- **Phase 1:** Describe the distribution of each measurement and explore patterns across age, sex, and BMI groups.
- **Phase 2:** Estimate how often BMI ≥ 30 kg/m² and first SBP ≥ 130 mmHg occur separately, jointly, and within subgroups. Compare raw and weighted probabilities, assess departure from the independence benchmark, and evaluate probability models for SBP event counts and individual readings.
- **Later phases:** Quantify uncertainty for selected estimates and examine the BMI–SBP association after accounting for age and sex.

## 4. Unit of Observation and Target Population

- **Unit of observation:** One examined participant per row, uniquely identified by `SEQN`.
- **Target population:** Civilian, noninstitutionalized US adults aged 20 years or older.
- **Analytical cohort:** All 6,064 examined adults (`RIDSTATR = 2`) appear in the three-file join. Eligibility is verified using examination status and a valid MEC weight. Among those adults, 94 lack BMI, 201 lack first SBP, and 36 lack both. Excluding 259 participants (4.27%) with either measurement missing leaves **5,805 complete cases** for both phases.

## 5. Key Variables and Measurement Scales

| Variable | Measurement and role |
| --- | --- |
| `SEQN` | Nominal participant identifier and join key |
| `RIDSTATR` | Nominal participation status used to verify examination eligibility |
| `BMXBMI` | Quantitative BMI in kg/m², the primary explanatory variable |
| `BPXOSY1` | Quantitative first oscillometric SBP in mmHg, the primary outcome |
| `RIDAGEYR` | Age in completed years, top-coded at 80. The ordinal groups are 20–39, 40–59, and 60+ |
| `RIAGENDR` | Binary nominal recorded sex code (1 = male, 2 = female) |
| `WTMEC2YR` | Mobile Examination Center (MEC) examination weight used for weighted estimates |
| `SDMVSTRA`, `SDMVPSU` | Masked strata and primary sampling unit identifiers retained for design-aware inference |

Phase 1 groups BMI into four ordered categories using cutoffs at 18.5, 25, and 30 kg/m². It groups first SBP using cutoffs at 120, 130, and 140 mmHg. Phase 2 defines two binary events, **A** for BMI ≥ 30 kg/m² and **B** for first SBP ≥ 130 mmHg. Event B refers to one recorded reading.

## 6. Analysis Scope and Phase 2 Results

The project is cross-sectional and observational. Phase 2 uses equal weight per record for raw probabilities, and normalizes MEC weights over the retained records for weighted probabilities. Conditional estimates use the corresponding subgroup denominator.

| Phase 2 event | Count | Raw | MEC weighted |
| --- | ---: | ---: | ---: |
| BMI ≥ 30 kg/m² | 2,375 | 40.91% | 40.12% |
| First SBP ≥ 130 mmHg | 1,817 | 31.30% | 27.06% |
| Both thresholds | 774 | 13.33% | 12.00% |

The observed joint probability exceeds the independence benchmark by 0.53 percentage points in the raw data and 1.15 points with MEC weighting. These are descriptive differences. The binomial model closely approximates counts in the simulated subsets of 50, and the fitted normal model understates the upper tail of individual SBP readings.

## 7. Working Hypothesis and Limitations

The working hypothesis is that higher BMI is associated with higher first SBP and that age and sex may contribute to the unadjusted pattern. Estimating the adjusted association is a question for a later phase.

- **Observational design:** The cross-sectional data support descriptions and associations. Causal effects require additional evidence and assumptions.
- **Selection and survey design:** Complete-case exclusions can affect estimates. MEC weights address survey selection and adjustment. Population inference also requires accounting for survey stratification and clustering.
- **Measurement:** SBP comes from one recorded examination reading. Exact ages above 80 are unavailable in the public-use file.

## 8. Corrections and Deliverables

- **BMI boundary:** Six participants with BMI exactly 18.5 were assigned to the normal BMI category in the corrected analysis. The underweight count fell from 83 to 77. The analytical cohort and the BMI ≥ 30 event count stayed the same.
- **Weighted sex percentages:** Aligning the totals with the sex labels gives 48.89% male and 51.11% female. The archived Phase 1 PDF reflects the original results.

| Deliverable | Links |
| --- | --- |
| Phase 1 | [Guide](phase1/README.md) · [Archived submission](reports/phase1.pdf) · [Corrected numerical ledger](phase1/reports/computed_metrics.txt) |
| Phase 2 | [Guide and reproducibility instructions](phase2/README.md) · [Submission](reports/phase2.pdf) · [LaTeX source](phase2/reports/phase2.tex) · [Numerical ledger](phase2/reports/computed_metrics.txt) · [Analysis audit](phase2/tables/analysis_audit.json) |
