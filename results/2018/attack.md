# Evasion

Made by `python src/evasion.py`. Share of detected test attack flows that stop raising an alert, at most 300 per attack label, mean of 3 seeds, with a 95% bootstrap interval over one-minute blocks. These are the attacks tried here; a stronger one may do better.

## SimBA

`epsilon` is the largest change per feature in standardised signed-log space.

| model | attacker | epsilon | evaded | seed_range |
|---|---|---|---|---|
| logreg | all features free | 0.05 | 0.5932 [0.5017, 0.6812] | 0.5880 to 0.5996 |
| logreg | all features free | 0.1 | 0.8485 [0.7531, 0.9354] | 0.8468 to 0.8509 |
| logreg | all features free | 0.2 | 0.8541 [0.7602, 0.9396] | 0.8524 to 0.8564 |
| logreg | all features free | 0.5 | 0.8728 [0.7821, 0.9517] | 0.8711 to 0.8736 |
| logreg | Zaro list | 0.05 | 0.3343 [0.2406, 0.4286] | 0.3327 to 0.3377 |
| logreg | Zaro list | 0.1 | 0.6749 [0.5781, 0.7753] | 0.6744 to 0.6759 |
| logreg | Zaro list | 0.2 | 0.8495 [0.7549, 0.9349] | 0.8473 to 0.8509 |
| logreg | Zaro list | 0.5 | 0.8704 [0.7796, 0.9499] | 0.8686 to 0.8716 |
| logreg | this project's table | 0.05 | 0.3453 [0.2501, 0.4383] | 0.3428 to 0.3488 |
| logreg | this project's table | 0.1 | 0.7486 [0.6604, 0.8353] | 0.7442 to 0.7543 |
| logreg | this project's table | 0.2 | 0.8514 [0.7567, 0.9372] | 0.8498 to 0.8534 |
| logreg | this project's table | 0.5 | 0.8728 [0.7821, 0.9517] | 0.8711 to 0.8736 |
| random_forest | all features free | 0.05 | 0.0050 [0.0006, 0.0119] | 0.0042 to 0.0060 |
| random_forest | all features free | 0.1 | 0.0096 [0.0043, 0.0164] | 0.0065 to 0.0158 |
| random_forest | all features free | 0.2 | 0.0699 [0.0517, 0.0888] | 0.0354 to 0.1367 |
| random_forest | all features free | 0.5 | 0.1795 [0.1403, 0.2184] | 0.0861 to 0.2538 |
| random_forest | Zaro list | 0.05 | 0.0009 [0.0001, 0.0024] | 0.0000 to 0.0019 |
| random_forest | Zaro list | 0.1 | 0.0011 [0.0002, 0.0025] | 0.0000 to 0.0023 |
| random_forest | Zaro list | 0.2 | 0.0009 [0.0001, 0.0023] | 0.0000 to 0.0019 |
| random_forest | Zaro list | 0.5 | 0.0012 [0.0003, 0.0027] | 0.0005 to 0.0019 |
| random_forest | this project's table | 0.05 | 0.0011 [0.0002, 0.0025] | 0.0000 to 0.0023 |
| random_forest | this project's table | 0.1 | 0.0009 [0.0001, 0.0023] | 0.0000 to 0.0019 |
| random_forest | this project's table | 0.2 | 0.0016 [0.0003, 0.0034] | 0.0005 to 0.0033 |
| random_forest | this project's table | 0.5 | 0.0047 [0.0014, 0.0094] | 0.0023 to 0.0060 |
| xgboost | all features free | 0.05 | 0.2007 [0.1454, 0.2617] | 0.1933 to 0.2068 |
| xgboost | all features free | 0.1 | 0.6140 [0.5368, 0.6888] | 0.6069 to 0.6222 |
| xgboost | all features free | 0.2 | 0.7673 [0.6840, 0.8474] | 0.7663 to 0.7691 |
| xgboost | all features free | 0.5 | 0.8417 [0.7594, 0.9181] | 0.8388 to 0.8439 |
| xgboost | Zaro list | 0.05 | 0.0050 [0.0020, 0.0086] | 0.0046 to 0.0051 |
| xgboost | Zaro list | 0.1 | 0.0108 [0.0046, 0.0191] | 0.0102 to 0.0112 |
| xgboost | Zaro list | 0.2 | 0.0302 [0.0122, 0.0526] | 0.0297 to 0.0307 |
| xgboost | Zaro list | 0.5 | 0.2683 [0.2187, 0.3178] | 0.2435 to 0.2946 |
| xgboost | this project's table | 0.05 | 0.0076 [0.0033, 0.0136] | 0.0070 to 0.0079 |
| xgboost | this project's table | 0.1 | 0.0257 [0.0132, 0.0404] | 0.0251 to 0.0265 |
| xgboost | this project's table | 0.2 | 0.2302 [0.1638, 0.3005] | 0.2184 to 0.2388 |
| xgboost | this project's table | 0.5 | 0.4856 [0.4075, 0.5620] | 0.4586 to 0.5019 |

## Padding and delay

Dependent features are recalculated (see `src/attacks.py`). Only forward traffic changes.

| model | max_padding_bytes | max_delay_ms | evaded | seed_range |
|---|---|---|---|---|
| logreg | 0 | 0 | 0.0000 [0.0000, 0.0000] | 0.0000 to 0.0000 |
| logreg | 0 | 100 | 0.0010 [0.0000, 0.0026] | 0.0010 to 0.0010 |
| logreg | 0 | 1000 | 0.0010 [0.0000, 0.0026] | 0.0010 to 0.0010 |
| logreg | 32 | 0 | 0.1916 [0.1342, 0.2557] | 0.1896 to 0.1946 |
| logreg | 32 | 100 | 0.1916 [0.1342, 0.2557] | 0.1896 to 0.1946 |
| logreg | 32 | 1000 | 0.1916 [0.1342, 0.2557] | 0.1896 to 0.1946 |
| logreg | 1024 | 0 | 0.9961 [0.9929, 0.9987] | 0.9944 to 0.9975 |
| logreg | 1024 | 100 | 0.9961 [0.9929, 0.9987] | 0.9944 to 0.9975 |
| logreg | 1024 | 1000 | 0.9961 [0.9929, 0.9987] | 0.9944 to 0.9975 |
| random_forest | 0 | 0 | 0.0000 [0.0000, 0.0000] | 0.0000 to 0.0000 |
| random_forest | 0 | 100 | 0.0002 [0.0000, 0.0006] | 0.0000 to 0.0005 |
| random_forest | 0 | 1000 | 0.0002 [0.0000, 0.0006] | 0.0000 to 0.0005 |
| random_forest | 32 | 0 | 0.0002 [0.0000, 0.0006] | 0.0000 to 0.0005 |
| random_forest | 32 | 100 | 0.0005 [0.0000, 0.0013] | 0.0005 to 0.0005 |
| random_forest | 32 | 1000 | 0.0005 [0.0000, 0.0013] | 0.0005 to 0.0005 |
| random_forest | 1024 | 0 | 0.0002 [0.0000, 0.0006] | 0.0000 to 0.0005 |
| random_forest | 1024 | 100 | 0.0005 [0.0000, 0.0013] | 0.0005 to 0.0005 |
| random_forest | 1024 | 1000 | 0.0011 [0.0000, 0.0026] | 0.0005 to 0.0023 |
| xgboost | 0 | 0 | 0.0000 [0.0000, 0.0000] | 0.0000 to 0.0000 |
| xgboost | 0 | 100 | 0.0130 [0.0014, 0.0311] | 0.0125 to 0.0135 |
| xgboost | 0 | 1000 | 0.0156 [0.0025, 0.0346] | 0.0144 to 0.0167 |
| xgboost | 32 | 0 | 0.0011 [0.0000, 0.0027] | 0.0009 to 0.0014 |
| xgboost | 32 | 100 | 0.0184 [0.0025, 0.0412] | 0.0177 to 0.0191 |
| xgboost | 32 | 1000 | 0.0218 [0.0051, 0.0448] | 0.0209 to 0.0228 |
| xgboost | 1024 | 0 | 0.0025 [0.0003, 0.0055] | 0.0023 to 0.0028 |
| xgboost | 1024 | 100 | 0.0217 [0.0054, 0.0444] | 0.0209 to 0.0223 |
| xgboost | 1024 | 1000 | 0.0251 [0.0082, 0.0476] | 0.0242 to 0.0260 |

## Flows attacked

| model | seed | test_attack_flows | detected | attacked |
|---|---|---|---|---|
| logreg | 0 | 10569 | 0.9464 | 1978 |
| random_forest | 0 | 10569 | 0.9998 | 2150 |
| xgboost | 0 | 10569 | 0.9953 | 2152 |
| logreg | 1 | 10569 | 0.9464 | 1978 |
| random_forest | 1 | 10569 | 0.9999 | 2151 |
| xgboost | 1 | 10569 | 0.9953 | 2152 |
| logreg | 2 | 10569 | 0.9464 | 1978 |
| random_forest | 2 | 10569 | 0.9997 | 2149 |
| xgboost | 2 | 10569 | 0.9953 | 2152 |
