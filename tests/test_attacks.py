"""Tests that need no dataset. Run: python tests/test_attacks.py (or pytest)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import attacks
from stronger import STALL, Stalled, random_search, stop_stalls


def flow(fwd, bwd, fwd_times, bwd_times):
    """Flow features worked out from individual packets. Times in microseconds."""
    fwd, bwd = np.array(fwd, float), np.array(bwd, float)
    both = np.r_[fwd, bwd]
    times = np.sort(np.r_[fwd_times, bwd_times])
    gaps = np.diff(np.sort(fwd_times))
    duration = times[-1] - times[0]
    seconds = duration / 1e6
    std = lambda v: v.std(ddof=1) if len(v) > 1 else 0.0
    return {
        "Total Fwd Packet": len(fwd), "Total Bwd packets": len(bwd),
        "Total Length of Fwd Packet": fwd.sum(), "Total Length of Bwd Packet": bwd.sum(),
        "Fwd Packet Length Max": fwd.max(), "Fwd Packet Length Min": fwd.min(),
        "Fwd Packet Length Mean": fwd.mean(), "Fwd Packet Length Std": std(fwd), "Fwd Segment Size Avg": fwd.mean(),
        "Bwd Packet Length Max": bwd.max(), "Bwd Packet Length Min": bwd.min(),
        "Bwd Packet Length Mean": bwd.mean(), "Bwd Packet Length Std": std(bwd),
        "Packet Length Max": both.max(), "Packet Length Min": both.min(), "Packet Length Mean": both.mean(),
        "Packet Length Std": std(both), "Packet Length Variance": std(both) ** 2, "Average Packet Size": both.mean(),
        "Fwd Act Data Pkts": int((fwd > 0).sum()),
        "Fwd IAT Total": gaps.sum(), "Fwd IAT Mean": gaps.mean(), "Fwd IAT Max": gaps.max(), "Fwd IAT Min": gaps.min(),
        "Flow IAT Max": np.diff(times).max(), "Flow IAT Mean": duration / (len(both) - 1),
        "Flow Duration": duration, "Total TCP Flow Time": duration,
        "Flow Bytes/s": both.sum() / seconds, "Flow Packets/s": len(both) / seconds,
        "Fwd Packets/s": len(fwd) / seconds, "Bwd Packets/s": len(bwd) / seconds,
    }


def test_padding_and_delay_match_the_packets():
    fwd, bwd, fwd_times, bwd_times = [40, 100, 60], [200, 20], [0, 1000, 5000], [500, 1500]
    pad, delay = 30, 2000
    before = pd.DataFrame([flow(fwd, bwd, fwd_times, bwd_times)])
    # the i-th later packet waits i delays; replies keep their times
    after = flow([v + pad for v in fwd], bwd, [t + i * delay for i, t in enumerate(fwd_times)], bwd_times)
    edited, possible = attacks.apply_edits(before, pad, delay)
    assert possible.all()
    for name, value in after.items():
        if name != "Flow IAT Max":  # documented as approximate
            assert np.isclose(edited[name].iloc[0], value), (name, edited[name].iloc[0], value)


def test_impossible_edits_are_flagged():
    before = pd.DataFrame([flow([1400, 100], [20], [0, 1000], [500])])
    assert not attacks.apply_edits(before, 100, 0)[1].any(), "padding past the packet size limit"
    assert not attacks.apply_edits(before, 0, attacks.FLOW_TIMEOUT)[1].any(), "delay past the flow timeout"


def test_search_stays_in_budget_and_never_scores_worse():
    rng = np.random.default_rng(0)
    X = rng.uniform(1, 100, (200, 5)).astype("float32")
    space = attacks.Space(X, list("abcde"), [False] * 5)
    score = lambda x: x[:, 0] / 100 + x[:, 1] / 100
    columns, eps = [0, 1, 2], 0.2
    adv = attacks.simba(score, space, X, columns, eps, np.random.default_rng(0))
    out = random_search(score, space, X, adv, columns, eps, np.random.default_rng(0), steps=50)
    assert (score(out) <= score(adv)).all()
    assert (np.abs(space.z(out) - space.z(X)) <= eps + 1e-5).all()
    assert np.array_equal(out[:, 3:], X[:, 3:]), "fixed features changed"


def test_endless_single_queries_are_stopped():
    guarded = stop_stalls(len)
    for _ in range(3):
        for _ in range(STALL):
            guarded([0])
        guarded([0, 0])  # a batch resets the count
    try:
        for _ in range(STALL + 1):
            guarded([0])
    except Stalled:
        return
    raise AssertionError("not stopped")


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("passed", name)
