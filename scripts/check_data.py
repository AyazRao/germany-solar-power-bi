"""Check the three SMARD CSV files and print totals to compare with Power BI.

Run from the project folder:  python scripts/check_data.py
"""
from pathlib import Path
import sys

import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
EXPECTED_ROWS = 17_544
# A piece of a column name that identifies each file.
MARKERS = {
    "generation": "Photovoltaik",
    "consumption": "Netzlast",
    "prices": "Deutschland/Luxemburg",
}


def read(path):
    return pd.read_csv(path, sep=";", decimal=",", thousands=".",
                       na_values="-", encoding="utf-8-sig", dtype={0: str, 1: str})


def column(df, marker):
    return next(c for c in df.columns if marker in c)


def main():
    files = {}
    for path in sorted(RAW.glob("*.csv")):
        df = read(path)
        for name, marker in MARKERS.items():
            if any(marker in c for c in df.columns):
                if name in files:
                    sys.exit(f"Two {name} files found. Keep only one in {RAW}")
                files[name] = df
                print(f"{name:12} {path.name}")
    missing = set(MARKERS) - set(files)
    if missing:
        sys.exit(f"Missing in {RAW}: {', '.join(sorted(missing))}")

    ok = True
    print("\nChecks")
    for name, df in files.items():
        good = len(df) == EXPECTED_ROWS
        ok &= good
        print(f"  {'OK  ' if good else 'FAIL'} {name}: {len(df):,} rows")
        nulls = df.isna().sum()
        for col, n in nulls[nulls > 0].items():
            print(f"       note: {n:,} missing values in {col}")

    starts = {n: df.iloc[:, 0].reset_index(drop=True) for n, df in files.items()}
    same = all(starts["generation"].equals(s) for s in starts.values())
    ok &= same
    print(f"  {'OK  ' if same else 'FAIL'} start times are in the same order in all files")
    if not same:
        sys.exit("\nFix the files before continuing.")

    year = pd.to_datetime(starts["generation"], dayfirst=True, format="mixed").dt.year
    solar = files["generation"][column(files["generation"], MARKERS["generation"])]
    load = files["consumption"][column(files["consumption"], MARKERS["consumption"])]
    price = files["prices"][column(files["prices"], MARKERS["prices"])]
    table = pd.DataFrame({
        "Solar MWh": solar.groupby(year).sum(),
        "Consumption MWh": load.groupby(year).sum(),
        "Average price": price.groupby(year).mean(),
        "Negative price hours": (price < 0).groupby(year).sum(),
    })
    table["Solar share %"] = 100 * table["Solar MWh"] / table["Consumption MWh"]
    table.index.name = "Year"
    print("\nCompare these with Power BI")
    print(table.T.to_string(float_format=lambda v: f"{v:,.2f}"))
    print("\nAll checks passed." if ok else "\nSome checks failed.")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
