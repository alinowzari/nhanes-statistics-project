"""Recompute Phase 4 statistics independently and check the generated tables."""
from hashlib import sha256
from pathlib import Path
import json

import numpy as np
import pandas as pd
from scipy import stats

PHASE = Path(__file__).resolve().parents[1]
ROOT = PHASE.parent


def check(table, *results):
    text = " ".join((PHASE / "tables" / f"{table}.md").read_text().split())
    for result in results:
        if result not in text:
            raise ValueError(f"{table} is missing verified result {result!r}")
    print(f"Verified {table}")


def reconstruct():
    audit = json.loads((ROOT / "phase2/tables/analysis_audit.json").read_text())
    def read(name):
        path = ROOT / "data" / name
        if sha256(path.read_bytes()).hexdigest() != audit["raw_file_sha256"][name]:
            raise ValueError(f"Unexpected raw-file hash for {name}")
        return pd.read_sas(path, encoding=None).set_index("SEQN")

    exam = read("DEMO_L.XPT").query("RIDSTATR == 2")
    adults = exam.query("RIDAGEYR >= 20").join(read("BMX_L.XPT").BMXBMI).join(read("BPXO_L.XPT").BPXOSY1)
    cohort = adults.dropna(subset=["BMXBMI", "BPXOSY1"])
    np.testing.assert_equal([len(exam), len(adults), len(cohort), cohort.index.nunique(),
                             cohort.BPXOSY1.ge(130).sum()], [8860, 6064, 5805, 5805, 1817])
    if set(cohort.RIAGENDR) != {1, 2}:
        raise ValueError("Unexpected recorded sex codes.")
    return cohort


def row_ols(x, y):
    information = x.T @ x
    estimates = np.linalg.solve(information, x.T @ y)
    residuals = y - x @ estimates
    df = len(y) - x.shape[1]
    variance = residuals @ residuals / df
    covariance = variance * np.linalg.inv(information)
    return estimates, residuals, variance, covariance, df


def coefficients(table, terms, fit):
    estimates, _, _, covariance, df = fit
    for name, estimate, se in zip(terms, estimates, np.sqrt(np.diag(covariance))):
        lo, hi = stats.t.interval(.95, df, loc=estimate, scale=se)
        test = estimate / se
        p = 2 * stats.t.sf(abs(test), df)
        shown_p = f"{p:.4g}" if p > 0 else "< 1e-300"
        check(table, f"| {name} | {estimate:.5f} | {se:.5f} | [{lo:.5f}, {hi:.5f}] | {test:.3f} | {shown_p} |")


def survey_slope(d, x, y, name):
    weights = d.WTMEC2YR.to_numpy()

    def refit(w):
        return np.linalg.solve(x.T @ (x * w[:, None]), x.T @ (w * y))

    beta = refit(weights)
    derivatives = []
    for stratum in sorted(d.SDMVSTRA.unique()):
        in_stratum = d.SDMVSTRA.eq(stratum).to_numpy()
        psus = np.unique(d.SDMVPSU.to_numpy()[in_stratum])
        np.testing.assert_equal(len(psus), 2)
        step = weights * in_stratum * np.where(d.SDMVPSU.eq(psus[0]), 1e-4, -1e-4)
        derivatives.append((refit(weights + step) - refit(weights - step)) / 2e-4)
    df = len(derivatives)
    np.testing.assert_equal(df, 15)
    se = np.linalg.norm(np.array(derivatives)[:, 1])
    lo, hi = stats.t.interval(.95, df, loc=beta[1], scale=se)
    p = 2 * stats.t.sf(abs(beta[1] / se), df)
    check("intervals_and_survey", f"| {name}, survey design | {beta[1]:+.5f} | "
          f"{se:.5f} | [{lo:+.5f}, {hi:+.5f}] | {df} | {p:.4f} |")


def diagnostics(x, y, fit):
    estimates, residuals, variance, _, _ = fit
    leverage = np.sum((x @ np.linalg.inv(x.T @ x)) * x, axis=1)
    cook = (residuals / (1 - leverage))**2 * leverage / (x.shape[1] * variance)
    top = np.argsort(cook)[-5:][::-1]
    for rank, i in enumerate(top, 1):
        keep = np.arange(len(y)) != i
        deleted = row_ols(x[keep], y[keep])[0]
        predicted_change = x @ (estimates - deleted)
        np.testing.assert_allclose(cook[i], predicted_change @ predicted_change / (x.shape[1] * variance))
        check("diagnostics", f"| {rank} | {residuals[i]:+.2f} | {leverage[i]:.5f} | {cook[i]:.5f} |")
    keep = np.ones(len(y), dtype=bool)
    keep[top] = False
    sensitivity = row_ols(x[keep], y[keep])[0]
    augmented = np.column_stack((x, x[:, 2] * x[:, 3]))
    log_residuals = row_ols(x, np.log(y))[1]
    predictions = np.empty((len(y), 3))
    for validation in np.array_split(np.random.default_rng(2026).permutation(len(y)), 5):
        training = np.setdiff1d(np.arange(len(y)), validation)
        base = row_ols(x[training], y[training])[0]
        log_fit, log_e, *_ = row_ols(x[training], np.log(y[training]))
        interaction = row_ols(augmented[training], y[training])[0]
        predictions[validation] = np.column_stack((x[validation] @ base,
            np.exp(x[validation] @ log_fit) * np.exp(log_e).mean(),
            augmented[validation] @ interaction))
    rmse = np.sqrt(np.mean((y[:, None] - predictions)**2, axis=0))
    bins = pd.qcut(x @ estimates, 5)
    for rank, group in enumerate(bins.categories, 1):
        i = bins == group
        check("diagnostics", f"| {rank} | {(x[i] @ estimates).mean():.2f} | "
              f"{residuals[i].mean():+.2f} | {residuals[i].std(ddof=1):.2f} | {log_residuals[i].std(ddof=1):.4f} |")
    check("diagnostics", f"{(cook > 4/len(y)).sum()} observations", f"{sensitivity[1]:+.5f} mmHg per BMI unit.",
          f"skewness is {stats.skew(residuals):.2f}", *(f"{value:.3f} |" for value in rmse))


def main():
    d = reconstruct()
    bmi, y, age = (d[name].to_numpy() for name in ("BMXBMI", "BPXOSY1", "RIDAGEYR"))
    for field in ["BPXOSY1", "BMXBMI", "RIDAGEYR"]:
        v = d[field]
        check("sample", f"| {field} | {len(v):,} | {v.mean():.2f} | {v.std():.2f} | {v.min():g} | {v.max():g} |")
    check("sample", f"{d.RIAGENDR.eq(1).sum():,} male and {d.RIAGENDR.eq(2).sum():,} female",
          f"{d.RIDAGEYR.eq(80).sum():,} adults aged 80 or older")
    r = stats.pearsonr(bmi, y).statistic
    x = np.column_stack((np.ones(len(d)), bmi - 25, age - 50, d.RIAGENDR.eq(2)))
    simple = row_ols(np.column_stack((x[:, 0], bmi)), y)
    adjusted = row_ols(x, y)
    check("bmi_sbp_line", f"Pearson r | {r:.5f}", f"{simple[0][1]:+.5f}", f"{r*r:.6f} ({r*r:.3%})")
    coefficients("simple_regression", ("Intercept at BMI 0", "BMI"), simple)
    coefficients("multiple_regression", ("Intercept at BMI 25, age 50, male", "BMI", "Recorded age", "Female indicator"), adjusted)
    fit_r2 = [1 - residuals @ residuals / np.sum((y - y.mean())**2) for _, residuals, *_ in (simple, adjusted)]
    check("model_comparison", f"| {fit_r2[0]:.3%} | {fit_r2[1]:.3%} |",
          f"| {np.sqrt(simple[2]):.2f} | {np.sqrt(adjusted[2]):.2f} |")
    correlations = np.corrcoef(x[:, 1:], rowvar=False)
    for name, correlation_row, vif in zip(("BMI", "Recorded age", "Female indicator"),
                                          correlations, np.diag(np.linalg.inv(correlations))):
        check("model_comparison", f"| {name} | " + " | ".join(f"{v:.4f}" for v in correlation_row) + " |",
              f"| {name} | {1 - 1/vif:.3%} | {vif:.4f} |")
    diagnostics(x, y, adjusted)
    b, _, variance, covariance, df = adjusted
    profile = np.array([1, 5, 0, 1])
    for label, extra in (("Mean first SBP for adults with this profile", 0),
                         ("One new first SBP reading for an adult with this profile", variance)):
        lo, hi = stats.t.interval(.95, df, loc=profile @ b, scale=np.sqrt(profile @ covariance @ profile + extra))
        check("intervals_and_survey", f"| {label} | {lo:.2f} | {hi:.2f} |")
    survey_slope(d, x[:, :2], y, "BMI only")
    survey_slope(d, x, y, "BMI + age + recorded sex")
    print("All independent Phase 4 checks passed.")


if __name__ == "__main__":
    main()
