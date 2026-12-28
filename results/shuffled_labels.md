# Shuffled-label control

Made by `python src/controls.py`. Training labels shuffled, test labels real, first config of each model. A PR-AUC near the attack share and ROC-AUC near 0.5 means chance.

| split | model | seeds | pr_auc_mean | pr_auc_min | pr_auc_max | chance_pr_auc | roc_auc_mean | roc_auc_min | roc_auc_max | seeds_above_0.5 |
|---|---|---|---|---|---|---|---|---|---|---|
| random | logreg | 50 | 0.1332 | 0.0448 | 0.5246 | 0.0800 | 0.5013 | 0.1210 | 0.8725 | 28 |
| random | random_forest | 5 | 0.0837 | 0.0671 | 0.1116 | 0.0800 | 0.4629 | 0.3896 | 0.5503 | 2 |
| random | xgboost | 5 | 0.0852 | 0.0776 | 0.1010 | 0.0800 | 0.4937 | 0.4562 | 0.5289 | 2 |
| time | logreg | 50 | 0.1337 | 0.0457 | 0.4338 | 0.0801 | 0.5231 | 0.1127 | 0.8530 | 30 |
| time | random_forest | 5 | 0.0923 | 0.0806 | 0.1198 | 0.0801 | 0.5072 | 0.4508 | 0.6298 | 2 |
| time | xgboost | 5 | 0.0894 | 0.0806 | 0.0952 | 0.0801 | 0.5036 | 0.4758 | 0.5320 | 3 |
