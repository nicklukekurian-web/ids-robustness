"""Step 2: random split vs time split vs day held out.

python src/baselines.py                full run, writes results/baselines*.md
python src/baselines.py --sample 0.02  smoke test: validation scores only, writes nothing
"""
import argparse
import time

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

import data
import models

SEED = 0


def random_split(df, seed=SEED):
    idx = np.arange(len(df))
    train, rest = train_test_split(idx, train_size=0.6, stratify=df["y"], random_state=seed)
    val, test = train_test_split(rest, train_size=0.5, stratify=df["y"].iloc[rest], random_state=seed)
    split = np.full(len(df), "test", dtype=object)
    split[train], split[val] = "train", "val"
    return pd.Series(split, index=df.index)


# Some 2018 attacks ran on two days. Each pair is held out together, so the attack is really unseen.
GROUPS_2018 = {"ssh": ["Wednesday-14-02-2018"], "dos": ["Thursday-15-02-2018"],
               "ddos": ["Tuesday-20-02-2018", "Wednesday-21-02-2018"],
               "web": ["Thursday-22-02-2018", "Friday-23-02-2018"],
               "infiltration": ["Wednesday-28-02-2018", "Thursday-01-03-2018"],
               "botnet": ["Friday-02-03-2018"]}


def held_out_groups(df):
    """{split name: days held out}. 2017 holds out each day that has attacks."""
    attacks = df.loc[df["y"] == 1]
    if data.DATASET == "2017":
        return {day: [day] for day in sorted(attacks["day"].unique())}
    group = attacks["day"].map({day: name for name, days in GROUPS_2018.items() for day in days})
    assert group.notna().all() and attacks.assign(g=group).groupby("Label")["g"].nunique().eq(1).all(), \
        "an attack label is in two held-out groups"
    return GROUPS_2018


def held_out(by_time, group, days):
    """Train and validate on the other days (time split), test on all of the held-out days."""
    split = by_time.where(by_time.isin(["train", "val"]), "unused")
    split[days.isin(group)] = "test"
    return split


def markdown(table):
    cols = list(table.columns)
    rows = ["| " + " | ".join(cols) + " |", "|---" * len(cols) + "|"]
    for r in table.itertuples(index=False):
        rows.append("| " + " | ".join(f"{v:.4f}" if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(rows) + "\n"


def main(sample=None):
    df, _ = data.clean(data.load())
    by_time = data.time_split(df)
    X = df[data.features(df)].to_numpy("float32")
    y = df["y"].to_numpy()

    splits = {"random": random_split(df), "time": by_time}
    for name, days in held_out_groups(df).items():
        splits[f"held_out_{name}"] = held_out(by_time, days, df["day"])

    preds = data.DATA / "preds"
    preds.mkdir(exist_ok=True)
    rows, per_class = [], []
    for split_name, split in splits.items():
        part = {p: np.flatnonzero(split.to_numpy() == p) for p in ("train", "val", "test")}
        if sample:
            part = {p: np.random.default_rng(SEED).choice(i, int(len(i) * sample), replace=False) for p, i in part.items()}
        for name in models.MODELS:
            started = time.time()
            Xtr, Xval = X[part["train"]], X[part["val"]]
            model = models.fit(name, Xtr, y[part["train"]], Xval, y[part["val"]], SEED)
            s_val = models.score(model, Xval)
            t = models.threshold(y[part["val"]], s_val)
            eval_part = "val" if sample else "test"  # a smoke test never touches the test set
            i = part[eval_part]
            s = s_val if sample else models.score(model, X[i])
            m = models.metrics(y[i], s, t)
            rows.append({"split": split_name, "model": name, "rows_scored": len(i), **m})
            print(f"{split_name:20} {name:14} {eval_part} pr_auc={m['pr_auc']:.4f} recall={m['recall']:.4f} "
                  f"fpr={m['fpr']:.4f} ({time.time() - started:.0f}s)", flush=True)
            if not sample:
                np.savez_compressed(preds / f"{split_name}_{name}.npz", row=i, y=y[i], score=s, threshold=t)
                attacks = df.iloc[i].assign(hit=s > t).query("y == 1")
                for label, hit in attacks.groupby("Label")["hit"]:
                    per_class.append({"split": split_name, "model": name, "label": label,
                                      "test_flows": len(hit), "recall": float(hit.mean())})

    if sample:
        return
    note = (f"Made by `python src/baselines.py`, seed {SEED}. Alert threshold set on validation at "
            f"{models.MAX_FPR:.0%} false positive rate. Point estimates, no intervals yet.\n\n")
    out = data.RESULTS
    out.mkdir(exist_ok=True)
    (out / "baselines.md").write_text("# Baselines\n\n" + note + markdown(pd.DataFrame(rows)))
    (out / "baselines_per_class.md").write_text("# Recall per attack label\n\n" + note + markdown(pd.DataFrame(per_class)))


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--sample", type=float)
    main(args.parse_args().sample)
