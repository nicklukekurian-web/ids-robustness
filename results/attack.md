# Evasion

Made by `python src/evasion.py`. Share of detected test attack flows that stop raising an alert, at most 300 per attack label, mean of 3 seeds, with a 95% bootstrap interval over one-minute blocks. These are the attacks tried here; a stronger one may do better.

## SimBA

`epsilon` is the largest change per feature in standardised signed-log space.

| model | attacker | epsilon | evaded | seed_range |
|---|---|---|---|---|
| logreg | all features free | 0.05 | 0.6328 [0.5454, 0.7307] | 0.6275 to 0.6371 |
| logreg | all features free | 0.1 | 0.7047 [0.6119, 0.7970] | 0.7030 to 0.7066 |
| logreg | all features free | 0.2 | 0.8334 [0.7560, 0.9008] | 0.8302 to 0.8394 |
| logreg | all features free | 0.5 | 0.9957 [0.9919, 0.9983] | 0.9927 to 0.9973 |
| logreg | Zaro list | 0.05 | 0.6174 [0.5249, 0.7214] | 0.6137 to 0.6206 |
| logreg | Zaro list | 0.1 | 0.7008 [0.6078, 0.7946] | 0.6984 to 0.7034 |
| logreg | Zaro list | 0.2 | 0.7872 [0.6862, 0.8692] | 0.7840 to 0.7931 |
| logreg | Zaro list | 0.5 | 0.8177 [0.7156, 0.9046] | 0.8146 to 0.8233 |
| logreg | this project's table | 0.05 | 0.6182 [0.5260, 0.7218] | 0.6146 to 0.6215 |
| logreg | this project's table | 0.1 | 0.7043 [0.6115, 0.7966] | 0.7025 to 0.7062 |
| logreg | this project's table | 0.2 | 0.7878 [0.6867, 0.8700] | 0.7844 to 0.7941 |
| logreg | this project's table | 0.5 | 0.8610 [0.7799, 0.9290] | 0.8577 to 0.8664 |
| random_forest | all features free | 0.05 | 0.0232 [0.0035, 0.0550] | 0.0074 to 0.0542 |
| random_forest | all features free | 0.1 | 0.0530 [0.0252, 0.0877] | 0.0217 to 0.1072 |
| random_forest | all features free | 0.2 | 0.1491 [0.0900, 0.2193] | 0.0851 to 0.1916 |
| random_forest | all features free | 0.5 | 0.2415 [0.1639, 0.3253] | 0.2187 to 0.2709 |
| random_forest | Zaro list | 0.05 | 0.0040 [0.0009, 0.0085] | 0.0031 to 0.0046 |
| random_forest | Zaro list | 0.1 | 0.0111 [0.0020, 0.0237] | 0.0050 to 0.0221 |
| random_forest | Zaro list | 0.2 | 0.0213 [0.0027, 0.0526] | 0.0058 to 0.0515 |
| random_forest | Zaro list | 0.5 | 0.0084 [0.0032, 0.0148] | 0.0054 to 0.0132 |
| random_forest | this project's table | 0.05 | 0.0053 [0.0016, 0.0105] | 0.0043 to 0.0062 |
| random_forest | this project's table | 0.1 | 0.0213 [0.0025, 0.0524] | 0.0062 to 0.0503 |
| random_forest | this project's table | 0.2 | 0.0227 [0.0030, 0.0554] | 0.0062 to 0.0534 |
| random_forest | this project's table | 0.5 | 0.0205 [0.0045, 0.0473] | 0.0050 to 0.0286 |
| xgboost | all features free | 0.05 | 0.1529 [0.0749, 0.2495] | 0.1471 to 0.1571 |
| xgboost | all features free | 0.1 | 0.2797 [0.1877, 0.3741] | 0.2732 to 0.2833 |
| xgboost | all features free | 0.2 | 0.5386 [0.4442, 0.6310] | 0.5205 to 0.5507 |
| xgboost | all features free | 0.5 | 0.8173 [0.7321, 0.8873] | 0.8108 to 0.8266 |
| xgboost | Zaro list | 0.05 | 0.0015 [0.0005, 0.0031] | 0.0012 to 0.0019 |
| xgboost | Zaro list | 0.1 | 0.0034 [0.0013, 0.0062] | 0.0031 to 0.0035 |
| xgboost | Zaro list | 0.2 | 0.0152 [0.0042, 0.0288] | 0.0147 to 0.0155 |
| xgboost | Zaro list | 0.5 | 0.0679 [0.0123, 0.1555] | 0.0627 to 0.0716 |
| xgboost | this project's table | 0.05 | 0.0025 [0.0009, 0.0048] | 0.0019 to 0.0027 |
| xgboost | this project's table | 0.1 | 0.0062 [0.0022, 0.0120] | 0.0058 to 0.0070 |
| xgboost | this project's table | 0.2 | 0.0372 [0.0180, 0.0579] | 0.0356 to 0.0383 |
| xgboost | this project's table | 0.5 | 0.2663 [0.1767, 0.3666] | 0.2608 to 0.2717 |

## Padding and delay

Dependent features are recalculated (see `src/attacks.py`). Only forward traffic changes.

| model | max_padding_bytes | max_delay_ms | evaded | seed_range |
|---|---|---|---|---|
| logreg | 0 | 0 | 0.0000 [0.0000, 0.0000] | 0.0000 to 0.0000 |
| logreg | 0 | 100 | 0.0191 [0.0047, 0.0380] | 0.0188 to 0.0192 |
| logreg | 0 | 1000 | 0.0966 [0.0525, 0.1478] | 0.0934 to 0.0984 |
| logreg | 32 | 0 | 0.0346 [0.0119, 0.0637] | 0.0325 to 0.0357 |
| logreg | 32 | 100 | 0.0772 [0.0391, 0.1209] | 0.0746 to 0.0792 |
| logreg | 32 | 1000 | 0.1152 [0.0680, 0.1664] | 0.1094 to 0.1185 |
| logreg | 1024 | 0 | 0.9111 [0.8604, 0.9675] | 0.9071 to 0.9153 |
| logreg | 1024 | 100 | 0.9127 [0.8625, 0.9689] | 0.9089 to 0.9172 |
| logreg | 1024 | 1000 | 0.9137 [0.8635, 0.9696] | 0.9098 to 0.9190 |
| random_forest | 0 | 0 | 0.0000 [0.0000, 0.0000] | 0.0000 to 0.0000 |
| random_forest | 0 | 100 | 0.0006 [0.0000, 0.0016] | 0.0000 to 0.0019 |
| random_forest | 0 | 1000 | 0.0009 [0.0000, 0.0021] | 0.0000 to 0.0023 |
| random_forest | 32 | 0 | 0.0001 [0.0000, 0.0005] | 0.0000 to 0.0004 |
| random_forest | 32 | 100 | 0.0014 [0.0006, 0.0027] | 0.0000 to 0.0027 |
| random_forest | 32 | 1000 | 0.0017 [0.0006, 0.0031] | 0.0000 to 0.0031 |
| random_forest | 1024 | 0 | 0.0003 [0.0000, 0.0007] | 0.0000 to 0.0008 |
| random_forest | 1024 | 100 | 0.0021 [0.0009, 0.0038] | 0.0008 to 0.0039 |
| random_forest | 1024 | 1000 | 0.0023 [0.0010, 0.0043] | 0.0008 to 0.0043 |
| xgboost | 0 | 0 | 0.0000 [0.0000, 0.0000] | 0.0000 to 0.0000 |
| xgboost | 0 | 100 | 0.0288 [0.0079, 0.0559] | 0.0283 to 0.0294 |
| xgboost | 0 | 1000 | 0.0306 [0.0088, 0.0586] | 0.0302 to 0.0313 |
| xgboost | 32 | 0 | 0.0000 [0.0000, 0.0000] | 0.0000 to 0.0000 |
| xgboost | 32 | 100 | 0.0491 [0.0152, 0.0920] | 0.0484 to 0.0499 |
| xgboost | 32 | 1000 | 0.0511 [0.0167, 0.0947] | 0.0503 to 0.0515 |
| xgboost | 1024 | 0 | 0.0005 [0.0000, 0.0016] | 0.0004 to 0.0008 |
| xgboost | 1024 | 100 | 0.1228 [0.0639, 0.1954] | 0.1180 to 0.1254 |
| xgboost | 1024 | 1000 | 0.1246 [0.0655, 0.1975] | 0.1207 to 0.1269 |

## Flows attacked

| model | seed | test_attack_flows | detected | attacked |
|---|---|---|---|---|
| logreg | 0 | 24782 | 0.9557 | 2185 |
| random_forest | 0 | 24782 | 0.9991 | 2584 |
| xgboost | 0 | 24782 | 0.9996 | 2584 |
| logreg | 1 | 24782 | 0.9557 | 2185 |
| random_forest | 1 | 24782 | 0.9998 | 2584 |
| xgboost | 1 | 24782 | 0.9996 | 2584 |
| logreg | 2 | 24782 | 0.9557 | 2185 |
| random_forest | 2 | 24782 | 0.9998 | 2584 |
| xgboost | 2 | 24782 | 0.9996 | 2584 |
