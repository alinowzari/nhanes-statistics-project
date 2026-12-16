# NHANES project napkin

## Curation rules

- Re-prioritize on every read.
- Keep recurring, high-value guidance and at most 10 entries per category.
- Give each entry a date and a concrete “Do instead” action.

## Execution and validation

1. **[2026-12-13] Reuse the verified cohort.**
   Do instead: call `load_analytical_cohort()` in `src/cohort.py`. When rebuilding the cohort, verify 6,064 examined adults, 5,805 unique complete cases and 1,817 first SBP readings at or above 130 mmHg.
2. **[2026-12-13] Use the corrected baseline and audited raw files.**
   Do instead: check the XPT hashes against `phase2/tables/analysis_audit.json` and use the corrected numerical ledgers for comparisons. The archived Phase 1 PDF predates the BMI boundary and weighted sex-label corrections.
3. **[2026-12-13] Check simulations against a theoretical benchmark when available.**
   Do instead: record the seed and sampling mechanism, then verify the simulated center and spread against the corresponding theoretical quantities.

## Statistical methods

1. **[2026-12-13] Carry the survey design into population uncertainty.**
   Do instead: use `WTMEC2YR`, `SDMVSTRA` and `SDMVPSU`. Define the examination survey design before selecting the adult complete-case domain. Label equal-probability resampling exercises explicitly.
2. **[2026-12-13] Preserve the outcome definition and units.**
   Do instead: write “first SBP ≥130 mmHg” for the binary outcome, use percentage points for differences in proportions and mmHg for differences in SBP. Describe crude group comparisons as unadjusted associations.

## User directives

1. **[2026-12-13] Work through the project one task at a time.**
   Do instead: explain the statistical idea, apply it to the NHANES data and verify the result before moving to the next item in `phase3/README.md`.

2. **[2026-12-13] Apply project changes in the Desktop checkout.**
   Do instead: use the checkout open in VS Code and verify scripts with its `.venv/bin/python`.
