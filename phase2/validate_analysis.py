"""Run after phase2_analysis.py to independently verify the current NHANES release."""
from pathlib import Path
import ast
import hashlib
import json
import sys
import platform

import numpy as np
import pandas as pd
from scipy import stats
import scipy
import matplotlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cohort import load_analytical_cohort


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    f, adults, flow = load_analytical_cohort()
    check(flow == (11933, 8860, 7801, 7801, 6064), "Unexpected source or merge counts")
    check(len(f) == 5805 and f.SEQN.is_unique, "Unexpected analytical cohort")
    d = pd.read_sas(ROOT / "data/DEMO_L.XPT", encoding=None)
    b = pd.read_sas(ROOT / "data/BMX_L.XPT", encoding=None)
    bp = pd.read_sas(ROOT / "data/BPXO_L.XPT", encoding=None)
    examined = d.loc[(d.RIDAGEYR >= 20) & (d.RIDSTATR == 2)]
    check(set(examined.SEQN) == set(adults.SEQN), "Examined adult IDs lost during merging")
    # Left joins reconstruct eligibility independently of the production inner joins.
    reference = examined[["SEQN", "WTMEC2YR"]].merge(
        b[["SEQN", "BMXBMI"]], how="left", on="SEQN"
    ).merge(bp[["SEQN", "BPXOSY1"]], how="left", on="SEQN")
    reference = reference.dropna(subset=["BMXBMI", "BPXOSY1"])
    check(set(reference.SEQN) == set(f.SEQN), "Cohort differs from independent reconstruction")
    check(adults.BMXBMI.isna().sum() == 94 and adults.BPXOSY1.isna().sum() == 201,
          "Missingness counts changed")
    check((adults.BMXBMI.isna() & adults.BPXOSY1.isna()).sum() == 36, "Missing overlap changed")

    # Execute the actual Phase 1 bin expression and frequency function on boundary
    # and reversed-category fixtures without running the report-generating script.
    tree = ast.parse((ROOT / "phase1/src/phase1_analysis.py").read_text(encoding="utf-8-sig"))
    scope = {"pd": pd, "np": np, "df": pd.DataFrame(
        {"BMXBMI": [18.4, 18.5, 24.9, 25, 29.9, 30]})}
    nodes = [node for node in tree.body if
             (isinstance(node, ast.FunctionDef) and node.name == "build_frequency_table") or
             (isinstance(node, ast.Assign) and
              any(isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant)
                  and t.slice.value == "BMI_Category" for t in node.targets))]
    check(len(nodes) == 2, "Phase 1 audit targets missing")
    exec(compile(ast.Module(body=nodes, type_ignores=[]), "<phase1-boundary-check>", "exec"), scope)
    check(scope["df"].BMI_Category.cat.codes.tolist() == [0, 1, 1, 2, 2, 3],
          "BMI boundary regression")
    for labels, weights in [(["Male", "Female"], [1., 9.]), (["Female", "Male"], [9., 1.])]:
        result = scope["build_frequency_table"](pd.DataFrame(
            {"Sex": labels, "WTMEC2YR": weights}), "Sex").set_index("Category")
        check(result.loc["Male", "Weighted (%)"] == 10 and
              result.loc["Female", "Weighted (%)"] == 90, "Weighted sex label regression")

    a, event = f.BMXBMI >= 30, f.BPXOSY1 >= 130
    w = f.WTMEC2YR
    check([int((~a & ~event).sum()), int((~a & event).sum()),
           int((a & ~event).sum()), int((a & event).sum())] == [2387, 1043, 1601, 774],
          "Joint event counts changed")
    groups = [~a, a, f.RIDAGEYR < 40, f.RIDAGEYR.between(40, 59),
              f.RIDAGEYR >= 60, f.RIAGENDR == 1, f.RIAGENDR == 2]
    table = (ROOT / "phase2/tables/conditional_probabilities_and_independence.md").read_text(encoding="utf-8")
    for group in groups:
        row = (f"{group.sum():,} | {(group & event).sum():,} | "
               f"{event[group].mean():.2%} | {w[group & event].sum()/w[group].sum():.2%}")
        check(row in table, "Conditional probability or denominator mismatch")
    check(round(f.BPXOSY1.var(ddof=0), 2) == 340.98, "Empirical variance mismatch")
    check(round(np.cov(f.BMXBMI, f.BPXOSY1, ddof=0)[0, 1], 2) == 2.81, "Covariance mismatch")
    check(f"{a[event].mean():.2%}" == "42.60%" and
          f"{w[a & event].sum()/w[event].sum():.2%}" == "44.36%", "Direct Bayes mismatch")
    n, m, p = len(f), 50, event.mean()
    check(np.isclose(stats.hypergeom.var(n, event.sum(), m),
                     m*p*(1-p)*(n-m)/(n-1)), "Finite population variance mismatch")
    check(np.isclose(stats.binom.pmf(np.arange(m+1), m, p).sum(), 1), "Binomial PMF mismatch")
    mean, sd = stats.norm.fit(f.BPXOSY1)
    check(np.isclose(sd**2, f.BPXOSY1.var(ddof=0)), "Normal variance convention mismatch")
    check(f"{stats.norm.sf(160, mean, sd):.2%}" == "2.26%", "Normal tail mismatch")

    output = ROOT / "phase2/tables/analysis_audit.json"
    payload = {
        "status": "passed", "cohort_size": len(f), "examined_adults_before_missingness": len(adults),
        "excluded_missing_measurements": len(adults)-len(f),
        "raw_file_sha256": {name: hashlib.sha256((ROOT/"data"/name).read_bytes()).hexdigest()
                           for name in ["DEMO_L.XPT", "BMX_L.XPT", "BPXO_L.XPT"]},
        "versions": {"python": platform.python_version(), "pandas": pd.__version__,
                     "numpy": np.__version__, "scipy": scipy.__version__,
                     "matplotlib": matplotlib.__version__},
        "checks": ["independent cohort reconstruction", "ID uniqueness", "missingness",
                   "BMI category boundaries", "sex weights with reversed row order",
                   "joint event counts", "conditional denominators", "empirical moments",
                   "direct Bayes", "binomial and hypergeometric moments", "normal fit"],
    }
    output.write_text(json.dumps(payload, indent=2)+"\n", encoding="utf-8")
    print(f"Audit passed. Record saved to {output}")


if __name__ == "__main__":
    main()
