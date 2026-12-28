# Recall per attack label

Made by `python src/baselines.py`, seed 0. Alert threshold set on validation at 1% false positive rate. Point estimates, no intervals yet.

| split | model | label | test_flows | recall |
|---|---|---|---|---|
| random | logreg | Botnet | 139 | 0.0432 |
| random | logreg | DDoS | 18988 | 0.9991 |
| random | logreg | DoS GoldenEye | 1556 | 0.9377 |
| random | logreg | DoS Slowhttptest | 360 | 0.8806 |
| random | logreg | DoS Slowloris | 743 | 0.9798 |
| random | logreg | FTP-Patator | 789 | 1.0000 |
| random | logreg | Heartbleed | 3 | 0.0000 |
| random | logreg | Infiltration | 10 | 0.4000 |
| random | logreg | Infiltration - Portscan | 1264 | 0.8750 |
| random | logreg | Portscan | 321 | 0.9065 |
| random | logreg | SSH-Patator | 564 | 0.9982 |
| random | logreg | Web Attack - Brute Force | 19 | 0.9474 |
| random | logreg | Web Attack - SQL Injection | 2 | 0.0000 |
| random | logreg | Web Attack - XSS | 7 | 1.0000 |
| random | random_forest | Botnet | 139 | 1.0000 |
| random | random_forest | DDoS | 18988 | 1.0000 |
| random | random_forest | DoS GoldenEye | 1556 | 1.0000 |
| random | random_forest | DoS Slowhttptest | 360 | 1.0000 |
| random | random_forest | DoS Slowloris | 743 | 1.0000 |
| random | random_forest | FTP-Patator | 789 | 1.0000 |
| random | random_forest | Heartbleed | 3 | 1.0000 |
| random | random_forest | Infiltration | 10 | 0.9000 |
| random | random_forest | Infiltration - Portscan | 1264 | 1.0000 |
| random | random_forest | Portscan | 321 | 1.0000 |
| random | random_forest | SSH-Patator | 564 | 1.0000 |
| random | random_forest | Web Attack - Brute Force | 19 | 1.0000 |
| random | random_forest | Web Attack - SQL Injection | 2 | 1.0000 |
| random | random_forest | Web Attack - XSS | 7 | 1.0000 |
| random | xgboost | Botnet | 139 | 1.0000 |
| random | xgboost | DDoS | 18988 | 1.0000 |
| random | xgboost | DoS GoldenEye | 1556 | 1.0000 |
| random | xgboost | DoS Slowhttptest | 360 | 1.0000 |
| random | xgboost | DoS Slowloris | 743 | 1.0000 |
| random | xgboost | FTP-Patator | 789 | 1.0000 |
| random | xgboost | Heartbleed | 3 | 1.0000 |
| random | xgboost | Infiltration | 10 | 0.9000 |
| random | xgboost | Infiltration - Portscan | 1264 | 1.0000 |
| random | xgboost | Portscan | 321 | 1.0000 |
| random | xgboost | SSH-Patator | 564 | 1.0000 |
| random | xgboost | Web Attack - Brute Force | 19 | 1.0000 |
| random | xgboost | Web Attack - SQL Injection | 2 | 1.0000 |
| random | xgboost | Web Attack - XSS | 7 | 1.0000 |
| time | logreg | Botnet | 148 | 0.0405 |
| time | logreg | DDoS | 19030 | 0.9985 |
| time | logreg | DoS GoldenEye | 1515 | 0.9050 |
| time | logreg | DoS Slowhttptest | 349 | 0.4441 |
| time | logreg | DoS Slowloris | 773 | 0.7710 |
| time | logreg | FTP-Patator | 796 | 1.0000 |
| time | logreg | Heartbleed | 3 | 0.6667 |
| time | logreg | Infiltration | 8 | 0.0000 |
| time | logreg | Infiltration - Portscan | 1226 | 0.7765 |
| time | logreg | Portscan | 316 | 0.6361 |
| time | logreg | SSH-Patator | 593 | 0.9798 |
| time | logreg | Web Attack - Brute Force | 16 | 1.0000 |
| time | logreg | Web Attack - SQL Injection | 4 | 0.0000 |
| time | logreg | Web Attack - XSS | 5 | 1.0000 |
| time | random_forest | Botnet | 148 | 1.0000 |
| time | random_forest | DDoS | 19030 | 1.0000 |
| time | random_forest | DoS GoldenEye | 1515 | 1.0000 |
| time | random_forest | DoS Slowhttptest | 349 | 1.0000 |
| time | random_forest | DoS Slowloris | 773 | 0.9987 |
| time | random_forest | FTP-Patator | 796 | 1.0000 |
| time | random_forest | Heartbleed | 3 | 1.0000 |
| time | random_forest | Infiltration | 8 | 1.0000 |
| time | random_forest | Infiltration - Portscan | 1226 | 1.0000 |
| time | random_forest | Portscan | 316 | 0.9937 |
| time | random_forest | SSH-Patator | 593 | 0.9680 |
| time | random_forest | Web Attack - Brute Force | 16 | 1.0000 |
| time | random_forest | Web Attack - SQL Injection | 4 | 1.0000 |
| time | random_forest | Web Attack - XSS | 5 | 1.0000 |
| time | xgboost | Botnet | 148 | 1.0000 |
| time | xgboost | DDoS | 19030 | 1.0000 |
| time | xgboost | DoS GoldenEye | 1515 | 1.0000 |
| time | xgboost | DoS Slowhttptest | 349 | 1.0000 |
| time | xgboost | DoS Slowloris | 773 | 1.0000 |
| time | xgboost | FTP-Patator | 796 | 1.0000 |
| time | xgboost | Heartbleed | 3 | 1.0000 |
| time | xgboost | Infiltration | 8 | 1.0000 |
| time | xgboost | Infiltration - Portscan | 1226 | 1.0000 |
| time | xgboost | Portscan | 316 | 0.9715 |
| time | xgboost | SSH-Patator | 593 | 0.9983 |
| time | xgboost | Web Attack - Brute Force | 16 | 1.0000 |
| time | xgboost | Web Attack - SQL Injection | 4 | 1.0000 |
| time | xgboost | Web Attack - XSS | 5 | 1.0000 |
| held_out_friday | logreg | Botnet | 736 | 0.0000 |
| held_out_friday | logreg | DDoS | 95144 | 0.9847 |
| held_out_friday | logreg | Portscan | 1572 | 0.3130 |
| held_out_friday | random_forest | Botnet | 736 | 0.9592 |
| held_out_friday | random_forest | DDoS | 95144 | 1.0000 |
| held_out_friday | random_forest | Portscan | 1572 | 0.9917 |
| held_out_friday | xgboost | Botnet | 736 | 0.1236 |
| held_out_friday | xgboost | DDoS | 95144 | 0.9299 |
| held_out_friday | xgboost | Portscan | 1572 | 0.9898 |
| held_out_thursday | logreg | Infiltration | 36 | 0.0556 |
| held_out_thursday | logreg | Infiltration - Portscan | 6123 | 0.7619 |
| held_out_thursday | logreg | Web Attack - Brute Force | 73 | 0.0000 |
| held_out_thursday | logreg | Web Attack - SQL Injection | 13 | 0.0769 |
| held_out_thursday | logreg | Web Attack - XSS | 18 | 0.0000 |
| held_out_thursday | random_forest | Infiltration | 36 | 0.9167 |
| held_out_thursday | random_forest | Infiltration - Portscan | 6123 | 0.9487 |
| held_out_thursday | random_forest | Web Attack - Brute Force | 73 | 0.9863 |
| held_out_thursday | random_forest | Web Attack - SQL Injection | 13 | 0.7692 |
| held_out_thursday | random_forest | Web Attack - XSS | 18 | 0.9444 |
| held_out_thursday | xgboost | Infiltration | 36 | 0.5278 |
| held_out_thursday | xgboost | Infiltration - Portscan | 6123 | 0.9146 |
| held_out_thursday | xgboost | Web Attack - Brute Force | 73 | 1.0000 |
| held_out_thursday | xgboost | Web Attack - SQL Injection | 13 | 1.0000 |
| held_out_thursday | xgboost | Web Attack - XSS | 18 | 1.0000 |
| held_out_tuesday | logreg | FTP-Patator | 3972 | 0.0025 |
| held_out_tuesday | logreg | SSH-Patator | 2961 | 0.0000 |
| held_out_tuesday | random_forest | FTP-Patator | 3972 | 1.0000 |
| held_out_tuesday | random_forest | SSH-Patator | 2961 | 0.0723 |
| held_out_tuesday | xgboost | FTP-Patator | 3972 | 0.2724 |
| held_out_tuesday | xgboost | SSH-Patator | 2961 | 0.0000 |
| held_out_wednesday | logreg | DoS GoldenEye | 7567 | 0.6156 |
| held_out_wednesday | logreg | DoS Slowhttptest | 1740 | 0.0000 |
| held_out_wednesday | logreg | DoS Slowloris | 3859 | 0.0041 |
| held_out_wednesday | logreg | Heartbleed | 11 | 0.1818 |
| held_out_wednesday | random_forest | DoS GoldenEye | 7567 | 0.9756 |
| held_out_wednesday | random_forest | DoS Slowhttptest | 1740 | 0.9862 |
| held_out_wednesday | random_forest | DoS Slowloris | 3859 | 0.9767 |
| held_out_wednesday | random_forest | Heartbleed | 11 | 1.0000 |
| held_out_wednesday | xgboost | DoS GoldenEye | 7567 | 0.9129 |
| held_out_wednesday | xgboost | DoS Slowhttptest | 1740 | 0.5724 |
| held_out_wednesday | xgboost | DoS Slowloris | 3859 | 0.6719 |
| held_out_wednesday | xgboost | Heartbleed | 11 | 1.0000 |
