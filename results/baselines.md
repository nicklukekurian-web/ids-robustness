# Baselines

Made by `python src/baselines.py`, seed 0. Alert threshold set on validation at 1% false positive rate. Point estimates, no intervals yet.

| split | model | rows_scored | precision | recall | f1 | pr_auc | fpr | fpr_at_95%_detection | attack_share |
|---|---|---|---|---|---|---|---|---|---|
| random | logreg | 309528 | 0.8965 | 0.9795 | 0.9362 | 0.9884 | 0.0098 | 0.0010 | 0.0800 |
| random | random_forest | 309528 | 0.8998 | 1.0000 | 0.9473 | 1.0000 | 0.0097 | 0.0000 | 0.0800 |
| random | xgboost | 309528 | 0.8979 | 1.0000 | 0.9462 | 1.0000 | 0.0099 | 0.0000 | 0.0800 |
| time | logreg | 309551 | 0.8997 | 0.9557 | 0.9268 | 0.9759 | 0.0093 | 0.0045 | 0.0801 |
| time | random_forest | 309551 | 0.9444 | 0.9991 | 0.9710 | 0.9989 | 0.0051 | 0.0000 | 0.0801 |
| time | xgboost | 309551 | 0.8861 | 0.9996 | 0.9394 | 0.9998 | 0.0112 | 0.0000 | 0.0801 |
| held_out_friday | logreg | 345295 | 0.9761 | 0.9664 | 0.9712 | 0.9891 | 0.0093 | 0.0021 | 0.2822 |
| held_out_friday | random_forest | 345295 | 0.9844 | 0.9996 | 0.9919 | 0.9996 | 0.0062 | 0.0000 | 0.2822 |
| held_out_friday | xgboost | 345295 | 0.9665 | 0.9248 | 0.9452 | 0.9876 | 0.0126 | 0.0271 | 0.2822 |
| held_out_thursday | logreg | 258835 | 0.6207 | 0.7453 | 0.6774 | 0.6905 | 0.0113 | 1.0000 | 0.0242 |
| held_out_thursday | random_forest | 258835 | 0.7768 | 0.9486 | 0.8541 | 0.9074 | 0.0068 | 1.0000 | 0.0242 |
| held_out_thursday | xgboost | 258835 | 0.6918 | 0.9138 | 0.7874 | 0.9133 | 0.0101 | 0.0406 | 0.0242 |
| held_out_tuesday | logreg | 297029 | 0.0026 | 0.0014 | 0.0018 | 0.0761 | 0.0135 | 0.2308 | 0.0233 |
| held_out_tuesday | random_forest | 297029 | 0.5301 | 0.6038 | 0.5646 | 0.5153 | 0.0128 | 1.0000 | 0.0233 |
| held_out_tuesday | xgboost | 297029 | 0.2520 | 0.1561 | 0.1927 | 0.2412 | 0.0111 | 0.2017 | 0.0233 |
| held_out_wednesday | logreg | 295660 | 0.6818 | 0.3549 | 0.4668 | 0.3883 | 0.0077 | 1.0000 | 0.0446 |
| held_out_wednesday | random_forest | 295660 | 0.8436 | 0.9773 | 0.9055 | 0.9494 | 0.0085 | 0.0067 | 0.0446 |
| held_out_wednesday | xgboost | 295660 | 0.8149 | 0.7975 | 0.8061 | 0.8945 | 0.0085 | 0.0307 | 0.0446 |
