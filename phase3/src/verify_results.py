"""Independent cross-check from raw files. Run after generating all five tables."""
from hashlib import sha256
import json
from pathlib import Path
import platform

import numpy as np
import pandas as pd
import scipy
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
PHASE = ROOT / "phase3"


def check(table, *items):
    content = " ".join((PHASE / "tables" / (table + ".md")).read_text().split())
    for item in items:
        if item not in content:
            raise ValueError(f"{table} missing expected result {item}")
    print(table, *items, sep="\n  ")


def rebuild():
    hashes = json.loads((ROOT / "phase2/tables/analysis_audit.json").read_text())["raw_file_sha256"]

    def read(name):
        path = ROOT / "data" / name
        if sha256(path.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(name)
        frame = pd.read_sas(path, encoding=None).set_index("SEQN")
        if frame.index.hasnans or not frame.index.is_unique:
            raise ValueError(f"Invalid IDs in {name}")
        return frame

    exam = read("DEMO_L.XPT").query("RIDSTATR == 2")
    adults = exam.query("RIDAGEYR >= 20").join(read("BMX_L.XPT").BMXBMI).join(read("BPXO_L.XPT").BPXOSY1)
    data = adults.dropna(subset=["BMXBMI", "BPXOSY1"])
    np.testing.assert_equal([len(exam), len(adults), len(data)], [8860, 6064, 5805])
    print("Verified hashes, unique IDs and flow", len(exam), len(adults), len(data))
    return data


def survey(data, y):
    w = data.WTMEC2YR.to_numpy()
    event = y >= 130
    high = data.BMXBMI.to_numpy() >= 30
    age = np.digitize(data.RIDAGEYR, [40, 60])
    groups = [age == i for i in range(3)]
    h, psu = data.SDMVSTRA.to_numpy(), data.SDMVPSU.to_numpy()
    strata = np.unique(h)
    np.testing.assert_equal(len(strata), 15)
    for mask in [~high, high, *groups]:
        np.testing.assert_equal(len(set(zip(h[mask], psu[mask]))), 30)

    def estimates(weights):
        def avg(values, mask):
            return np.average(values[mask], weights=weights[mask])
        return np.array([np.average(y, weights=weights), np.average(event, weights=weights)*100,
                         100*(avg(event, high)-avg(event, ~high)), *[avg(y, g) for g in groups]])

    # Numerically differentiate the full ratios by perturbing paired PSU weights.
    # With two PSUs per stratum the sum of squared derivatives is the variance.
    point = estimates(w)
    rows = []
    for s in strata:
        a, b = np.unique(psu[h == s])
        shift = w * (h == s) * np.where(psu == a, 1., -1.) * 1e-4
        rows.append((estimates(w+shift)-estimates(w-shift))/2e-4)
    d = np.array(rows)
    se = np.linalg.norm(d, axis=0)
    margin = stats.t.isf(.025, 15)*se
    lo, hi = point-margin, point+margin
    for mask in [np.ones_like(high), ~high, high]:
        num, den = w[mask & event].sum(), w[mask].sum()
        line = f"| {num:,.2f} | {den:,.2f} |"
        if line not in (PHASE / "README.md").read_text():
            raise ValueError(line)
        print(event[mask].sum(), mask.sum(), line, num/den)
    for name, mask in [("BMI <30", ~high), ("BMI ≥30", high)]:
        shares = np.array([w[mask & group].sum() / w[mask].sum() for group in groups])
        np.testing.assert_allclose(shares.sum(), 1.)
        print(name, "MEC-weighted age mix (20–39, 40–59, 60+)", *(f"{v:.2%}" for v in shares))
    check("population_intervals",
          f"{y.mean():.2f} mmHg | {point[0]:.2f} mmHg | {se[0]:.3f} mmHg | {lo[0]:.2f} to {hi[0]:.2f} mmHg",
          f"{event.mean():.2%} | {point[1]:.2f}% | {se[1]:.3f} percentage points | {lo[1]:.2f}% to {hi[1]:.2f}%")
    t = point[2]/se[2]
    check("bmi_comparison",
          *[f"| {m.sum():,} | {event[m].sum():,} | {event[m].mean():.2%} | {np.average(event[m],weights=w[m]):.2%} |"
            for m in [~high, high]],
          f"{event[high].mean()*100-event[~high].mean()*100:+.2f} percentage points",
          f"{point[2]:+.2f} percentage points | {se[2]:.3f} percentage points | {lo[2]:+.2f} to {hi[2]:+.2f} percentage points | t(15) = {t:.3f} | {2*stats.t.sf(abs(t),15):.4f}")

    # Adjacent age contrasts span the same null as comparisons to the youngest.
    z = np.diff(d[:, 3:], axis=1)
    gaps = np.diff(point[3:])
    f = np.linalg.norm(np.linalg.lstsq(z.T, gaps, rcond=None)[0])**2 * 14/30
    results = [f"F(2, 14) = {f:.2f}, p = {stats.f.sf(f,2,14):.3g}"]
    raw = [y[g] for g in groups]
    for i, x in enumerate(raw, 3):
        results.append(f"| {len(x):,} | {x.mean():.2f} | {x.std(ddof=1):.2f} | {point[i]:.2f} | {se[i]:.3f} | {lo[i]:.2f} to {hi[i]:.2f} |")
        q1, q3 = np.percentile(x, [25, 75])
        out = (abs(x-(q1+q3)/2) > 2*(q3-q1)).sum()
        results.append(f"| {np.median(x):.0f} | {x.min():.0f}–{x.max():.0f} | {pd.Series(x).skew():.2f} | {out} |")
    for i, j in [(3,4), (3,5), (4,5)]:
        gap = point[j]-point[i]
        err = np.linalg.norm(d[:,j]-d[:,i])
        width = stats.t.isf(.05/6,15)*err
        p = min(1., 6*stats.t.sf(abs(gap)/err,15))
        results.append(f"| {gap:+.2f} | {gap-width:+.2f} to {gap+width:+.2f} | {p:.3g} |")
    bf, bp = stats.f_oneway(*[abs(x-np.median(x)) for x in raw])
    wf, wp = stats.f_oneway(*raw, equal_var=False)
    raw_interval = stats.ttest_ind(raw[2], raw[0], equal_var=False).confidence_interval(
        confidence_level=1 - .05 / 3
    )
    results.extend([
        f"60+ minus ages 20–39 is {raw[2].mean() - raw[0].mean():+.2f} mmHg",
        f"{raw_interval.low:+.2f} to {raw_interval.high:+.2f} mmHg",
    ])
    n = np.array(list(map(len, raw)))
    prec = n/np.array([g.var(ddof=1) for g in raw])
    df = 8/(3*np.sum((1-prec/prec.sum())**2/(n-1)))
    check("age_comparison", *results, f"F = {bf:.2f} and p = {bp:.3g}", f"F(2, {df:.2f}) = {wf:.2f}, p = {wp:.3g}")


def simulations(y):
    rng = np.random.default_rng(2026)
    n = len(y)
    for size in [50, 200]:
        means = y[rng.integers(n, size=5000*size)].reshape(-1, size).sum(axis=1)/size
        check("sampling_distribution", f"| {size} | {means.mean():.3f} | {means.std(ddof=1):.3f} | {y.std()/np.sqrt(size):.3f} |")

    def quantile(sorted_values, p):
        return np.interp((len(sorted_values)-1)*p, np.arange(len(sorted_values)), sorted_values)

    rng = np.random.default_rng(2026)
    boot = sorted(quantile(np.sort(y[rng.integers(n, size=n)]), .95) for _ in range(5000))
    mass = stats.binom.pmf(np.arange(n+1), n, .95)
    l, u = np.searchsorted(mass.cumsum(), [.025, .975]) + [0, 1]
    a, b = np.sort(y)[[l-1, u-1]]
    c, e = [quantile(boot, p) for p in [.025, .975]]
    check("percentile_bootstrap", f"{quantile(np.sort(y),.95):.1f} mmHg",
          f"Percentile bootstrap | {c:.1f} to {e:.1f} | {e-c:.1f}",
          f"Binomial order-statistic interval | {a:.1f} to {b:.1f} | {b-a:.1f}",
          f"ranks {l:,} and {u:,}", f"{mass[l:u].sum():.2%}",
          f"{sum(y==a)} readings equal", f"{sum(y==b)} equal")


if __name__ == "__main__":
    print("Python", platform.python_version(), "NumPy", np.__version__, "pandas", pd.__version__, "SciPy", scipy.__version__)
    data = rebuild()
    y = data.BPXOSY1.to_numpy()
    survey(data, y)
    simulations(y)
    print("All numerical checks passed.")
