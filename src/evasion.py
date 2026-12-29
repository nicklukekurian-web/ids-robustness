"""Step 4: evasion of the time-split models.

python src/evasion.py           full run, writes results/attack.md and results/evasion.png
python src/evasion.py --smoke   a few flows, one seed, writes nothing

SimBA with three feature sets (all free, Zaro 2026's list, this project's table), then a
padding and delay attack that recalculates the dependent features.
"""
import argparse
import time

import matplotlib
import numpy as np
import pandas as pd

import attacks
import baselines
import data
import models
from controls import block_draws

matplotlib.use("Agg")
import matplotlib.pyplot as plt

SEEDS = range(3)          # model seed, flow sample and attack order together
PER_LABEL = 300           # attacked flows per attack label, at most
EPSILONS = [0.05, 0.1, 0.2, 0.5]
PADDING = [0, 2, 8, 32, 128, 512, 1024]     # bytes per forward packet
DELAYS = [0, 1e3, 1e4, 1e5, 1e6]            # microseconds before each later forward packet
N_BOOT = 1000


def pick(labels, rows, rng, per_label=PER_LABEL):
    """Up to per_label of the given flows from each attack label."""
    chosen = [rng.permutation(rows[labels[rows] == k])[:per_label] for k in np.unique(labels[rows])]
    return np.sort(np.concatenate(chosen))


def setup():
    """Cleaned data, the time split and the perturbation space."""
    df, _ = data.clean(data.load())
    split = data.time_split(df).to_numpy()
    names = data.features(df)
    integer = [pd.api.types.is_integer_dtype(df[c]) for c in names]
    X = df[names].to_numpy("float32")
    y, labels = df["y"].to_numpy(), df["Label"].to_numpy()
    train, val, test = (np.flatnonzero(split == p) for p in ("train", "val", "test"))
    return df, names, X, y, labels, train, val, test, attacks.Space(X[train], names, integer)


def resampled(per_seed, block, counts):
    """(share evading per seed, the mean share in each bootstrap resample)."""
    point, boot = [], []
    for rows, evaded in per_seed:
        n = np.bincount(block[rows], minlength=counts.shape[1])
        h = np.bincount(block[rows], weights=evaded, minlength=counts.shape[1])
        point.append(evaded.mean())
        boot.append((counts @ h) / np.maximum(counts @ n, 1))
    return point, np.mean(boot, axis=0)


def ablation():
    """Which of the features only this project's table frees makes XGBoost weaker?"""
    df, names, X, y, labels, train, val, test, space = setup()
    status = attacks.status()
    mine = [f for f in names if status[f] != "fixed"]
    extra = [f for f in mine if f not in attacks.ZARO]
    assert not set(attacks.ZARO) - set(mine)
    sets = {"Zaro list": attacks.ZARO, **{f"Zaro list + {f}": attacks.ZARO + [f] for f in extra},
            "this project's table": mine, **{f"table - {f}": [c for c in mine if c != f] for f in extra}}
    hits = {}
    for seed in SEEDS:
        model = models.fit("xgboost", X[train], y[train], X[val], y[val], seed)
        threshold = models.threshold(y[val], models.score(model, X[val]))
        attack_rows = test[y[test] == 1]
        rows = pick(labels, attack_rows[models.score(model, X[attack_rows]) > threshold], np.random.default_rng(seed))

        def score(x):
            return models.score(model, x.astype("float32"))

        for name, features in sets.items():
            columns = [names.index(f) for f in features]
            for eps in (0.2, 0.5):
                adv = attacks.simba(score, space, X[rows], columns, eps, np.random.default_rng(seed))
                hits.setdefault((name, eps), []).append((rows, score(adv) <= threshold))
            print(f"seed {seed} {name}: done", flush=True)

    block, draws = block_draws(df, N_BOOT)
    counts = np.array(list(draws), dtype="float32")
    out = []
    for (name, eps), per_seed in hits.items():
        point, boot = resampled(per_seed, block, counts)
        base_point, base_boot = resampled(hits["Zaro list", eps], block, counts)
        low, high = np.percentile(boot, [2.5, 97.5])
        d_low, d_high = np.percentile(boot - base_boot, [2.5, 97.5])
        out.append({"features free": name, "epsilon": str(eps), "evaded": f"{np.mean(point):.4f} [{low:.4f}, {high:.4f}]",
                    "minus Zaro list": f"{np.mean(point) - np.mean(base_point):+.4f} [{d_low:+.4f}, {d_high:+.4f}]"})
    (data.ROOT / "results" / "ablation.md").write_text(
        "# Which features weaken XGBoost?\n\nMade by `python src/evasion.py --ablation`. SimBA on XGBoost, same flows, "
        f"{len(SEEDS)} seeds, 95% bootstrap intervals over one-minute blocks. The table frees {len(extra)} features "
        "that Zaro's list does not.\n\n" + baselines.markdown(pd.DataFrame(out)))


def main(smoke=False):
    df, names, X, y, labels, train, val, test, space = setup()

    status = attacks.status()
    feature_sets = {
        "all features free": list(range(len(names))),
        "Zaro list": [names.index(f) for f in attacks.ZARO],
        "this project's table": [i for i, f in enumerate(names) if status[f] != "fixed"],
    }
    seeds = range(1) if smoke else SEEDS
    epsilons = [0.5] if smoke else EPSILONS
    hits, detection = {}, []  # hits[(model, attacker, budget)] = list of (row ids, evaded) per seed

    for seed in seeds:
        for model_name in models.MODELS:
            model = models.fit(model_name, X[train], y[train], X[val], y[val], seed)
            if model_name == "random_forest":
                model.n_jobs = 1  # parallel tree sums differ in the last decimal, which flips ties inside SimBA
            threshold = models.threshold(y[val], models.score(model, X[val]))
            attack_rows = test[y[test] == 1]
            caught = attack_rows[models.score(model, X[attack_rows]) > threshold]
            rows = pick(labels, caught, np.random.default_rng(seed))
            if smoke:
                rows = rows[::20]
            detection.append({"model": model_name, "seed": seed, "test_attack_flows": len(attack_rows),
                              "detected": len(caught) / len(attack_rows), "attacked": len(rows)})

            def score(x):
                return models.score(model, x.astype("float32"))

            for attacker, columns in feature_sets.items():
                for eps in epsilons:
                    started = time.time()
                    adv = attacks.simba(score, space, X[rows], columns, eps, np.random.default_rng(seed))
                    evaded = score(adv) <= threshold
                    hits.setdefault((model_name, attacker, eps), []).append((rows, evaded))
                    print(f"seed {seed} {model_name:14} {attacker:22} eps={eps}: "
                          f"evaded {evaded.mean():.4f} of {len(rows)} ({time.time() - started:.0f}s)", flush=True)

            flows = df.iloc[rows][names]
            found = {}
            for pad in PADDING:
                for delay in DELAYS:
                    edited, possible = attacks.apply_edits(flows, pad, delay)
                    found[pad, delay] = possible & (score(edited.to_numpy("float32")) <= threshold)
            # Within a budget the attacker picks whichever smaller edit works.
            for pad in PADDING:
                for delay in DELAYS:
                    evaded = np.any([v for (p, d), v in found.items() if p <= pad and d <= delay], axis=0)
                    hits.setdefault((model_name, "packet edits", (pad, delay)), []).append((rows, evaded))
            print(f"seed {seed} {model_name:14} packet edits, largest budget: evaded {evaded.mean():.4f}", flush=True)

    if smoke:
        return

    block, draws = block_draws(df, N_BOOT)
    counts = np.array(list(draws), dtype="float32")
    result = {}
    for key, per_seed in hits.items():
        point, boot = resampled(per_seed, block, counts)
        low, high = np.percentile(boot, [2.5, 97.5])
        result[key] = (np.mean(point), low, high, min(point), max(point))

    write(result, pd.DataFrame(detection))
    plot(result)


def write(result, detection):
    def row(key, extra):
        mean, low, high, smallest, largest = result[key]
        return {"model": key[0], **extra, "evaded": f"{mean:.4f} [{low:.4f}, {high:.4f}]",
                "seed_range": f"{smallest:.4f} to {largest:.4f}"}

    simba = [row(k, {"attacker": k[1], "epsilon": str(k[2])}) for k in result if k[1] != "packet edits"]
    edits = [row(k, {"max_padding_bytes": k[2][0], "max_delay_ms": int(k[2][1] / 1000)})
             for k in result if k[1] == "packet edits" and k[2][0] in (0, 32, 1024) and k[2][1] in (0, 1e5, 1e6)]
    (data.ROOT / "results" / "attack.md").write_text(
        "# Evasion\n\nMade by `python src/evasion.py`. Share of detected test attack flows that stop raising an "
        f"alert, at most {PER_LABEL} per attack label, mean of {len(SEEDS)} seeds, with a 95% bootstrap interval "
        "over one-minute blocks. These are the attacks tried here; a stronger one may do better.\n\n"
        "## SimBA\n\n`epsilon` is the largest change per feature in standardised signed-log space.\n\n"
        + baselines.markdown(pd.DataFrame(simba))
        + "\n## Padding and delay\n\nDependent features are recalculated (see `src/attacks.py`). Only forward "
        "traffic changes.\n\n" + baselines.markdown(pd.DataFrame(edits))
        + "\n## Flows attacked\n\n" + baselines.markdown(detection))


def plot(result):
    colors = ["#257de0", "#f47230", "#00b894"]
    titles = {"logreg": "Logistic regression", "random_forest": "Random forest", "xgboost": "XGBoost"}
    attackers = ["all features free", "Zaro list", "this project's table"]
    fig, axes = plt.subplots(3, 3, figsize=(11, 9), sharey=True)

    def line(ax, keys, x, color, label):
        mean, low, high = np.array([result[k][:3] for k in keys]).T
        ax.plot(x, mean, color=color, lw=2, marker="o", ms=5, label=label)
        ax.fill_between(x, low, high, color=color, alpha=0.18, lw=0)

    for col, (name, title) in enumerate(titles.items()):
        top, mid, bottom = axes[:, col]
        for color, attacker in zip(colors, attackers):
            line(top, [(name, attacker, e) for e in EPSILONS], range(len(EPSILONS)), color, attacker)
        top.set_title(title)
        top.set_xticks(range(len(EPSILONS)), [str(e) for e in EPSILONS])
        top.set_xlabel("change budget per feature (epsilon)")
        line(mid, [(name, "packet edits", (p, 0)) for p in PADDING], range(len(PADDING)), "#6a4ce2", "padding only")
        mid.set_xticks(range(len(PADDING)), [str(p) for p in PADDING])
        mid.set_xlabel("max padding per packet (bytes)")
        line(bottom, [(name, "packet edits", (0, d)) for d in DELAYS], range(len(DELAYS)), "#6a4ce2", "delay only")
        bottom.set_xticks(range(len(DELAYS)), ["0", "1", "10", "100", "1000"])
        bottom.set_xlabel("max delay per packet (ms)")
    for ax in axes.flat:
        ax.set_ylim(-0.02, 1.02)
        ax.grid(axis="y", color="#dddddd", lw=0.6)
        ax.spines[["top", "right"]].set_visible(False)
    for r, text in enumerate(["SimBA\nshare evading", "Padding\nshare evading", "Delay\nshare evading"]):
        axes[r, 0].set_ylabel(text)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(data.ROOT / "results" / "evasion.png", dpi=150)


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--smoke", action="store_true")
    args.add_argument("--ablation", action="store_true")
    opts = args.parse_args()
    ablation() if opts.ablation else main(opts.smoke)
