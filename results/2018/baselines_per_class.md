# Recall per attack label

Made by `python src/baselines.py`, seed 0. Alert threshold set on validation at 1% false positive rate. Point estimates, no intervals yet.

| split | model | label | test_flows | recall |
|---|---|---|---|---|
| random | logreg | Botnet Ares | 682 | 1.0000 |
| random | logreg | DDoS-HOIC | 5351 | 0.9998 |
| random | logreg | DDoS-LOIC-HTTP | 1437 | 1.0000 |
| random | logreg | DDoS-LOIC-UDP | 541 | 0.9945 |
| random | logreg | DoS GoldenEye | 121 | 0.9421 |
| random | logreg | DoS Slowloris | 1697 | 0.9918 |
| random | logreg | Infiltration - Communication Victim Attacker | 48 | 0.1458 |
| random | logreg | Infiltration - Dropbox Download | 15 | 0.1333 |
| random | logreg | Infiltration - NMAP Portscan | 123 | 0.1626 |
| random | logreg | SSH-BruteForce | 483 | 1.0000 |
| random | logreg | Web Attack - Brute Force | 26 | 1.0000 |
| random | logreg | Web Attack - SQL | 3 | 1.0000 |
| random | logreg | Web Attack - XSS | 19 | 0.8947 |
| random | random_forest | Botnet Ares | 682 | 1.0000 |
| random | random_forest | DDoS-HOIC | 5351 | 1.0000 |
| random | random_forest | DDoS-LOIC-HTTP | 1437 | 1.0000 |
| random | random_forest | DDoS-LOIC-UDP | 541 | 1.0000 |
| random | random_forest | DoS GoldenEye | 121 | 1.0000 |
| random | random_forest | DoS Slowloris | 1697 | 1.0000 |
| random | random_forest | Infiltration - Communication Victim Attacker | 48 | 1.0000 |
| random | random_forest | Infiltration - Dropbox Download | 15 | 0.6667 |
| random | random_forest | Infiltration - NMAP Portscan | 123 | 0.9919 |
| random | random_forest | SSH-BruteForce | 483 | 1.0000 |
| random | random_forest | Web Attack - Brute Force | 26 | 1.0000 |
| random | random_forest | Web Attack - SQL | 3 | 1.0000 |
| random | random_forest | Web Attack - XSS | 19 | 1.0000 |
| random | xgboost | Botnet Ares | 682 | 1.0000 |
| random | xgboost | DDoS-HOIC | 5351 | 1.0000 |
| random | xgboost | DDoS-LOIC-HTTP | 1437 | 1.0000 |
| random | xgboost | DDoS-LOIC-UDP | 541 | 1.0000 |
| random | xgboost | DoS GoldenEye | 121 | 1.0000 |
| random | xgboost | DoS Slowloris | 1697 | 1.0000 |
| random | xgboost | Infiltration - Communication Victim Attacker | 48 | 1.0000 |
| random | xgboost | Infiltration - Dropbox Download | 15 | 0.8667 |
| random | xgboost | Infiltration - NMAP Portscan | 123 | 1.0000 |
| random | xgboost | SSH-BruteForce | 483 | 1.0000 |
| random | xgboost | Web Attack - Brute Force | 26 | 1.0000 |
| random | xgboost | Web Attack - SQL | 3 | 1.0000 |
| random | xgboost | Web Attack - XSS | 19 | 1.0000 |
| time | logreg | Botnet Ares | 693 | 0.9928 |
| time | logreg | DDoS-HOIC | 5402 | 1.0000 |
| time | logreg | DDoS-LOIC-HTTP | 1452 | 1.0000 |
| time | logreg | DDoS-LOIC-UDP | 508 | 0.9114 |
| time | logreg | DoS GoldenEye | 110 | 0.9455 |
| time | logreg | DoS Slowloris | 1699 | 0.7981 |
| time | logreg | Infiltration - Communication Victim Attacker | 43 | 0.1395 |
| time | logreg | Infiltration - Dropbox Download | 19 | 0.0000 |
| time | logreg | Infiltration - NMAP Portscan | 116 | 0.0862 |
| time | logreg | SSH-BruteForce | 463 | 1.0000 |
| time | logreg | Web Attack - Brute Force | 29 | 0.9655 |
| time | logreg | Web Attack - SQL | 10 | 0.6000 |
| time | logreg | Web Attack - XSS | 25 | 0.9600 |
| time | random_forest | Botnet Ares | 693 | 1.0000 |
| time | random_forest | DDoS-HOIC | 5402 | 1.0000 |
| time | random_forest | DDoS-LOIC-HTTP | 1452 | 1.0000 |
| time | random_forest | DDoS-LOIC-UDP | 508 | 1.0000 |
| time | random_forest | DoS GoldenEye | 110 | 1.0000 |
| time | random_forest | DoS Slowloris | 1699 | 1.0000 |
| time | random_forest | Infiltration - Communication Victim Attacker | 43 | 1.0000 |
| time | random_forest | Infiltration - Dropbox Download | 19 | 0.8947 |
| time | random_forest | Infiltration - NMAP Portscan | 116 | 1.0000 |
| time | random_forest | SSH-BruteForce | 463 | 1.0000 |
| time | random_forest | Web Attack - Brute Force | 29 | 1.0000 |
| time | random_forest | Web Attack - SQL | 10 | 1.0000 |
| time | random_forest | Web Attack - XSS | 25 | 1.0000 |
| time | xgboost | Botnet Ares | 693 | 1.0000 |
| time | xgboost | DDoS-HOIC | 5402 | 1.0000 |
| time | xgboost | DDoS-LOIC-HTTP | 1452 | 1.0000 |
| time | xgboost | DDoS-LOIC-UDP | 508 | 1.0000 |
| time | xgboost | DoS GoldenEye | 110 | 1.0000 |
| time | xgboost | DoS Slowloris | 1699 | 0.9706 |
| time | xgboost | Infiltration - Communication Victim Attacker | 43 | 1.0000 |
| time | xgboost | Infiltration - Dropbox Download | 19 | 1.0000 |
| time | xgboost | Infiltration - NMAP Portscan | 116 | 1.0000 |
| time | xgboost | SSH-BruteForce | 463 | 1.0000 |
| time | xgboost | Web Attack - Brute Force | 29 | 1.0000 |
| time | xgboost | Web Attack - SQL | 10 | 1.0000 |
| time | xgboost | Web Attack - XSS | 25 | 1.0000 |
| held_out_ssh | logreg | SSH-BruteForce | 2311 | 0.0000 |
| held_out_ssh | random_forest | SSH-BruteForce | 2311 | 1.0000 |
| held_out_ssh | xgboost | SSH-BruteForce | 2311 | 0.4829 |
| held_out_dos | logreg | DoS GoldenEye | 546 | 0.8608 |
| held_out_dos | logreg | DoS Slowloris | 8490 | 0.0331 |
| held_out_dos | random_forest | DoS GoldenEye | 546 | 0.9872 |
| held_out_dos | random_forest | DoS Slowloris | 8490 | 0.9998 |
| held_out_dos | xgboost | DoS GoldenEye | 546 | 0.8681 |
| held_out_dos | xgboost | DoS Slowloris | 8490 | 0.9763 |
| held_out_ddos | logreg | DDoS-HOIC | 27006 | 1.0000 |
| held_out_ddos | logreg | DDoS-LOIC-HTTP | 7255 | 0.0000 |
| held_out_ddos | logreg | DDoS-LOIC-UDP | 2527 | 1.0000 |
| held_out_ddos | random_forest | DDoS-HOIC | 27006 | 1.0000 |
| held_out_ddos | random_forest | DDoS-LOIC-HTTP | 7255 | 1.0000 |
| held_out_ddos | random_forest | DDoS-LOIC-UDP | 2527 | 1.0000 |
| held_out_ddos | xgboost | DDoS-HOIC | 27006 | 1.0000 |
| held_out_ddos | xgboost | DDoS-LOIC-HTTP | 7255 | 0.1948 |
| held_out_ddos | xgboost | DDoS-LOIC-UDP | 2527 | 0.0317 |
| held_out_web | logreg | Web Attack - Brute Force | 131 | 0.0000 |
| held_out_web | logreg | Web Attack - SQL | 39 | 0.8974 |
| held_out_web | logreg | Web Attack - XSS | 113 | 0.0000 |
| held_out_web | random_forest | Web Attack - Brute Force | 131 | 1.0000 |
| held_out_web | random_forest | Web Attack - SQL | 39 | 0.9231 |
| held_out_web | random_forest | Web Attack - XSS | 113 | 1.0000 |
| held_out_web | xgboost | Web Attack - Brute Force | 131 | 0.0229 |
| held_out_web | xgboost | Web Attack - SQL | 39 | 0.8205 |
| held_out_web | xgboost | Web Attack - XSS | 113 | 0.9558 |
| held_out_infiltration | logreg | Infiltration - Communication Victim Attacker | 204 | 0.0000 |
| held_out_infiltration | logreg | Infiltration - Dropbox Download | 85 | 0.0353 |
| held_out_infiltration | logreg | Infiltration - NMAP Portscan | 564 | 0.0372 |
| held_out_infiltration | random_forest | Infiltration - Communication Victim Attacker | 204 | 0.4706 |
| held_out_infiltration | random_forest | Infiltration - Dropbox Download | 85 | 0.2353 |
| held_out_infiltration | random_forest | Infiltration - NMAP Portscan | 564 | 0.3085 |
| held_out_infiltration | xgboost | Infiltration - Communication Victim Attacker | 204 | 0.0098 |
| held_out_infiltration | xgboost | Infiltration - Dropbox Download | 85 | 0.0588 |
| held_out_infiltration | xgboost | Infiltration - NMAP Portscan | 564 | 0.1082 |
| held_out_botnet | logreg | Botnet Ares | 3460 | 0.0000 |
| held_out_botnet | random_forest | Botnet Ares | 3460 | 1.0000 |
| held_out_botnet | xgboost | Botnet Ares | 3460 | 1.0000 |
