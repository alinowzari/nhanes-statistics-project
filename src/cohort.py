from pathlib import Path

import numpy as np
import pandas as pd


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DEMO_COLUMNS = ["SEQN", "RIDAGEYR", "RIAGENDR", "RIDSTATR", "WTINT2YR", "WTMEC2YR", "SDMVSTRA", "SDMVPSU"]
BODY_COLUMNS = ["SEQN", "BMXBMI", "BMXWAIST"]
BP_COLUMNS = ["SEQN", "BPXOSY1", "BPXODI1"]


def read_component(path, columns):
    frame = pd.read_sas(path, format="xport", encoding=None)
    missing = set(columns) - set(frame.columns)
    if missing:
        raise ValueError(f"{path.name} is missing columns: {sorted(missing)}")
    if frame["SEQN"].isna().any() or frame["SEQN"].duplicated().any():
        raise ValueError(f"{path.name} contains missing or duplicate participant IDs.")
    return frame[columns].copy()


def load_analytical_cohort():
    """Return the complete cases, merged adults for the audit, and flow counts."""
    demo = read_component(DATA_DIR / "DEMO_L.XPT", DEMO_COLUMNS)
    body = read_component(DATA_DIR / "BMX_L.XPT", BODY_COLUMNS)
    bp = read_component(DATA_DIR / "BPXO_L.XPT", BP_COLUMNS)

    merged = demo.merge(body, on="SEQN", validate="one_to_one").merge(
        bp, on="SEQN", validate="one_to_one"
    )
    adults = merged.loc[merged["RIDAGEYR"].ge(20)].copy()
    if not adults["RIDSTATR"].eq(2).all():
        raise ValueError("The merged adult sample contains unexamined participants.")
    # XPORT readers can decode zero as approximately 5.4e-79. All examined
    # adults in this release have MEC weights above 4,500.
    if not adults["WTMEC2YR"].gt(1).all():
        raise ValueError("An examined adult has a missing or unexpectedly small MEC weight.")
    complete = adults.dropna(subset=["BMXBMI", "BPXOSY1"])
    cohort = complete.loc[complete["WTMEC2YR"].gt(0)].copy()
    required = ["BMXBMI", "BPXOSY1", "RIDAGEYR", "RIAGENDR", "WTMEC2YR", "SDMVSTRA", "SDMVPSU"]
    if cohort.empty or not np.isfinite(cohort[required].to_numpy()).all():
        raise ValueError("The cohort is empty or contains invalid numeric values.")
    if not cohort["RIAGENDR"].isin([1, 2]).all():
        raise ValueError("Unexpected sex codes.")
    if not (cohort["RIDAGEYR"].between(20, 80) & cohort["RIDAGEYR"].mod(1).eq(0)).all():
        raise ValueError("Unexpected adult age codes.")
    if not cohort["BMXBMI"].between(10, 100).all() or not cohort["BPXOSY1"].between(50, 300).all():
        raise ValueError("Measurements outside the Phase 1 audit ranges require review.")
    paired = cohort.dropna(subset=["BPXODI1"])
    if not paired["BPXOSY1"].gt(paired["BPXODI1"]).all():
        raise ValueError("A systolic reading does not exceed its paired diastolic reading.")

    counts = (len(demo), len(body), len(bp), len(merged), len(adults))
    return cohort, adults, counts
