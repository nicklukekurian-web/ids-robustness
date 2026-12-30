# How much of an ML intrusion detector survives honest testing and a realistic attacker?

Nick Kurian, December 2026

## Summary

I trained three detectors (logistic regression, random forest, XGBoost) on the corrected 2022 release of CIC-IDS2017 and asked two questions.

1. **Does a random train/test split inflate the scores?** Only slightly for known attacks. Holding out a whole day of unseen attacks is where the scores fall apart.
2. **How much can an attacker evade when limited to what they can really change?** Much less than a free-for-all attack suggests for the tree models. Logistic regression is evaded either way.

One round of adversarial training under the same limits helped XGBoost against the attacker it was trained for, gave mixed results against an unconstrained one, and made logistic regression worse under some attacks. A control with unchanged copies shows that part of the change comes from simply adding attack rows. Nothing here shows that any model is robust.

## Data

The dataset is the [improved CIC-IDS2017](https://intrusion-detection.distrinet-research.be/CNS2022/Dataset_Download.html) from KU Leuven DistriNet, which documents [errors in the original](https://intrusion-detection.distrinet-research.be/CNS2022/CICIDS2017.html). The download has 2,099,976 flows over five capture days.

Removed before any split:

| Step | Rows | Reason |
|---|---|---|
| "Attempted" flows | 11,979 | Neither clean benign traffic nor a successful attack |
| DoS Hulk | 158,468 | The dataset authors advise against treating it as malicious |
| Infinite rates | 5 | Too few to matter |
| Same features, both classes | 2,678 | No model can get them right |
| Duplicate feature rows | 379,207 | The same flow must not sit on both sides of a split |

That leaves 1,547,639 flows, 123,825 of them attacks. Identifiers (addresses, ports, timestamps, flow ids) are not features. Destination port is dropped because nearly every attack label except port scans sits on one port. Two header-length columns with negative values are dropped. 80 features remain.

## Method

**Splits.** The headline split cuts each (day, attack label) group by time: first 60% train, next 20% validation, last 20% test. Flows that run across a boundary are removed. A random split is kept only for comparison. A secondary test trains on four days and tests on the fifth.

**Operating point.** The alert threshold gives a 1% false positive rate on validation. Model settings are picked on validation PR-AUC.

**Uncertainty.** 95% intervals come from 1,000 bootstrap resamples of one-minute capture blocks, drawn within each day. Flows in the same minute are related, so resampling single flows would give intervals that are too narrow.

**Control.** Training labels are shuffled and the models retrained. Scores should fall to chance.

**Attacks.** The query-only attack is a SimBA-style search, which changes one feature at a time and keeps the change if the model's attack score drops. The budget epsilon is the largest change per feature in standardised signed-log space. It runs with three feature sets: every feature; the 41 features in [Zaro's](https://arxiv.org/abs/2611.00713) list that survive my audit (a preprint); and my own table of 44 features a sender can change directly or that follow from those changes ([mutability table](../results/mutability.md)). Two further query-only attacks run under the same feature sets: HopSkipJump, and a random search that starts from SimBA's result, changes one to eight features at a time and tries values inside each range, for 2,000 queries. Their settings were chosen on validation flows. A packet-level attack pads every forward packet and delays it, then recalculates the dependent features. I checked the padding and delay formulas against real flows.

**Defense.** Evasive copies of training attack flows, made against the undefended model with my feature table and with random padding and delay, are added as attacks. The model is retrained and the threshold reset on clean validation data. The settings were fixed before any test result was seen.

## Results

### Splits

| Split | Model | PR-AUC [95% CI] |
|---|---|---|
| random | logreg | 0.9881 [0.9784, 0.9931] |
| time | logreg | 0.9759 [0.9095, 0.9915] |
| time | random forest | 0.9993 [0.9964, 0.9998] |
| time | XGBoost | 0.9998 [0.9990, 1.0000] |

Random minus time PR-AUC is +0.012 [-0.003, +0.073] for logistic regression, +0.0007 [+0.0002, +0.0035] for random forest and +0.0002 [+0.0000, +0.0010] for XGBoost. The tree gaps are above zero but too small to matter.

Holding out a day is very different. With Tuesday held out, PR-AUC is 0.08 for logistic regression, 0.70 for random forest (mean of 5 seeds, range 0.52 to 0.80) and 0.24 for XGBoost. Every attack label except port scans occurs on one day only, so this tests unseen attacks, not the same attacks later. All numbers are in [intervals.md](../results/intervals.md).

With shuffled labels, the tree models average 0.084 to 0.092 PR-AUC against a chance level of 0.080. Logistic regression swings widely by seed (mean PR-AUC 0.13 over 50 seeds) while its mean ROC-AUC stays at 0.50 to 0.52.

### Evasion

![Evasion rates](../results/evasion.png)

Share of **detected** test attack flows that stop raising an alert at epsilon 0.5:

| Model | Every feature | Zaro's list | My table | Padding and delay, largest budget |
|---|---|---|---|---|
| logreg | 99.6% | 81.8% | 86.1% | 91.4% |
| random forest | 24.2% | 0.8% | 2.1% | 0.2% |
| XGBoost | 81.7% | 6.8% | 26.6% | 12.5% |

Intervals and smaller budgets are in [attack.md](../results/attack.md).

The gap between my table and Zaro's on XGBoost comes mostly from the initial TCP window size, which mine lets the sender set. Adding only that feature to Zaro's list raises evasion from 6.8% to 23.4%; removing it from mine drops evasion to 8.2% ([ablation.md](../results/ablation.md)).

#### Stronger attacks

I added these after seeing the SimBA results. Share of detected test attack flows evaded at epsilon 0.5, by SimBA and then by any of the three attacks:

| Model | Every feature: SimBA → all three | Zaro's list | My table |
|---|---|---|---|
| logreg | 99.6% → 99.6% | 81.8% → 81.8% | 86.1% → 86.1% |
| random forest | 24.2% → 55.3% | 0.8% → 4.2% | 2.1% → 5.1% |
| XGBoost | 81.7% → 87.8% | 6.8% → 9.6% | 26.6% → 36.3% |

SimBA understated how often random forest can be evaded: with every feature free the rate more than doubles. It also understated XGBoost under my table. The ranking of the feature sets is unchanged, and random forest under either constrained set stays near 5%. The gain comes from the random search. It uses more queries than SimBA, and I did not separate that from its other differences. Intervals and smaller budgets are in [stronger.md](../results/stronger.md).

### Defense

![Defense](../results/defense.png)

Clean test traffic showed no measurable drop in PR-AUC or recall against the undefended models. The logistic regression false positive rate rose by 0.0012 [0.0001, 0.0023].

Adding attack rows can change a model by itself, so a control adds the same training flows again **unchanged**. I added this control after seeing the first results. Only the difference between "defended" and "copies only" can be credited to the evasive changes.

Share of sampled test attack flows **still alerted**. The sample takes up to 300 flows per attack label, so rare attacks count for more than in the clean recall figure. This is why logistic regression starts near 77% here although its recall on all test traffic is 96%.

| Model | Attacker | Undefended | Copies only | Defended |
|---|---|---|---|---|
| XGBoost | my table, epsilon 0.5 | 73.1% | 73.9% | 95.1% |
| XGBoost | padding and delay | 87.3% | 95.2% | 99.8% |
| XGBoost | every feature, epsilon 0.5 | 18.1% | 15.8% | 23.7% |
| XGBoost | every feature, epsilon 0.1 | 71.7% | 65.4% | 68.0% |
| random forest | every feature, epsilon 0.5 | 75.3% | 77.9% | 87.3% |
| random forest | my table, epsilon 0.5 | 97.7% | 98.1% | 99.3% |
| logreg | padding and delay | 6.6% | 4.6% | 74.6% |
| logreg | my table, epsilon 0.5 | 9.2% | 12.4% | 0.3% |
| logreg | every feature, epsilon 0.05 | 26.5% | 25.9% | 6.9% |

All rows with intervals are in [defense.md](../results/defense.md).

- **XGBoost against SimBA under my table:** the gain comes from the evasive changes. Unchanged copies did nothing at epsilon 0.5.
- **XGBoost against padding and delay:** more than half of the gain appears with unchanged copies, so only part of it (95.2% to 99.8%) is due to the evasive examples.
- **XGBoost against an attacker free to change everything:** mixed across budgets, and still evaded most of the time at epsilon 0.5.
- **Random forest** already resisted the constrained attacks. It gained against the attacker free to change everything at epsilon 0.5, beyond what unchanged copies gave.
- **Logistic regression:** the evasive examples stopped padding and delay from working, and also caused SimBA to evade more often at several budgets, including with the feature table used in training. Unchanged copies did neither. I did not test why.

### Second dataset: CSE-CIC-IDS2018

The full set has 63 million flows, so I used a 2.5% sample of each day, keeping attack types under 10,000 flows whole: 1.28 million flows after cleaning, 52,731 of them attacks. Models and settings are the same as for 2017; nothing was retuned. Some attacks ran on two days, so each such pair is held out together. Removing duplicates also thinned some attacks heavily, so the infiltration and web rows rest on few flows.

PR-AUC on held-out attacks:

| Held out | Attack share of test | Logistic regression | Random forest | XGBoost |
|---|---|---|---|---|
| nothing (time split) | 4.1% | 0.951 | 0.999 | 0.998 |
| SSH brute force | 1.8% | 0.180 | 0.858 | 0.398 |
| DoS | 7.3% | 0.086 | 0.984 | 0.970 |
| DDoS | 13.4% | 0.877 | 0.993 | 0.958 |
| web attacks | 0.12% | 0.005 | 0.195 | 0.071 |
| infiltration | 0.32% | 0.007 | 0.139 | 0.023 |
| botnet | 2.7% | 0.442 | 0.984 | 0.902 |

PR-AUC falls when attacks are rare, so rows are not comparable with each other. At the alert threshold, random forest catches 91% of held-out web attack flows and 37% of infiltration flows. XGBoost catches 19% of held-out DDoS-LOIC-HTTP flows although its DDoS PR-AUC is 0.96.

Share of detected attack flows evaded at epsilon 0.5 (any of the three query attacks), and by padding and delay:

| Model | Every feature | Zaro's list | My table | Padding and delay, largest budget |
|---|---|---|---|---|
| logreg | 99.8% | 99.6% | 99.8% | 99.6% |
| random forest | 63.4% | 0.8% | 1.3% | 0.1% |
| XGBoost | 85.6% | 35.2% | 58.2% | 2.5% |

SimBA alone reaches 18.0% on random forest with every feature free, against 63.4% with the stronger attacks, as on 2017. Under my table XGBoost is evaded more often than on 2017 (58.2% against 36.3%). Removing the initial window size from my table drops SimBA's rate against XGBoost from 48.6% to 29.2%.

| Model | Attacker | Undefended | Copies only | Defended |
|---|---|---|---|---|
| XGBoost | my table, epsilon 0.5 | 51.2% | 67.0% | 95.0% |
| XGBoost | every feature, epsilon 0.5 | 15.9% | 19.3% | 23.9% |
| random forest | every feature, epsilon 0.5 | 82.0% | 88.5% | 94.3% |
| logreg | padding and delay | 0.4% | 0.4% | 87.8% |
| logreg | my table, epsilon 0.05 | 58.5% | 59.9% | 15.1% |

The table is the share still alerted. Logistic regression again got worse under SimBA at small budgets after adversarial training, and this time it also lost clean PR-AUC (0.951 to 0.912; unchanged copies gave 0.914).

With shuffled labels the tree models score 0.041 to 0.077 PR-AUC against a chance level of 0.041. HopSkipJump's step search can loop forever; 5 of 56,520 runs did and were stopped, counting only their starting point. All tables are in [results/2018](../results/2018/).

## What this does not show

- **No model is shown to be robust.** A simple random search already beat SimBA by a wide margin on random forest. An attack built for trees, more queries, or an attacker who adapts to the defense may do better still.
- **The defense was not tested against the stronger attacks.** Its results are against SimBA and padding and delay only.
- **These are changes to flow features, not to packets.** I did not rebuild traffic, check that attacks still work after editing, or check how the server would react.
- **The packet attack is narrow.** It pads and delays evenly and adds no packets. Maximum flow inter-arrival time is approximated, and minimum, standard deviation, subflow, bulk, active and idle features are left unchanged.
- **The defense comparison is one round with one setting**, and the unchanged-copies control was added after the first results.
- **The test set was used more than once.** I planned to score it a single time, but it was scored again at each stage (baselines, controls, attacks, defense). Model settings and thresholds were picked on validation data only. The choice of later experiments was not blind to earlier test results: the feature ablation, the unchanged-copies control and the stronger attacks were all added after seeing them.
- **Both testbeds are lab networks, from 2017 and 2018.** Shortcuts in how their attacks were generated would not be caught by the shuffled-label control.
- **The 2018 shuffled-label control is not at chance everywhere.** Random forest on the time split averages 0.077 PR-AUC against a chance level of 0.041, almost double, with all 5 seeds above chance, and logistic regression averages 0.084 over 50 seeds ([table](../results/2018/shuffled_labels.md)). I have not explained either.
- **The 2018 results come from a sample**, with rare attacks over-represented.
- **DoS Hulk and destination port are excluded**, so results are not directly comparable with work that keeps them.
- **The match with Zaro is approximate.** Some settings are not stated in the preprint.

## Reproducing

Download the data as described in [data/README.md](../data/README.md) and run `./run_all.sh`. Decisions and rejected options are in [DECISIONS.md](../DECISIONS.md).

## References

These credit the data, methods and software used. Details were checked against each publisher, author or index record; for most, the full paper was not read.

- I. Sharafaldin, A. H. Lashkari and A. A. Ghorbani, "Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization", ICISSP 2018. The original [CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html) and [CSE-CIC-IDS2018](https://www.unb.ca/cic/datasets/ids-2018.html).
- G. Engelen, V. Rimmer and W. Joosen, ["Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study"](https://intrusion-detection.distrinet-research.be/WTMC2021), IEEE Security and Privacy Workshops 2021, pp. 7-12. Errors in the original 2017 data and in CICFlowMeter.
- L. Liu, G. Engelen, T. Lynar, D. Essam and W. Joosen, ["Error Prevalence in NIDS datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018"](https://intrusion-detection.distrinet-research.be/CNS2022/), IEEE CNS 2022, pp. 254-262. The improved releases of both datasets, used here.
- L. Breiman, ["Random Forests"](https://doi.org/10.1023/A:1010933404324), Machine Learning 45(1), 2001, pp. 5-32.
- T. Chen and C. Guestrin, ["XGBoost: A Scalable Tree Boosting System"](https://arxiv.org/abs/1603.02754), KDD 2016.
- F. Pedregosa et al., ["Scikit-learn: Machine Learning in Python"](https://jmlr.org/papers/v12/pedregosa11a.html), JMLR 12, 2011, pp. 2825-2830. Logistic regression, random forest and metrics.
- C. Guo, J. R. Gardner, Y. You, A. G. Wilson and K. Q. Weinberger, ["Simple Black-box Adversarial Attacks"](https://arxiv.org/abs/1905.07121), ICML 2019. SimBA.
- J. Chen, M. I. Jordan and M. J. Wainwright, ["HopSkipJumpAttack: A Query-Efficient Decision-Based Attack"](https://arxiv.org/abs/1904.02144), arXiv 1904.02144.
- M.-I. Nicolae et al., ["Adversarial Robustness Toolbox v1.0.0"](https://arxiv.org/abs/1807.01069), arXiv 1807.01069. The HopSkipJump implementation.
- I. J. Goodfellow, J. Shlens and C. Szegedy, ["Explaining and Harnessing Adversarial Examples"](https://arxiv.org/abs/1412.6572), arXiv 1412.6572. Adversarial training.
- A. Zaro, ["Adversarial Robustness Is Not Zero-Day Generalization: A Controlled Evaluation of Flow-Based Intrusion Detectors on Corrected CIC-IDS2017"](https://arxiv.org/abs/2611.00713), arXiv 2611.00713, preprint. Attack setup and one feature list.
- C. R. Harris et al., ["Array programming with NumPy"](https://doi.org/10.1038/s41586-020-2649-2), Nature 585, 2020, pp. 357-362.
- W. McKinney, ["Data structures for statistical computing in Python"](https://doi.org/10.25080/Majora-92bf1922-00a), Proc. 9th Python in Science Conference, 2010, pp. 56-61. pandas.
- J. D. Hunter, ["Matplotlib: A 2D Graphics Environment"](https://doi.org/10.1109/MCSE.2007.55), Computing in Science & Engineering 9(3), 2007, pp. 90-95.
- [Jupyter](https://jupyter.org), used for the data audit notebook.
