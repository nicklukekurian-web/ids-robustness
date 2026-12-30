# Shuffled-label control

Made by `python src/controls.py`. Training labels shuffled, test labels real, first config of each model. A PR-AUC near the attack share and ROC-AUC near 0.5 means chance.

| split | model | seeds | pr_auc_mean | pr_auc_min | pr_auc_max | chance_pr_auc | roc_auc_mean | roc_auc_min | roc_auc_max | seeds_above_0.5 |
|---|---|---|---|---|---|---|---|---|---|---|
| random | logreg | 50 | 0.0863 | 0.0251 | 0.2895 | 0.0411 | 0.4873 | 0.1908 | 0.7946 | 23 |
| random | random_forest | 5 | 0.0450 | 0.0432 | 0.0474 | 0.0411 | 0.4766 | 0.3926 | 0.5297 | 1 |
| random | xgboost | 5 | 0.0414 | 0.0398 | 0.0423 | 0.0411 | 0.4941 | 0.4659 | 0.5224 | 2 |
| time | logreg | 50 | 0.0844 | 0.0289 | 0.2844 | 0.0412 | 0.5286 | 0.2166 | 0.8370 | 30 |
| time | random_forest | 5 | 0.0768 | 0.0649 | 0.0924 | 0.0412 | 0.5313 | 0.4620 | 0.5939 | 3 |
| time | xgboost | 5 | 0.0433 | 0.0350 | 0.0541 | 0.0412 | 0.4953 | 0.4326 | 0.5892 | 2 |
