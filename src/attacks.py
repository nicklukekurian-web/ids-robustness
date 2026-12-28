"""Feature-mutability table. Run this file to check it and write results/mutability.md.

Attacker: sends the forward (initiating) side of the flow. Can pad, delay or add its own
packets. Cannot remove or shrink traffic the attack needs, or change the other side's replies.
"""
import numpy as np

import data

MTU_PAYLOAD = 1460      # bytes; padding may not push a forward packet past this
FLOW_TIMEOUT = 120e6    # microseconds; a longer flow would be cut in two
TRIPLETS = [(f"{p} Min", f"{p} Mean", f"{p} Max") for p in
            ("Fwd Packet Length", "Bwd Packet Length", "Packet Length", "Flow IAT", "Fwd IAT", "Bwd IAT", "Active", "Idle")]

# The attacker-controllable list in Zaro (2026), appendix VIII, minus Fwd Header Length (dropped in the audit).
ZARO = """Flow Duration|Total Fwd Packet|Total Length of Fwd Packet|Fwd Packet Length Max|Fwd Packet Length Min|
Fwd Packet Length Mean|Fwd Packet Length Std|Flow Bytes/s|Flow Packets/s|Flow IAT Mean|Flow IAT Std|Flow IAT Max|
Flow IAT Min|Fwd IAT Total|Fwd IAT Mean|Fwd IAT Std|Fwd IAT Max|Fwd IAT Min|Fwd Packets/s|Packet Length Min|
Packet Length Max|Packet Length Mean|Packet Length Std|Packet Length Variance|Average Packet Size|
Fwd Segment Size Avg|Fwd Bytes/Bulk Avg|Fwd Packet/Bulk Avg|Fwd Bulk Rate Avg|Subflow Fwd Packets|
Subflow Fwd Bytes|Fwd Act Data Pkts|Active Mean|Active Std|Active Max|Active Min|Idle Mean|Idle Std|Idle Max|
Idle Min|Total TCP Flow Time""".replace("\n", "").split("|")

# (status, features, can the attacker change it, cost to the attack)
# direct: the attacker sets it. derived: moves as a result, must be recomputed. fixed: never changed.
GROUPS = [
    ("direct", ["Total Fwd Packet", "Fwd Act Data Pkts"],
     "Yes, by sending extra packets; only upward.", "More traffic, easier to notice by volume."),
    ("direct", ["Total Length of Fwd Packet", "Fwd Packet Length Max", "Fwd Packet Length Min",
                "Fwd Packet Length Mean", "Fwd Packet Length Std"],
     "Yes, by padding; only upward.", "Bandwidth. Padding must not break what the server parses."),
    ("direct", ["Fwd IAT Total", "Fwd IAT Mean", "Fwd IAT Std", "Fwd IAT Max", "Fwd IAT Min"],
     "Yes, by waiting before sending; only upward.", "Slows the attack; floods and brute force lose rate."),
    ("direct", ["FWD Init Win Bytes"],
     "Yes, through socket options.", "Little. Zaro (2026) keeps window sizes fixed, so results differ here."),
    ("derived", ["Flow Duration", "Total TCP Flow Time", "Flow IAT Mean", "Flow IAT Std", "Flow IAT Max",
                 "Flow IAT Min", "Active Mean", "Active Std", "Active Max", "Active Min", "Idle Mean",
                 "Idle Std", "Idle Max", "Idle Min"],
     "Follows from delays.", "A flow is cut at 120 s, so delays are bounded."),
    ("derived", ["Flow Bytes/s", "Flow Packets/s", "Fwd Packets/s", "Bwd Packets/s"],
     "Follows from bytes, packets and duration.", "Same as padding and delays."),
    ("derived", ["Packet Length Min", "Packet Length Max", "Packet Length Mean", "Packet Length Std",
                 "Packet Length Variance", "Average Packet Size", "Fwd Segment Size Avg", "Down/Up Ratio"],
     "Follows from forward lengths and counts.", "Same as padding and extra packets."),
    ("derived", ["Fwd Bytes/Bulk Avg", "Fwd Packet/Bulk Avg", "Fwd Bulk Rate Avg", "Subflow Fwd Packets",
                 "Subflow Fwd Bytes"],
     "Follows from forward traffic.", "Exact formula not checked."),
    ("fixed", ["Total Bwd packets", "Total Length of Bwd Packet", "Bwd Packet Length Max",
               "Bwd Packet Length Min", "Bwd Packet Length Mean", "Bwd Packet Length Std", "Bwd IAT Total",
               "Bwd IAT Mean", "Bwd IAT Std", "Bwd IAT Max", "Bwd IAT Min", "Bwd Segment Size Avg",
               "Bwd Bytes/Bulk Avg", "Bwd Packet/Bulk Avg", "Bwd Bulk Rate Avg", "Subflow Bwd Packets",
               "Subflow Bwd Bytes", "Bwd Init Win Bytes", "Bwd PSH Flags", "Bwd URG Flags", "Bwd RST Flags"],
     "No, the other side sends these. Assumes its replies do not react to the edits.", ""),
    ("fixed", ["Protocol", "ICMP Code", "ICMP Type", "Fwd Seg Size Min", "Fwd PSH Flags", "Fwd URG Flags",
               "Fwd RST Flags", "FIN Flag Count", "SYN Flag Count", "RST Flag Count", "PSH Flag Count",
               "ACK Flag Count", "URG Flag Count", "CWR Flag Count", "ECE Flag Count"],
     "No in practice: set by the protocol and the operating system.", "Changing them needs a custom stack."),
]


def status():
    """{feature: status}."""
    names = [f for _, features, *_ in GROUPS for f in features]
    assert len(names) == len(set(names)), "a feature is listed twice"
    return {f: s for s, features, *_ in GROUPS for f in features}


def signed_log(x):
    return np.sign(x) * np.log1p(np.abs(x))


class Space:
    """Standardised signed-log space, fitted on training data."""

    def __init__(self, X_train, names, integer):
        z = signed_log(X_train.astype("float64"))
        self.mu, self.sd = z.mean(0), z.std(0)
        self.sd[self.sd == 0] = 1
        self.low, self.high = X_train.min(0), X_train.max(0)
        self.integer = integer
        self.triplets = [[names.index(f) for f in t] for t in TRIPLETS if all(f in names for f in t)]

    def z(self, x):
        return (signed_log(x.astype("float64")) - self.mu) / self.sd

    def value(self, z, j):
        """Raw value of column j at position z, kept in the training range."""
        v = z * self.sd[j] + self.mu[j]
        v = np.clip(np.sign(v) * np.expm1(np.abs(v)), self.low[j], self.high[j])
        return np.round(v) if self.integer[j] else v


def simba(score, space, X, columns, eps, rng, passes=2):
    """Query-only coordinate search: keep a +-eps change to one feature if the attack score drops.

    Every value stays within eps of the original (L-infinity) before min <= mean <= max reordering.
    """
    z0 = space.z(X)
    adv, best = X.copy(), score(X)
    for _ in range(passes):
        for j in rng.permutation(columns):
            for sign in rng.permutation([-1, 1]):
                cand = adv.copy()
                cand[:, j] = space.value(z0[:, j] + sign * eps, j)
                for t in space.triplets:
                    if j in t:
                        cand[:, t] = np.sort(cand[:, t], axis=1)
                s = score(cand)
                better = s < best
                adv[better], best[better] = cand[better], s[better]
    return adv


def apply_edits(flows, pad, delay):
    """Pad every forward packet by `pad` bytes and wait `delay` us longer before each later one.

    Returns (edited flows, mask of flows where the edit is possible). Server traffic is unchanged.
    Exact from flow aggregates (checked against the data): forward and combined packet lengths, rates,
    forward IAT, mean flow IAT. Approximate: max flow IAT. Left alone: flow IAT min and std, subflow,
    bulk, active and idle features.
    """
    f = flows.astype("float64")
    n, m = f["Total Fwd Packet"], f["Total Bwd packets"]
    ok = np.ones(len(f), bool)
    if pad:
        ok &= ((n > 0) & (f["Fwd Packet Length Max"] + pad <= MTU_PAYLOAD)).to_numpy()
        f["Total Length of Fwd Packet"] += n * pad
        for c in ("Fwd Packet Length Max", "Fwd Packet Length Min", "Fwd Packet Length Mean", "Fwd Segment Size Avg"):
            f[c] += pad
        f["Fwd Act Data Pkts"] = n
        mean = (f["Total Length of Fwd Packet"] + f["Total Length of Bwd Packet"]) / (n + m)
        ss = sum((k - 1).clip(lower=0) * f[f"{d} Packet Length Std"] ** 2 + k * (f[f"{d} Packet Length Mean"] - mean) ** 2
                 for d, k in (("Fwd", n), ("Bwd", m)))
        f["Packet Length Mean"] = f["Average Packet Size"] = mean
        f["Packet Length Variance"] = (ss / (n + m - 1).clip(lower=1)).where(n + m > 1, 0)
        f["Packet Length Std"] = np.sqrt(f["Packet Length Variance"])
        f["Packet Length Max"] = np.maximum(f["Fwd Packet Length Max"], f["Bwd Packet Length Max"])
        low = np.minimum(f["Fwd Packet Length Min"], f["Bwd Packet Length Min"])
        f["Packet Length Min"] = low.where(m > 0, f["Fwd Packet Length Min"])
    if delay:
        gaps = (n - 1).clip(lower=0)
        added = gaps * delay
        ok &= ((gaps > 0) & (f["Flow Duration"] + added <= FLOW_TIMEOUT)).to_numpy()
        f["Fwd IAT Total"] += added
        for c in ("Fwd IAT Mean", "Fwd IAT Max", "Fwd IAT Min", "Flow IAT Max"):
            f[c] += delay * (gaps > 0)
        f["Flow Duration"] += added
        f["Total TCP Flow Time"] += added.where(f["Total TCP Flow Time"] > 0, 0)
        f["Flow IAT Mean"] = f["Flow Duration"] / (n + m - 1).clip(lower=1)
    if pad or delay:
        seconds = (f["Flow Duration"] / 1e6).where(f["Flow Duration"] > 0)
        total = f["Total Length of Fwd Packet"] + f["Total Length of Bwd Packet"]
        for c, amount in (("Flow Bytes/s", total), ("Flow Packets/s", n + m), ("Fwd Packets/s", n), ("Bwd Packets/s", m)):
            f[c] = (amount / seconds).fillna(0)
    return f, ok


def check():
    """The formulas used by apply_edits must reproduce real flows before any edit."""
    df, _ = data.clean(data.load())
    flows = df[data.features(df)].sample(50_000, random_state=0)
    # A tiny edit switches every recomputation on without changing the values in any visible way.
    same, _ = apply_edits(flows, 1e-9, 1e-9)
    for c in flows.columns.drop("Fwd Act Data Pkts"):
        close = np.isclose(same[c], flows[c], rtol=1e-4, atol=1e-2).mean()
        assert close > 0.999, (c, close)
    padded, ok = apply_edits(flows, 10, 0)
    assert ok.any() and np.allclose(padded["Total Length of Fwd Packet"] - flows["Total Length of Fwd Packet"],
                                    10 * flows["Total Fwd Packet"])
    assert set(ZARO) <= set(flows.columns) and len(ZARO) == 41, set(ZARO) - set(flows.columns)
    print("attacks.py self-check passed")


if __name__ == "__main__":
    check()
    header = data.pd.read_csv(sorted((data.ROOT / "data").glob("*.csv"))[0], nrows=1).assign(day="")
    features = data.features(header)
    table = status()
    assert set(table) == set(features), (set(features) - set(table), set(table) - set(features))
    rows = [f"| {f} | {s} | {can} | {cost} |" for s, group, can, cost in GROUPS for f in group]
    counts = {s: list(table.values()).count(s) for s in ("direct", "derived", "fixed")}
    (data.ROOT / "results" / "mutability.md").write_text(
        "# Feature mutability\n\nMade by `python src/attacks.py`. Judgements, not measurements.\n\n"
        f"Direct: {counts['direct']}. Derived: {counts['derived']}. Fixed: {counts['fixed']}.\n\n"
        "| Feature | Status | Can the attacker change it? | Cost to the attack |\n|---|---|---|---|\n"
        + "\n".join(rows) + "\n")
    print(counts)
