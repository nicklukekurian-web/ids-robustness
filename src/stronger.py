"""Two more attacks under the same feature limits as SimBA.

python src/stronger.py           full run, writes results/stronger.md
python src/stronger.py --smoke   a few validation flows, one seed, writes nothing

HopSkipJump (from ART) only sees alert / no alert, and looks for the smallest change that stops the
alert. It starts from the attack flow with its changeable features copied from a benign training flow.
Random search starts from SimBA's result and, unlike SimBA, tries values anywhere inside the budget
and several features at once, so it can land between a tree's split points.
Settings were chosen on validation flows, before these attacks were run on test flows.
"""
import argparse
import time
import warnings

import numpy as np
import pandas as pd
from joblib import Parallel, cpu_count, delayed

import attacks
import baselines
import data
import models
from controls import block_draws
from evasion import EPSILONS, N_BOOT, PER_LABEL, SEEDS, pick, resampled, setup

DONORS = 500            # benign training flows to start from
STEPS = 2000            # random search tries per flow
HSJ = {"max_iter": 60, "max_eval": 5000, "init_eval": 100, "norm": np.inf, "batch_size": 4096}


# ART's step-size search halves a step until the flow evades and has no exit. After this many
# one-flow queries in a row the step is exactly zero, so it can never succeed.
STALL = 2000


class Stalled(Exception):
    pass


def stop_stalls(predict):
    singles = 0

    def guarded(Z):
        nonlocal singles
        singles = singles + 1 if len(Z) == 1 else 0
        if singles > STALL:
            raise Stalled
        return predict(Z)

    return guarded


def to_raw(space, Z, x0, z0, columns):
    """Raw flows from positions in z space. Only `columns` can differ from the original flow x0."""
    X = np.tile(x0, (len(Z), 1))
    for j in columns:
        X[:, j] = np.where(np.abs(Z[:, j] - z0[j]) < 1e-5, x0[j], space.value(Z[:, j], j))
    for t in space.triplets:
        if set(t) <= set(columns):
            X[:, t] = np.sort(X[:, t], axis=1)
    return X


def random_search(score, space, X, start, columns, eps, rng, steps=STEPS):
    """Keep a random change of 1 to 8 features if the attack score does not rise. Starts from `start`."""
    z0 = space.z(X)
    adv, best = start.copy(), score(start)
    columns = np.asarray(columns)
    for _ in range(steps):
        chosen = rng.choice(columns, min(int(rng.integers(1, 9)), len(columns)), replace=False)
        cand = adv.copy()
        for j in chosen:
            # half the time an end of the range, otherwise any value inside it
            u = np.clip(rng.uniform(-2, 2, len(X)), -1, 1)
            cand[:, j] = space.value(z0[:, j] + u * eps, j)
        for t in space.triplets:
            if set(t) & set(chosen):
                cand[:, t] = np.sort(cand[:, t], axis=1)
        s = score(cand)
        keep = s <= best  # equal is kept: tree scores are flat between split points
        adv[keep], best[keep] = cand[keep], s[keep]
    return adv


def attack_chunk(model, threshold, space, flows, donors, columns, seeds):
    """For each flow: (Linf distance in z space of the best evasion found, inf if none; did it stall)."""
    warnings.filterwarnings("ignore")
    from art.attacks.evasion import HopSkipJump
    from art.estimators.classification import BlackBoxClassifier

    bounds = (float(space.z(space.low[None]).min()), float(space.z(space.high[None]).max()))
    mask = np.zeros(flows.shape[1], "float32")
    mask[columns] = 1
    out = []
    for x0, seed in zip(flows, seeds):
        z0 = space.z(x0[None])[0]

        def predict(Z):
            alert = models.score(model, to_raw(space, np.asarray(Z, "float64"), x0, z0, columns)) > threshold
            return np.eye(2, dtype="float32")[alert.astype(int)]

        starts = np.tile(x0, (len(donors), 1))
        starts[:, columns] = donors[:, columns]
        quiet = starts[models.score(model, starts) <= threshold]
        if not len(quiet):
            out.append((np.inf, False))
            continue
        z_quiet = space.z(quiet)
        nearest = z_quiet[np.abs(z_quiet - z0).max(1).argmin()]

        np.random.seed(seed)
        attack = HopSkipJump(BlackBoxClassifier(stop_stalls(predict), (len(x0),), 2, clip_values=bounds),
                             verbose=False, **HSJ)
        stalled = False
        try:
            found = attack.generate(z0[None].astype("float32"), x_adv_init=nearest[None].astype("float32"),
                                    mask=mask[None])
        except Stalled:
            found, stalled = nearest[None], True  # only the starting point counts for this flow
        best = np.inf
        for z in (found[0], nearest):
            x = to_raw(space, z[None].astype("float64"), x0, z0, columns)
            if models.score(model, x)[0] <= threshold:  # measured on the flow actually produced
                best = min(best, float(np.abs(space.z(x)[0] - z0).max()))
        out.append((best, stalled))
    return out


def main(smoke=False):
    df, names, X, y, labels, train, val, test, space = setup()
    status = attacks.status()
    sets = {"all features free": list(range(len(names))),
            "Zaro list": [names.index(f) for f in attacks.ZARO],
            "this project's table": [i for i, f in enumerate(names) if status[f] != "fixed"]}
    target = val if smoke else test  # a smoke test never touches the test set
    hits, reach = {}, {}
    stalls = runs = 0

    for seed in range(1) if smoke else SEEDS:
        for name in models.MODELS:
            model = models.fit(name, X[train], y[train], X[val], y[val], seed)
            if name != "logreg":
                model.set_params(n_jobs=1)  # the flows are spread over processes instead
            threshold = models.threshold(y[val], models.score(model, X[val]))
            attack_rows = target[y[target] == 1]
            rows = pick(labels, attack_rows[models.score(model, X[attack_rows]) > threshold],
                        np.random.default_rng(seed))
            if smoke:
                rows = rows[::12]
            donors = X[np.random.default_rng(seed).choice(train[y[train] == 0], DONORS, replace=False)]

            for attacker, columns in sets.items():
                started = time.time()
                chunks = np.array_split(np.arange(len(rows)), min(len(rows), cpu_count()))
                distance, stalled = np.concatenate(Parallel(n_jobs=-1)(
                    delayed(attack_chunk)(model, threshold, space, X[rows[c]], donors, columns,
                                          (seed * 10_000_000 + rows[c]) % 2**32) for c in chunks)).T
                stalls, runs = stalls + int(stalled.sum()), runs + len(rows)
                reach.setdefault((name, attacker), []).append((rows, np.isfinite(distance)))
                for eps in EPSILONS:
                    def score(x):
                        return models.score(model, x.astype("float32"))

                    adv = attacks.simba(score, space, X[rows], columns, eps, np.random.default_rng(seed))
                    simba = score(adv) <= threshold
                    searched = score(random_search(score, space, X[rows], adv, columns, eps,
                                                   np.random.default_rng(seed), 100 if smoke else STEPS)) <= threshold
                    jump = distance <= eps + 1e-5
                    for method, evaded in (("SimBA", simba), ("HopSkipJump", jump), ("random search", searched),
                                           ("any of the three", simba | jump | searched)):
                        hits.setdefault((name, attacker, eps, method), []).append((rows, evaded))
                print(f"seed {seed} {name:14} {attacker:22} flows {len(rows)} "
                      f"hsj@0.5 {np.mean(distance <= 0.5):.3f} simba@0.5 {simba.mean():.3f} "
                      f"search@0.5 {searched.mean():.3f} any size {np.isfinite(distance).mean():.3f} stalled {int(stalled.sum())} ({time.time() - started:.0f}s)", flush=True)

    if smoke:
        return

    block, draws = block_draws(df, N_BOOT)
    counts = np.array(list(draws), dtype="float32")

    def cell(per_seed):
        point, boot = resampled(per_seed, block, counts)
        low, high = np.percentile(boot, [2.5, 97.5])
        return f"{np.mean(point):.4f} [{low:.4f}, {high:.4f}]"

    table = [{"model": name, "attacker": attacker, "epsilon": str(eps),
              **{m: cell(hits[name, attacker, eps, m]) for m in ("SimBA", "HopSkipJump", "random search", "any of the three")}}
             for name, attacker, eps, method in hits if method == "SimBA"]
    anysize = [{"model": name, "attacker": attacker, "evaded_with_no_limit_on_size": cell(v)}
               for (name, attacker), v in reach.items()]
    (data.RESULTS / "stronger.md").write_text(
        "# Stronger attacks\n\nMade by `python src/stronger.py`. Share of detected test attack flows "
        f"that stop raising an alert, at most {PER_LABEL} per attack label, {len(SEEDS)} seeds, 95% bootstrap "
        "intervals over one-minute blocks. All attacks see the same flows and may change the same features. "
        "Random search starts from SimBA's result, so it is never worse, and gets up to 2,000 more queries per flow. A stronger attack may still do better.\n\n"
        + baselines.markdown(pd.DataFrame(table))
        + "\n## Change of any size\n\nWhat HopSkipJump reaches when the changeable features can move as far as "
        "a benign flow's values.\n\n" + baselines.markdown(pd.DataFrame(anysize))
        + (f"\n{stalls} of {runs} HopSkipJump runs stalled and were stopped; for those only the starting point "
           "counts.\n" if stalls else ""))


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--smoke", action="store_true")
    main(args.parse_args().smoke)
