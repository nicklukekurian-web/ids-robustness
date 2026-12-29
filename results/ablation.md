# Which features weaken XGBoost?

Made by `python src/evasion.py --ablation`. SimBA on XGBoost, same flows, 3 seeds, 95% bootstrap intervals over one-minute blocks. The table frees 3 features that Zaro's list does not.

| features free | epsilon | evaded | minus Zaro list |
|---|---|---|---|
| Zaro list | 0.2 | 0.0152 [0.0042, 0.0288] | +0.0000 [+0.0000, +0.0000] |
| Zaro list | 0.5 | 0.0679 [0.0123, 0.1555] | +0.0000 [+0.0000, +0.0000] |
| Zaro list + Bwd Packets/s | 0.2 | 0.0155 [0.0043, 0.0292] | +0.0003 [+0.0000, +0.0007] |
| Zaro list + Bwd Packets/s | 0.5 | 0.0694 [0.0171, 0.1494] | +0.0015 [-0.0059, +0.0073] |
| Zaro list + Down/Up Ratio | 0.2 | 0.0164 [0.0043, 0.0319] | +0.0012 [+0.0000, +0.0033] |
| Zaro list + Down/Up Ratio | 0.5 | 0.0735 [0.0194, 0.1594] | +0.0057 [+0.0002, +0.0123] |
| Zaro list + FWD Init Win Bytes | 0.2 | 0.0353 [0.0171, 0.0553] | +0.0201 [+0.0084, +0.0326] |
| Zaro list + FWD Init Win Bytes | 0.5 | 0.2335 [0.1472, 0.3331] | +0.1656 [+0.1060, +0.2410] |
| this project's table | 0.2 | 0.0372 [0.0180, 0.0579] | +0.0219 [+0.0094, +0.0353] |
| this project's table | 0.5 | 0.2663 [0.1767, 0.3666] | +0.1984 [+0.1335, +0.2766] |
| table - Bwd Packets/s | 0.2 | 0.0357 [0.0171, 0.0564] | +0.0205 [+0.0087, +0.0332] |
| table - Bwd Packets/s | 0.5 | 0.2390 [0.1511, 0.3403] | +0.1712 [+0.1108, +0.2484] |
| table - Down/Up Ratio | 0.2 | 0.0360 [0.0174, 0.0564] | +0.0208 [+0.0090, +0.0336] |
| table - Down/Up Ratio | 0.5 | 0.2559 [0.1654, 0.3582] | +0.1881 [+0.1242, +0.2670] |
| table - FWD Init Win Bytes | 0.2 | 0.0165 [0.0043, 0.0321] | +0.0013 [+0.0000, +0.0035] |
| table - FWD Init Win Bytes | 0.5 | 0.0822 [0.0256, 0.1726] | +0.0143 [+0.0088, +0.0210] |
