# Decisions

| Date | Picked | Why | Rejected |
|---|---|---|---|
| 2026-12-28 | 2022 improved CIC-IDS2017 | Fixes documented flow and label errors | Original (UNB); 2021 correction, which is superseded |
| 2026-12-28 | Time-block split as headline, day-held-out as secondary | Headline measures known attacks in new traffic | Random split (leaks); day-held-out as headline |
| 2026-12-28 | HopSkipJump free vs masked, plus padding/delay attack | Isolates mutability, then tests a realistic attacker | Mask only; edit-based only |
| 2026-12-28 | Audit notebook, later steps as scripts | Fresh clone runs top to bottom | Notebooks throughout |
| 2026-12-28 | Python 3.12 | System Python is 3.14, newer than some libraries may support (not tested) | System Python |
| 2026-12-28 | Drop id, Flow ID, both IPs, source port, timestamp, Attempted Category | Identify the flow or give away the label | Keeping them |
| 2026-12-28 | Drop destination port | Nearly every attack label except port scans sits on a single port | Keeping it |
| 2026-12-28 | Drop "Attempted" flows, 11,979 rows | Authors say not a separate label; neither clean benign nor successful attack | Relabel as benign |
| 2026-12-28 | Drop DoS Hulk, 158,468 rows | Authors advise against using it as malicious: the attack was misimplemented | Keep as attack; relabel as benign |
| 2026-12-28 | Drop 5 rows with infinite rates | Too few to matter | Imputing |
| 2026-12-28 | Drop Fwd and Bwd Header Length | Negative values in 593 rows | Dropping the rows, which include 3 of 11 Heartbleed flows |
| 2026-12-28 | Drop feature vectors seen as both benign and attack, 2,678 rows | No model can get them right | Keeping one side |
| 2026-12-28 | Keep the earliest of each duplicate feature vector, 379,207 rows removed | Same flow must not be on both sides of a split | Deduplicating after the split |
| 2026-12-28 | Split 60/20/20 by time inside each (day, label); purge flows running across a boundary | Each part is later traffic than the one before, with every label present | Random blocks; fixed-width gap |
| 2026-12-28 | Alert threshold at 1% false positive rate, set on validation | Same operating point for every model and for the attack later | A 0.5 cutoff; maximizing F1 |
| 2026-12-28 | Small config grid per model, chosen by validation PR-AUC | Test set stays out of tuning | Larger search |
| 2026-12-28 | No class weighting or resampling | Threshold is set from the false positive rate | Weighting; oversampling |
| 2026-12-28 | Report FPR at 95% detection from the scored set's own curve | A validation threshold does not hold 95% detection on a held-out day | Validation threshold under that column name |
| 2026-12-28 | Bootstrap one-minute capture blocks, resampled within each day, 1,000 times | Flows in the same minute are correlated | Resampling single flows |
| 2026-12-28 | 5 seeds; logistic regression and XGBoost run once on fixed splits | They have no randomness there | Adding subsampling just to create variation |
| 2026-12-28 | Shuffle training labels only, first config, random and time splits | Tests whether real test labels can be predicted without real training labels | Shuffling test labels too |
| 2026-12-28 | 50 control seeds for logistic regression, added after 5 gave a wide spread | Needed to tell a leak from luck | Reporting 5 seeds only |
| 2026-12-28 | SimBA for free, Zaro-list and own-table attackers (replaces HopSkipJump) | Reproduces the paper's method; all three share one budget axis | HopSkipJump free vs masked |
| 2026-12-28 | Reproduce Zaro (arXiv 2611.00713) under the time split | Same corrected data and models; query-only attack | Apruzzese (survey, no attack); Vitorino (body not read) |
| 2026-12-28 | Attack only detected test attack flows, at most 300 per label, 3 seeds | Measures evasion, not missed detections; keeps big classes from dominating | All flows |
| 2026-12-28 | Own table lets the attacker set the initial window size; Zaro's list does not | A sender can set it | Treating it as fixed |
| 2026-12-28 | Packet attack pads and delays uniformly | Features can be recalculated from flow aggregates | Extra packets; per-packet edits |
| 2026-12-28 | Score random forest on one thread inside the attack | Parallel sums flipped ties in SimBA, so runs differed slightly | Rounding scores |
| 2026-12-28 | One round of adversarial training, static copies of training attack flows, settings fixed in advance | Simple, works for all three models, no tuning on test | Iterative retraining; tuning the mix on validation |
| 2026-12-28 | Craft defense examples under own table and random packet edits | Matches the attacker the project argues for | All-features examples |
| 2026-12-28 | Compare defense on share still alerted, same flows for both versions | Detected sets differ between models, so evasion among detected is not paired | Evasion rate among detected flows |
| 2026-12-28 | Add an unchanged-copies control, after seeing the first defense results | Extra attack rows alone can change a model | Crediting the whole change to adversarial examples |
| 2026-12-29 | Rename attack.py to evasion.py | Too close to attacks.py | Renaming attacks.py |
| 2026-12-29 | README shows PR-AUC per split only | The full table buried the held-out result | All metrics in README |
| 2026-12-29 | Add random search next to HopSkipJump, settings picked on validation | HopSkipJump was weaker than SimBA on trees on validation flows, so its failure would show little | HopSkipJump alone; L2 HopSkipJump |
| 2026-12-29 | Report any of the three attacks, on the same flows | A flow is evaded if the attacker finds one way through | Best single attack per row |
| 2026-12-29 | 2018: 2.5% of each day, attack types under 10,000 flows kept whole | 63 million flows do not fit in memory | Full set; uniform sample that nearly erases rare attacks |
| 2026-12-29 | 2018: hold out day pairs that share an attack | Holding out one day would leave the same attack in training | Single days, as for 2017 |
| 2026-12-29 | 2018: keep every 2017 setting | A second test of the same pipeline, not a second round of tuning | Retuning on 2018 |
| 2026-12-29 | Stop a HopSkipJump run after 2,000 one-flow queries in a row | ART's step search has no exit and hung the 2018 run | Time limit (not repeatable); dropping the flow |
