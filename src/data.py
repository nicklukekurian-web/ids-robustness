"""Data loading. Run this file to write row counts per file and label.

IDS_DATASET=2018 switches every script to the CSE-CIC-IDS2018 sample made by sample2018.py.
"""
import os
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATASET = os.environ.get("IDS_DATASET", "2017")
assert DATASET in ("2017", "2018"), DATASET
DATA = ROOT / "data" if DATASET == "2017" else ROOT / "data" / "cicids2018"
RESULTS = ROOT / "results" if DATASET == "2017" else ROOT / "results" / "2018"


def row_counts(data_dir=DATA):
    files = sorted(data_dir.glob("*.csv"))
    if not files:
        raise SystemExit(f"No CSV files in {data_dir}; see data/README.md")
    counts = {f.name: pd.read_csv(f, usecols=["Label"])["Label"].value_counts(dropna=False) for f in files}
    return pd.DataFrame(counts).fillna(0).astype(int)


IDENTIFIERS = ["id", "Flow ID", "Src IP", "Src Port", "Dst IP", "Dst Port", "Timestamp", "Attempted Category"]
BROKEN = ["Fwd Header Length", "Bwd Header Length"]  # negative values in the source files
META = ["Label", "day", "start", "end", "y"]


def load(data_dir=DATA):
    files = sorted(data_dir.glob("*.csv"))
    if not files:
        raise SystemExit(f"No CSV files in {data_dir}; see data/README.md")
    return pd.concat([pd.read_csv(f).assign(day=f.stem) for f in files], ignore_index=True)


def features(df):
    return [c for c in df.columns if c not in IDENTIFIERS + BROKEN + META]


def clean(df):
    """Return (cleaned frame, [(step, rows removed)]). y is 1 for attack."""
    log = []

    def keep(mask, step):
        nonlocal df
        log.append((step, int((~mask).sum())))
        df = df[mask]

    keep(~df["Label"].str.endswith(" - Attempted"), "Attempted flows")
    keep(~df["Label"].eq("DoS Hulk"), "DoS Hulk")
    keep(~df[["Flow Bytes/s", "Flow Packets/s"]].abs().eq(float("inf")).any(axis=1), "infinite rates")
    df = df.assign(y=(df["Label"] != "BENIGN").astype("int8"), start=pd.to_datetime(df["Timestamp"], format="mixed"))
    df["end"] = df["start"] + pd.to_timedelta(df["Flow Duration"], unit="us")
    key = pd.util.hash_pandas_object(df[features(df)], index=False)
    keep(df.groupby(key)["y"].transform("nunique").eq(1), "same features, both benign and attack")
    key = key.loc[df.index]
    order = df["start"].sort_values(kind="stable").index
    keep(~key.loc[order].duplicated().reindex(df.index), "duplicate feature rows (earliest kept)")
    return df.drop(columns=IDENTIFIERS + BROKEN), log


def time_split(df, fractions=(0.6, 0.2)):
    """Chronological train/val/test inside each (day, label).

    A train or val flow still running when the next part starts is marked "purged".
    """
    split = pd.Series("test", index=df.index)
    for _, g in df.groupby(["day", "Label"]):
        val_from, test_from = g["start"].quantile([fractions[0], sum(fractions)], interpolation="lower")
        train = g["start"] < val_from
        val = (g["start"] >= val_from) & (g["start"] < test_from)
        split[g.index[train]] = "train"
        split[g.index[val]] = "val"
        split[g.index[(train & (g["end"] >= val_from)) | (val & (g["end"] >= test_from))]] = "purged"
    return split


if __name__ == "__main__":
    by_label = row_counts()
    totals = by_label.sum()
    lines = ["# Row counts", "", "Made by `python src/data.py`.", "", "| File | Rows |", "|---|---|"]
    lines += [f"| {name} | {n:,} |" for name, n in totals.items()]
    lines += [f"| **Total** | **{totals.sum():,}** |", "", "## By label", ""]
    lines += ["| Label | " + " | ".join(by_label.columns) + " |", "|---" * (len(by_label.columns) + 1) + "|"]
    lines += [f"| {label} | " + " | ".join(f"{n:,}" for n in row) + " |" for label, row in by_label.sort_index().iterrows()]
    out = RESULTS / "row_counts.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print(out.read_text())
