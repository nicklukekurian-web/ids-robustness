# ids-robustness

How much does a flow-based ML intrusion detector lose (a) under leakage-safe splits instead of a random split, and (b) under evasion limited to features an attacker can actually change?

Status: audit and first baselines done (see [notebooks/01_audit.ipynb](notebooks/01_audit.ipynb) and [DECISIONS.md](DECISIONS.md)). First results are point estimates without intervals yet: [results/baselines.md](results/baselines.md), [per attack label](results/baselines_per_class.md).

## Data

The 2022 improved release of CIC-IDS2017 (Engelen et al., KU Leuven DistriNet), chosen because the original has documented flow-construction and labelling errors. See [data/README.md](data/README.md).

## Setup

```bash
uv venv --python 3.12
uv pip install -r requirements.txt
```

On macOS, XGBoost also needs `brew install libomp`.

After downloading the data:

```bash
.venv/bin/python src/data.py
```

This writes [results/row_counts.md](results/row_counts.md): 2,099,976 flows across five capture days.

## Limits

- Destination port is not a feature. Real detectors often use it, so these results do not describe a port-aware detector.
- DoS Hulk is excluded (158,468 flows) because the dataset authors advise against treating it as malicious. Results are not directly comparable with work that keeps it.
