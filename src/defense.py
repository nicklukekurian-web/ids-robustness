"""Step 5: adversarial training under the mutability constraints, then attack again.

python src/defense.py           full run, writes results/defense.md and results/defense.png
python src/defense.py --smoke   one seed, attacks validation flows only, writes nothing

One round: craft evasive copies of training attack flows against the undefended model, with the
same limits the attacker has, add them as attacks, retrain, set the threshold on clean validation.
The settings below were fixed before any test result was seen.

Control, added after the first results: the same source flows added again unchanged, which shows
how much of the change comes from having more attack rows.
"""
import argparse

import matplotlib
import numpy as np
import pandas as pd

import attacks
import baselines
import data
import models
from evasion import DELAYS, EPSILONS, N_BOOT, PADDING, SEEDS, pick, resampled, setup
from controls import METRICS, Scored, block_draws

matplotlib.use("Agg")
import matplotlib.pyplot as plt

TRAIN_PER_LABEL = 2000      # training attack flows copied, per label, at most
VERSIONS = ["undefended", "copies only", "defended"]


def craft(score, space, df, names, X, rows, columns, rng):
    """(evasive copies of the training flows, the row each was made from)."""
    parts = np.array_split(rng.permutation(rows), len(EPSILONS))
    out = [attacks.simba(score, space, X[p], columns, eps, rng) for p, eps in zip(parts, EPSILONS)]
    source = list(parts)
    for part in np.array_split(rng.permutation(rows), 12):
        edited, possible = attacks.apply_edits(df.iloc[part][names], rng.choice(PADDING), rng.choice(DELAYS))
        out.append(edited.to_numpy("float32")[possible])
        source.append(part[possible])
    return np.concatenate(out), np.concatenate(source)


def under_attack(score, threshold, space, df, names, X, rows, sets, epsilons, seed):
    """{(attacker, epsilon): which of these attack flows still raise an alert}."""
    alerted = score(X[rows]) > threshold
    out = {("no attack", 0): alerted}
    for attacker, columns in sets.items():
        for eps in epsilons:
            adv = attacks.simba(score, space, X[rows], columns, eps, np.random.default_rng(seed))
            out[attacker, eps] = score(adv) > threshold
    still = alerted.copy()
    flows = df.iloc[rows][names]
    for pad in PADDING:
        for delay in DELAYS:
            edited, possible = attacks.apply_edits(flows, pad, delay)
            still &= ~(possible & (score(edited.to_numpy("float32")) <= threshold))
    out["padding and delay", 0] = still
    return out


def main(smoke=False):
    df, names, X, y, labels, train, val, test, space = setup()
    status = attacks.status()
    sets = {"all features free": list(range(len(names))),
            "Zaro list": [names.index(f) for f in attacks.ZARO],
            "this project's table": [i for i, f in enumerate(names) if status[f] != "fixed"]}
    target = val if smoke else test  # a smoke test never touches the test set
    epsilons = [0.5] if smoke else EPSILONS
    clean_runs, hits, sizes = {}, {}, []

    for seed in range(1) if smoke else SEEDS:
        for name in models.MODELS:
            def build(X_train, y_train):
                model = models.fit(name, X_train, y_train, X[val], y[val], seed)
                if name == "random_forest":
                    model.n_jobs = 1  # parallel tree sums differ in the last decimal, which flips ties inside SimBA
                return model, models.threshold(y[val], models.score(model, X[val]))

            def scorer(model):
                return lambda x: models.score(model, x.astype("float32"))

            base, t_base = build(X[train], y[train])
            rng = np.random.default_rng(seed)
            train_attacks = train[y[train] == 1]
            chosen = pick(labels, train_attacks, rng, TRAIN_PER_LABEL)
            if smoke:
                chosen = chosen[::20]
            extra, source = craft(scorer(base), space, df, names, X, chosen, sets["this project's table"], rng)
            assert set(source) <= set(train), "defense examples must come from training flows only"
            assert len(source) == len(extra)
            y_more = np.r_[y[train], np.ones(len(extra), int)]
            copies = build(np.concatenate([X[train], X[source]]), y_more)
            defended = build(np.concatenate([X[train], extra]), y_more)
            sizes.append({"model": name, "seed": seed, "training_flows": len(train), "added_attack_copies": len(extra)})

            rows = pick(labels, target[y[target] == 1], np.random.default_rng(seed))
            if smoke:
                rows = rows[::20]
            for version, (model, t) in zip(VERSIONS, [(base, t_base), copies, defended]):
                score = scorer(model)
                clean_runs.setdefault((name, version), []).append(Scored(target, y[target], score(X[target]), t))
                found = under_attack(score, t, space, df, names, X, rows, sets, epsilons, seed)
                for key, alerted in found.items():
                    hits.setdefault((name, version, *key), []).append((rows, alerted))
                print(f"seed {seed} {name:14} {version:10} still alerted: "
                      + ", ".join(f"{a} {e} {v.mean():.3f}" for (a, e), v in found.items()), flush=True)

    if smoke:
        return

    block, draws = block_draws(df, N_BOOT)
    counts = np.array(list(draws), dtype="float32")
    write(clean_table(clean_runs, block, counts), *attack_table(hits, block, counts), pd.DataFrame(sizes))


def cell(point, boot, sign=""):
    low, high = np.percentile(boot, [2.5, 97.5])
    return f"{point:{sign}.4f} [{low:{sign}.4f}, {high:{sign}.4f}]"


def changes(point, boot):
    """Defended minus each of the other two, on the same resamples."""
    return {f"defended minus {v}": cell(point["defended"] - point[v], boot["defended"] - boot[v], "+")
            for v in ("undefended", "copies only")}


def clean_table(runs, block, counts):
    rows = []
    for name in models.MODELS:
        point, boot = {}, {}
        for version in VERSIONS:
            scored = runs[name, version]
            point[version] = np.mean([r.metrics(np.ones(len(r.row))) for r in scored], axis=0)
            boot[version] = np.mean([[r.metrics(c[block[r.row]]) for c in counts] for r in scored], axis=0)
        for metric in ("pr_auc", "recall", "fpr"):
            i = METRICS.index(metric)
            rows.append({"model": name, "metric": metric,
                         **{v: cell(point[v][i], boot[v][:, i]) for v in VERSIONS},
                         **changes({v: point[v][i] for v in VERSIONS}, {v: boot[v][:, i] for v in VERSIONS})})
    return pd.DataFrame(rows)


def attack_table(hits, block, counts):
    rows, curves = [], {}
    for name, version, attacker, eps in list(hits):
        if version != "undefended":
            continue
        point, boot = {}, {}
        for v in VERSIONS:
            per_seed, boot[v] = resampled(hits[name, v, attacker, eps], block, counts)
            point[v] = np.mean(per_seed)
            curves[name, v, attacker, eps] = (point[v], *np.percentile(boot[v], [2.5, 97.5]))
        rows.append({"model": name, "attacker": attacker, "epsilon": str(eps) if eps else "-",
                     **{v: cell(point[v], boot[v]) for v in VERSIONS},
                     **changes(point, boot)})
    return pd.DataFrame(rows), curves


def write(clean, attacked, curves, sizes):
    (data.ROOT / "results" / "defense.md").write_text(
        "# Adversarial training\n\nMade by `python src/defense.py`. One round, examples crafted under this project's "
        f"mutability table and padding and delay, {len(SEEDS)} seeds, 95% bootstrap intervals over one-minute blocks. "
        "`copies only` adds the same training flows again without changing them. A stronger or adaptive attacker may do better "
        "than any attack here.\n\n## Clean test traffic\n\n" + baselines.markdown(clean)
        + "\n## Share of test attack flows still alerted\n\nSame flows for all three versions. SimBA queries the model "
        "it is attacking, so the defended model is attacked directly, not with examples made for the old one.\n\n"
        + baselines.markdown(attacked) + "\n## Training set\n\n" + baselines.markdown(sizes))
    plot(curves)


def plot(curves):
    titles = {"logreg": "Logistic regression", "random_forest": "Random forest", "xgboost": "XGBoost"}
    colors = {"all features free": "#257de0", "this project's table": "#00b894"}
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True)
    for ax, (name, title) in zip(axes, titles.items()):
        for attacker, color in colors.items():
            for version, style in zip(["undefended", "defended"], ["--", "-"]):
                keys = [(name, version, "no attack", 0)] + [(name, version, attacker, e) for e in EPSILONS]
                mean, low, high = np.array([curves[k] for k in keys]).T
                ax.plot(range(len(keys)), mean, color=color, ls=style, lw=2, marker="o", ms=5,
                        label=f"{attacker}, {version}")
                ax.fill_between(range(len(keys)), low, high, color=color, alpha=0.12, lw=0)
        ax.set_title(title)
        ax.set_xticks(range(len(EPSILONS) + 1), ["none"] + [str(e) for e in EPSILONS])
        ax.set_xlabel("attack budget (epsilon)")
        ax.set_ylim(-0.02, 1.02)
        ax.grid(axis="y", color="#dddddd", lw=0.6)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("share of attack flows still alerted")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=4, frameon=False, fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(data.ROOT / "results" / "defense.png", dpi=150)


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--smoke", action="store_true")
    main(args.parse_args().smoke)
