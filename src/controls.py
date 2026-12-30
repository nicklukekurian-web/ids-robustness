"""Step 3: several seeds, time-block bootstrap intervals, shuffled-label control.

python src/controls.py           full run (needs src/baselines.py first)
python src/controls.py --check   self-check of the weighted metrics
"""
import argparse

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

import baselines
import data
import models

SEEDS = range(5)
N_BOOT = 1000
# A shuffled linear model swings widely from seed to seed, so it gets more of them.
CONTROL_SEEDS = {"logreg": 50, "random_forest": 5, "xgboost": 5}
METRICS = ["precision", "recall", "f1", "pr_auc", "fpr", "fpr_at_95%_detection"]


class Scored:
    """One scored test set, sorted once so that reweighting it is cheap."""

    def __init__(self, row, y, score, threshold):
        order = np.argsort(-score, kind="stable")
        s = score[order]
        self.row, self.y = row[order], y[order].astype(bool)
        self.ends = np.r_[np.flatnonzero(np.diff(s)), len(s) - 1]  # last index of each distinct score
        self.n_alerts = int((s > threshold).sum())

    def metrics(self, w):
        """Metrics in METRICS order, each row counted w times."""
        tp = np.cumsum(w * self.y)
        fp = np.cumsum(w * ~self.y)
        pos, neg = tp[-1], fp[-1]
        hit = tp[self.n_alerts - 1] if self.n_alerts else 0.0
        false = fp[self.n_alerts - 1] if self.n_alerts else 0.0
        precision = hit / (hit + false) if hit + false else 0.0
        recall = hit / pos
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        tp_d, fp_d = tp[self.ends], fp[self.ends]
        flagged = tp_d + fp_d
        ap = np.sum(np.diff(tp_d / pos, prepend=0) * np.divide(tp_d, flagged, out=np.zeros_like(tp_d), where=flagged > 0))
        at_det = fp_d[np.searchsorted(tp_d, models.DETECTION * pos - 1e-9)] / neg
        return np.array([precision, recall, f1, ap, false / neg, at_det])


def check():
    rng = np.random.default_rng(0)
    y = (rng.random(5000) < 0.1).astype(int)
    s = np.round(np.clip(rng.normal(y * 0.4 + 0.3, 0.2), 0, 1), 2)  # rounded to force ties
    t = models.threshold(y, s)
    w = rng.integers(0, 4, len(y))
    for weights in (np.ones(len(y)), w.astype(float)):
        idx = np.repeat(np.arange(len(y)), weights.astype(int))
        want = models.metrics(y[idx], s[idx], t)
        got = Scored(np.arange(len(y)), y, s, t).metrics(weights[np.argsort(-s, kind="stable")])
        for name, value in zip(METRICS, got):
            if name != "fpr_at_95%_detection":  # quantile interpolation differs by a tie group at most
                assert abs(value - want[name]) < 1e-9, (name, value, want[name])
            else:
                assert abs(value - want[name]) < 0.02, (name, value, want[name])
    print("controls.py self-check passed")


def interval(values):
    return np.percentile(values, [2.5, 97.5], axis=0)


def block_draws(df, n_boot, seed=0):
    """(block id of each row, how often each block is drawn in each resample).

    Blocks are one minute of capture, resampled within each day.
    """
    block = df.groupby(["day", df["start"].dt.floor("min")]).ngroup().to_numpy()
    days = df.groupby(block)["day"].first().to_numpy()
    rng = np.random.default_rng(seed)

    def draws():
        for _ in range(n_boot):
            counts = np.zeros(len(days))
            for day in np.unique(days):
                ids = np.flatnonzero(days == day)
                counts[ids] = np.bincount(rng.integers(0, len(ids), len(ids)), minlength=len(ids))
            yield counts

    return block, draws()


def shuffled_label_control(X, y, splits):
    rows = []
    for split_name in ("random", "time"):
        split = splits[split_name].to_numpy()
        train, test = np.flatnonzero(split == "train"), np.flatnonzero(split == "test")
        for name in models.MODELS:
            ap, auc = [], []
            for seed in range(CONTROL_SEEDS[name]):
                shuffled = np.random.default_rng(seed).permutation(y[train])
                model = models.MODELS[name](seed)[0].fit(X[train], shuffled)  # first config, no tuning
                s = models.score(model, X[test])
                ap.append(average_precision_score(y[test], s))
                auc.append(roc_auc_score(y[test], s))
                print(f"shuffled {split_name} {name} seed {seed}: pr_auc={ap[-1]:.4f} roc_auc={auc[-1]:.4f}", flush=True)
            rows.append({"split": split_name, "model": name, "seeds": len(ap), "pr_auc_mean": np.mean(ap), "pr_auc_min": min(ap),
                         "pr_auc_max": max(ap), "chance_pr_auc": y[test].mean(), "roc_auc_mean": np.mean(auc),
                         "roc_auc_min": min(auc), "roc_auc_max": max(auc), "seeds_above_0.5": sum(a > 0.5 for a in auc)})
    return pd.DataFrame(rows)


def write_control(control):
    (data.RESULTS / "shuffled_labels.md").write_text(
        "# Shuffled-label control\n\nMade by `python src/controls.py`. Training labels shuffled, test labels real, "
        "first config of each model. A PR-AUC near the attack share and ROC-AUC near 0.5 means chance.\n\n"
        + baselines.markdown(control))


def control_only():
    df, _ = data.clean(data.load())
    splits = {"random": baselines.random_split(df), "time": data.time_split(df)}
    write_control(shuffled_label_control(df[data.features(df)].to_numpy("float32"), df["y"].to_numpy(), splits))


def main():
    df, _ = data.clean(data.load())
    by_time = data.time_split(df)
    X = df[data.features(df)].to_numpy("float32")
    y = df["y"].to_numpy()

    splits = {"random": baselines.random_split(df), "time": by_time}
    for name, days in baselines.held_out_groups(df).items():
        splits[f"held_out_{name}"] = baselines.held_out(by_time, days, df["day"])

    # One Scored per (split, model, seed). Seed 0 comes from baselines.py.
    runs = {}
    for split_name, split in splits.items():
        for name in models.MODELS:
            saved = np.load(data.DATA / "preds" / f"{split_name}_{name}.npz")
            assert np.array_equal(saved["y"], y[saved["row"]]), "predictions are stale: rerun baselines.py"
            runs[split_name, name] = [Scored(saved["row"], saved["y"], saved["score"], saved["threshold"])]
            # Only random forest is random here; the random split also changes with the seed.
            if split_name != "random" and name != "random_forest":
                continue
            for seed in SEEDS[1:]:
                this = baselines.random_split(df, seed) if split_name == "random" else split
                train, val, test = (np.flatnonzero(this.to_numpy() == p) for p in ("train", "val", "test"))
                model = models.fit(name, X[train], y[train], X[val], y[val], seed)
                t = models.threshold(y[val], models.score(model, X[val]))
                runs[split_name, name].append(Scored(test, y[test], models.score(model, X[test]), t))
                print(f"fitted {split_name} {name} seed {seed}", flush=True)

    block, draws = block_draws(df, N_BOOT)
    boot = {key: np.empty((N_BOOT, len(METRICS))) for key in runs}
    for b, counts in enumerate(draws):
        for key, scored in runs.items():
            boot[key][b] = np.mean([r.metrics(counts[block[r.row]]) for r in scored], axis=0)
        if b % 100 == 0:
            print(f"bootstrap {b}/{N_BOOT}", flush=True)

    rows = []
    for (split_name, name), scored in runs.items():
        per_seed = np.array([r.metrics(np.ones(len(r.row))) for r in scored])
        low, high = interval(boot[split_name, name])
        row = {"split": split_name, "model": name, "seeds": len(scored)}
        for i, metric in enumerate(METRICS):
            row[metric] = f"{per_seed[:, i].mean():.4f} [{low[i]:.4f}, {high[i]:.4f}]"
        row["pr_auc_seed_range"] = f"{per_seed[:, 3].min():.4f} to {per_seed[:, 3].max():.4f}"
        rows.append(row)
    table = pd.DataFrame(rows)

    gaps = []
    for name in models.MODELS:
        diff = boot["random", name] - boot["time", name]
        low, high = interval(diff)
        point = (np.mean([r.metrics(np.ones(len(r.row))) for r in runs["random", name]], axis=0)
                 - np.mean([r.metrics(np.ones(len(r.row))) for r in runs["time", name]], axis=0))
        gaps.append({"model": name, **{m: f"{point[i]:+.4f} [{low[i]:+.4f}, {high[i]:+.4f}]"
                                       for i, m in enumerate(METRICS) if m in ("recall", "f1", "pr_auc")}})

    control = shuffled_label_control(X, y, splits)

    note = (f"Made by `python src/controls.py`. Mean over seeds, with a 95% bootstrap interval from {N_BOOT} "
            "resamples of one-minute capture blocks. The interval covers which test traffic was sampled, "
            "not the choice of threshold or training data. Logistic regression and XGBoost use one seed on the "
            "fixed splits because they have no randomness there.\n\n")
    out = data.RESULTS
    md = baselines.markdown
    (out / "intervals.md").write_text("# Results with intervals\n\n" + note + md(table)
                                      + "\n## Random split minus time split\n\n" + md(pd.DataFrame(gaps)))
    write_control(control)
    if data.DATASET == "2017":
        update_readme(table)


def update_readme(table):
    """Compact README table: PR-AUC by split and model. Everything else stays in intervals.md."""
    short = table[table["split"] != "random"]
    short = short.pivot(index="split", columns="model", values="pr_auc").loc[short["split"].unique(), list(models.MODELS)]
    path = data.ROOT / "README.md"
    start, end = "<!-- results -->", "<!-- /results -->"
    block = (f"{start}\n## Results\n\nPR-AUC with 95% intervals. `time` tests known attacks on later traffic; "
             "`held_out_<day>` tests on attacks from a day the model never trained on. Recall, false positive rate "
             "and the random split are in [results/intervals.md](results/intervals.md); see also "
             f"[the shuffled-label control](results/shuffled_labels.md).\n\n{baselines.markdown(short.reset_index())}{end}")
    text = path.read_text()
    if start in text:
        text = text[:text.index(start)] + block + text[text.index(end) + len(end):]
    else:
        text = text.replace("## Limits", block + "\n\n## Limits")
    path.write_text(text)


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--check", action="store_true")
    args.add_argument("--control-only", action="store_true")
    opts = args.parse_args()
    check() if opts.check else control_only() if opts.control_only else main()
