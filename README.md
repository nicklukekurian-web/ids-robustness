# ids-robustness

How much does a flow-based ML intrusion detector lose (a) under leakage-safe splits instead of a random split, and (b) under evasion limited to features an attacker can actually change?

**Main finding: detection that looks near perfect on known attacks collapses when a whole capture day is held out.** PR-AUC with Tuesday (FTP and SSH password guessing) held out:

- **Random forest: 0.70**, against 0.999 on the time split (mean of 5 seeds, range 0.52 to 0.80)
- **XGBoost: 0.24**, against 1.000
- **Logistic regression: 0.08**, against 0.976

Other held-out days fall less (table below). Also: letting an attacker change every feature overstates how weak the tree models are against a sender, and one round of adversarial training helps XGBoost against the attacker it was trained for but not reliably otherwise. None of the models is shown to be robust.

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

PR-AUC with 95% intervals. `time` tests known attacks on later traffic; `held_out_<day>` tests on attacks from a day the model never trained on. Recall, false positive rate and the random split are in [results/intervals.md](results/intervals.md); see also [the shuffled-label control](results/shuffled_labels.md).

| split | logreg | random_forest | xgboost |
|---|---|---|---|
| time | 0.9759 [0.9095, 0.9915] | 0.9993 [0.9964, 0.9998] | 0.9998 [0.9990, 1.0000] |
| held_out_friday | 0.9891 [0.9752, 0.9947] | 0.9992 [0.9984, 0.9996] | 0.9876 [0.9812, 0.9913] |
| held_out_thursday | 0.6905 [0.6025, 0.7506] | 0.9093 [0.8751, 0.9361] | 0.9133 [0.8753, 0.9390] |
| held_out_tuesday | 0.0761 [0.0624, 0.0911] | 0.6990 [0.6373, 0.7558] | 0.2412 [0.1913, 0.2938] |
| held_out_wednesday | 0.3883 [0.1935, 0.4919] | 0.9484 [0.9178, 0.9631] | 0.8945 [0.8087, 0.9308] |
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

## Related work

- The data is the improved CIC-IDS2017 release described on the KU Leuven DistriNet pages: [dataset errors and fixes](https://intrusion-detection.distrinet-research.be/CNS2022/CICIDS2017.html) and [download](https://intrusion-detection.distrinet-research.be/CNS2022/Dataset_Download.html).
- [Zaro, "Adversarial Robustness Is Not Zero-Day Generalization", arXiv 2611.00713](https://arxiv.org/abs/2611.00713), a single-author preprint, holds out one attack family at a time and also finds detection falling (mean 76.2% for random forest and 40.2% for XGBoost at 1% false positive rate). That is consistent in direction with the held-out days here, but it is a different test and metric, so the numbers are not comparable.

## License

Code is under the [MIT License](LICENSE). The dataset is not included and is not covered by it: do not redistribute it, and credit its authors.

## Limits

- The shuffled-label control averages near chance for the tree models. Logistic regression swings widely both ways from seed to seed and its mean PR-AUC sits above chance, while its mean ROC-AUC does not. This control cannot detect shortcuts in how the testbed generated the attacks.
- Intervals resample one-minute blocks of test traffic. Neighbouring minutes may still be correlated, so they can be too narrow.
- Destination port is not a feature. Real detectors often use it, so these results do not describe a port-aware detector.
- DoS Hulk is excluded (158,468 flows) because the dataset authors advise against treating it as malicious. Results are not directly comparable with work that keeps it.
