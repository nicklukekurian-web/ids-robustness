# ids-robustness

How much does a flow-based ML intrusion detector lose (a) under leakage-safe splits instead of a random split, and (b) under evasion limited to features an attacker can actually change?

Read the [report](writeup/report.md). Choices and rejected options are in [DECISIONS.md](DECISIONS.md), and the data audit is in [notebooks/01_audit.ipynb](notebooks/01_audit.ipynb).

## Data

The 2022 improved release of CIC-IDS2017 (Engelen et al., KU Leuven DistriNet), chosen because the original has documented flow-construction and labelling errors. See [data/README.md](data/README.md).

## Run it

Needs [uv](https://docs.astral.sh/uv/) and, on macOS, `brew install libomp`. Download the data as described in [data/README.md](data/README.md), then:

```bash
./run_all.sh
```

It rebuilds every table and chart in `results/`.

<!-- results -->
## Results

95% intervals in brackets; see [results/intervals.md](results/intervals.md) for every metric and [the shuffled-label control](results/shuffled_labels.md). `held_out_<day>` tests on attacks from a day the model never trained on.

| split | model | pr_auc | recall | fpr |
|---|---|---|---|---|
| random | logreg | 0.9881 [0.9784, 0.9931] | 0.9789 [0.9681, 0.9857] | 0.0099 [0.0094, 0.0103] |
| random | random_forest | 1.0000 [0.9999, 1.0000] | 1.0000 [0.9999, 1.0000] | 0.0100 [0.0096, 0.0104] |
| random | xgboost | 1.0000 [0.9999, 1.0000] | 1.0000 [0.9999, 1.0000] | 0.0100 [0.0097, 0.0104] |
| time | logreg | 0.9759 [0.9095, 0.9915] | 0.9557 [0.8780, 0.9795] | 0.0093 [0.0084, 0.0102] |
| time | random_forest | 0.9993 [0.9964, 0.9998] | 0.9994 [0.9981, 0.9999] | 0.0085 [0.0072, 0.0098] |
| time | xgboost | 0.9998 [0.9990, 1.0000] | 0.9996 [0.9984, 0.9999] | 0.0112 [0.0097, 0.0127] |
| held_out_friday | logreg | 0.9891 [0.9752, 0.9947] | 0.9664 [0.9499, 0.9752] | 0.0093 [0.0084, 0.0103] |
| held_out_friday | random_forest | 0.9992 [0.9984, 0.9996] | 0.9987 [0.9976, 0.9993] | 0.0072 [0.0060, 0.0087] |
| held_out_friday | xgboost | 0.9876 [0.9812, 0.9913] | 0.9248 [0.9151, 0.9325] | 0.0126 [0.0116, 0.0138] |
| held_out_thursday | logreg | 0.6905 [0.6025, 0.7506] | 0.7453 [0.6717, 0.7993] | 0.0113 [0.0101, 0.0126] |
| held_out_thursday | random_forest | 0.9093 [0.8751, 0.9361] | 0.9517 [0.9359, 0.9641] | 0.0119 [0.0103, 0.0137] |
| held_out_thursday | xgboost | 0.9133 [0.8753, 0.9390] | 0.9138 [0.8847, 0.9356] | 0.0101 [0.0091, 0.0112] |
| held_out_tuesday | logreg | 0.0761 [0.0624, 0.0911] | 0.0014 [0.0000, 0.0054] | 0.0135 [0.0098, 0.0180] |
| held_out_tuesday | random_forest | 0.6990 [0.6373, 0.7558] | 0.8340 [0.8026, 0.8658] | 0.0127 [0.0112, 0.0141] |
| held_out_tuesday | xgboost | 0.2412 [0.1913, 0.2938] | 0.1561 [0.1295, 0.1847] | 0.0111 [0.0099, 0.0124] |
| held_out_wednesday | logreg | 0.3883 [0.1935, 0.4919] | 0.3549 [0.1761, 0.4497] | 0.0077 [0.0069, 0.0087] |
| held_out_wednesday | random_forest | 0.9484 [0.9178, 0.9631] | 0.9652 [0.9527, 0.9786] | 0.0084 [0.0077, 0.0091] |
| held_out_wednesday | xgboost | 0.8945 [0.8087, 0.9308] | 0.7975 [0.7100, 0.8527] | 0.0085 [0.0077, 0.0093] |
<!-- /results -->

## Evasion

![Share of detected attack flows that evade each model](results/evasion.png)

Full tables are in [results/attack.md](results/attack.md), and the features each attacker may change are in [results/mutability.md](results/mutability.md). The attack method (SimBA) and one feature list follow [Zaro, arXiv 2611.00713](https://arxiv.org/abs/2611.00713), a preprint, run here under a time split. The match with its numbers is approximate, not exact.

**What the gap shows:** for the tree models, letting an attacker change every feature overstates the weakness compared with changing only what a sender controls. A padding and delay attack that recalculates the dependent features moves the tree models very little. Logistic regression is evaded under every attacker given enough budget.

**What drives the XGBoost difference between the two feature lists:** mostly the initial window size, which a sender can set and Zaro's list keeps fixed ([results/ablation.md](results/ablation.md)). This shows the model relies on it, not that an attack stays functional after changing it.

**What it does not show:** that any model is robust. SimBA only tries the two ends of each feature's range, so it can step over a tree's split points, and it may be a weak attack on random forest even with every feature free. The packet attack pads and delays evenly, adds no packets, and assumes the server's replies do not change.

## Defense

![Share of attack flows still alerted, before and after adversarial training](results/defense.png)

One round of adversarial training under this project's feature table ([results/defense.md](results/defense.md)). XGBoost gained against the attackers it was trained for: at epsilon 0.5 the share of attack flows still alerted rose from 73.1% to 95.1%, while adding the same flows unchanged gave 73.9%. Against padding and delay, unchanged copies alone already rose from 87.3% to 95.2% (defended: 99.8%). It did not reliably gain against an attacker free to change every feature. Logistic regression stopped being fooled by padding and delay but got worse under SimBA at several budgets. Clean PR-AUC and recall showed no measurable drop.

This does not make any model robust. A stronger or adaptive attacker may do better than the attacks tried here.

## Limits

- The shuffled-label control averages near chance for the tree models. Logistic regression swings widely both ways from seed to seed and its mean PR-AUC sits above chance, while its mean ROC-AUC does not. This control cannot detect shortcuts in how the testbed generated the attacks.
- Intervals resample one-minute blocks of test traffic. Neighbouring minutes may still be correlated, so they can be too narrow.
- Destination port is not a feature. Real detectors often use it, so these results do not describe a port-aware detector.
- DoS Hulk is excluded (158,468 flows) because the dataset authors advise against treating it as malicious. Results are not directly comparable with work that keeps it.
