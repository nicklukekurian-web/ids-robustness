# ids-robustness

[![tests](https://github.com/nicklukekurian-web/ids-robustness/actions/workflows/tests.yml/badge.svg)](https://github.com/nicklukekurian-web/ids-robustness/actions/workflows/tests.yml)

*Status, December 2026: the core study, a stronger-attack check and a second dataset are complete.*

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

Full tables are in [results/attack.md](results/attack.md), and the features each attacker may change are in [results/mutability.md](results/mutability.md). The attack method (a SimBA-style search) and one feature list follow [Zaro, arXiv 2611.00713](https://arxiv.org/abs/2611.00713), a preprint, run here under a time split. The match with its numbers is approximate, not exact.

**What the gap shows:** for the tree models, letting an attacker change every feature overstates the weakness compared with changing only what a sender controls. A padding and delay attack that recalculates the dependent features moves the tree models very little. Logistic regression is evaded under every attacker given enough budget.

**What drives the XGBoost difference between the two feature lists:** mostly the initial window size, which a sender can set and Zaro's list keeps fixed ([results/ablation.md](results/ablation.md)). This shows the model relies on it, not that an attack stays functional after changing it.

**SimBA understated the weakness, above all for random forest.** I added two attacks under the same feature limits ([results/stronger.md](results/stronger.md)): HopSkipJump and a random search that starts from SimBA's result and tries values inside each range. A flow counts if any of the three evades, at epsilon 0.5:

| Model | Every feature: SimBA → all three | Zaro's list | My table |
|---|---|---|---|
| logreg | 99.6% → 99.6% | 81.8% → 81.8% | 86.1% → 86.1% |
| random forest | 24.2% → 55.3% | 0.8% → 4.2% | 2.1% → 5.1% |
| XGBoost | 81.7% → 87.8% | 6.8% → 9.6% | 26.6% → 36.3% |

The gain comes from the random search, which also gets up to 2,000 more queries per flow. I did not test whether the extra queries, the in-between values or the several-feature changes matter most. HopSkipJump alone was mostly weaker than SimBA on XGBoost. The order of the three feature sets did not change.

**With no limit on the size of a change** (HopSkipJump only, values may go as far as a benign flow's), my feature table still held random forest to 13% evaded on 2017 and 18% on 2018, but XGBoost reached 59% and 95% ("change of any size" in [results/stronger.md](results/stronger.md) and [results/2018/stronger.md](results/2018/stronger.md)).

**What it does not show:** that any model is robust. A better attack may evade more. The packet attack pads and delays evenly, adds no packets, and assumes the server's replies do not change.

## Defense

![Share of attack flows still alerted, before and after adversarial training](results/defense.png)

One round of adversarial training under this project's feature table ([results/defense.md](results/defense.md)). XGBoost gained against the attackers it was trained for: at epsilon 0.5 the share of attack flows still alerted rose from 73.1% to 95.1%, while adding the same flows unchanged gave 73.9%. Against padding and delay, unchanged copies alone already rose from 87.3% to 95.2% (defended: 99.8%). It did not reliably gain against an attacker free to change every feature. Logistic regression stopped being fooled by padding and delay but got worse under SimBA at several budgets. Clean PR-AUC and recall showed no measurable drop.

The defense was measured against SimBA and padding and delay, not against the stronger random search. This does not make any model robust.

## Second dataset: CSE-CIC-IDS2018

The full set has 63 million flows, so I used a 2.5% sample of each day, keeping attack types under 10,000 flows whole: 1.28 million flows after cleaning, 52,731 of them attacks. Models and settings are the same as for 2017; nothing was retuned. Full tables are in [results/2018/](results/2018/).

PR-AUC with a day, or a pair of days sharing an attack, held out:

| Held out | Attack share of test | Logistic regression | Random forest | XGBoost |
|---|---|---|---|---|
| nothing (time split) | 4.1% | 0.951 | 0.999 | 0.998 |
| SSH brute force | 1.8% | 0.180 | 0.858 | 0.398 |
| DoS | 7.3% | 0.086 | 0.984 | 0.970 |
| DDoS | 13.4% | 0.877 | 0.993 | 0.958 |
| web attacks | 0.12% | 0.005 | 0.195 | 0.071 |
| infiltration | 0.32% | 0.007 | 0.139 | 0.023 |
| botnet | 2.7% | 0.442 | 0.984 | 0.902 |

PR-AUC depends on how rare the attacks are, so compare models within a row, not rows with each other. Random forest catches 91% of held-out web attack flows despite its low PR-AUC there, but only 37% of infiltration flows.

Share of detected attack flows evaded at epsilon 0.5, by any of the three query attacks:

| Model | Every feature | Zaro's list | My table | Padding and delay, largest budget |
|---|---|---|---|---|
| logreg | 99.8% | 99.6% | 99.8% | 99.6% |
| random forest | 63.4% | 0.8% | 1.3% | 0.1% |
| XGBoost | 85.6% | 35.2% | 58.2% | 2.5% |

- **Same as 2017:** some unseen attacks are largely missed; a random split changes little; the tree models look weaker when every feature is free; the initial window size drives much of XGBoost's difference between the two feature lists.
- **Different:** XGBoost is much easier to evade under both constrained lists (my table 58% against 36% on 2017). Held-out DoS, DDoS and botnet are mostly caught by the tree models.
- **Defense:** under my table at epsilon 0.5, XGBoost still alerted on 51.2% of flows before adversarial training, 67.0% with unchanged copies and 95.0% after. Unlike 2017, logistic regression lost clean PR-AUC (0.951 to 0.912), and unchanged copies did the same.

## Related work

- The data is the improved CIC-IDS2017 release described on the KU Leuven DistriNet pages: [dataset errors and fixes](https://intrusion-detection.distrinet-research.be/CNS2022/CICIDS2017.html) and [download](https://intrusion-detection.distrinet-research.be/CNS2022/Dataset_Download.html).
- [Zaro, "Adversarial Robustness Is Not Zero-Day Generalization", arXiv 2611.00713](https://arxiv.org/abs/2611.00713), a single-author preprint, holds out one attack family at a time and also finds detection falling (mean 76.2% for random forest and 40.2% for XGBoost at 1% false positive rate). That is consistent in direction with the held-out days here, but it is a different test and metric, so the numbers are not comparable.

## Citations

The datasets:

- I. Sharafaldin, A. H. Lashkari and A. A. Ghorbani, "Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization", ICISSP 2018. The original [CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html) and [CSE-CIC-IDS2018](https://www.unb.ca/cic/datasets/ids-2018.html).
- G. Engelen, V. Rimmer and W. Joosen, ["Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study"](https://intrusion-detection.distrinet-research.be/WTMC2021), IEEE Security and Privacy Workshops 2021, pp. 7-12. Errors in the original 2017 data and in CICFlowMeter.
- L. Liu, G. Engelen, T. Lynar, D. Essam and W. Joosen, ["Error Prevalence in NIDS datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018"](https://intrusion-detection.distrinet-research.be/CNS2022/), IEEE CNS 2022, pp. 254-262. The improved releases of both datasets, used here.

Models, attacks and software are listed under [References in the report](writeup/report.md#references).

## License

Code is under the [MIT License](LICENSE). The dataset is not included and is not covered by it: do not redistribute it, and credit its authors.

## Limits

- The shuffled-label control averages near chance for the tree models. Logistic regression swings widely both ways from seed to seed and its mean PR-AUC sits above chance, while its mean ROC-AUC does not. On the 2018 data it is less clean. Random forest on the time split averages 0.077 PR-AUC against a chance level of 0.041, almost double, with all 5 seeds above chance, and logistic regression averages 0.084 over 50 seeds ([table](results/2018/shuffled_labels.md)). I have not explained either. This control cannot detect shortcuts in how the testbed generated the attacks.
- Intervals resample one-minute blocks of test traffic. Neighbouring minutes may still be correlated, so they can be too narrow.
- Destination port is not a feature. Real detectors often use it, so these results do not describe a port-aware detector.
- DoS Hulk is excluded (158,468 flows) because the dataset authors advise against treating it as malicious. Results are not directly comparable with work that keeps it.
