"""Sample CSE-CIC-IDS2018 straight from its zip into data/cicids2018/, one CSV per day.

python src/sample2018.py

The full set (63 million flows) does not fit in memory. Each flow is kept with probability
FRACTION. Attack labels with under 10,000 flows are kept whole, so they are more common in the
sample than in the data.
"""
import zipfile

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

import data

FOLDER = data.ROOT / "data" / "cicids2018"
ZIP = FOLDER / "CSECICIDS2018_improved.zip"
FRACTION, SEED = 0.025, 0
RARE = ["DDoS-LOIC-UDP", "DoS Slowloris", "Infiltration - Communication Victim Attacker",
        "Infiltration - Dropbox Download", "Web Attack - Brute Force", "Web Attack - SQL", "Web Attack - XSS"]


def sample(name, index):
    rng = np.random.default_rng([SEED, index])
    seen, parts = 0, []
    with zipfile.ZipFile(ZIP) as z, z.open(name) as f:
        for chunk in pd.read_csv(f, chunksize=200_000):
            seen += len(chunk)
            parts.append(chunk[(rng.random(len(chunk)) < FRACTION) | chunk["Label"].isin(RARE)])
    out = pd.concat(parts)
    out.to_csv(FOLDER / name, index=False)
    print(f"{name}: kept {len(out):,} of {seen:,}", flush=True)
    return seen, out["Label"].isin(RARE).sum()


if __name__ == "__main__":
    with zipfile.ZipFile(ZIP) as z:
        names = sorted(z.namelist())
    done = Parallel(n_jobs=5)(delayed(sample)(name, i) for i, name in enumerate(names))
    seen, rare = np.sum(done, axis=0)
    assert seen == 63_195_145, seen
    assert rare == 2527 + 8490 + 204 + 85 + 131 + 39 + 113, "a rare flow was lost"
