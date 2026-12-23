"""Prepare the common Phase 4 sample and report aggregate checks."""
from pathlib import Path
import sys

PHASE = Path(__file__).resolve().parents[1]
if not __package__:
    sys.path.insert(0, str(PHASE.parent))

from src.cohort import load_analytical_cohort


def load_regression_data():
    """Keep one row per adult and retain survey identifiers for later use."""
    cohort, adults, _ = load_analytical_cohort()
    columns = ["SEQN", "BPXOSY1", "BMXBMI", "RIDAGEYR", "RIAGENDR",
               "WTMEC2YR", "SDMVSTRA", "SDMVPSU"]
    data = cohort[columns].copy()
    if len(adults) != 6064 or len(data) != 5805 or not data.SEQN.is_unique:
        raise ValueError("Cohort differs from the Phase 3 baseline. Review the source files.")
    data["female"] = data.RIAGENDR.map({1: 0, 2: 1})
    if data.isna().any().any():
        raise ValueError("Missing model or design field, or unexpected sex code.")
    return data


def main():
    data = load_regression_data()
    rows = []
    for field in ["BPXOSY1", "BMXBMI", "RIDAGEYR"]:
        values = data[field]
        rows.append(f"| {field} | {values.count():,} | {values.mean():.2f} | "
                    f"{values.std():.2f} | {values.min():g} | {values.max():g} |")
    summary = "\n".join(rows)
    output = PHASE / "tables" / "sample.md"
    output.parent.mkdir(exist_ok=True)
    output.write_text(f"""# Phase 4 sample checks

Both models use {len(data):,} unique participants. All model fields are complete.
These are unweighted summaries with sample standard deviations.

| Variable | Count | Mean | SD | Minimum | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
{summary}

Recorded sex counts are {data.female.eq(0).sum():,} male and {data.female.eq(1).sum():,} female.
The age code 80 includes {data.RIDAGEYR.eq(80).sum():,} adults aged 80 or older.
""", encoding="utf-8")
    print(output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
