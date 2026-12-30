# Which features weaken XGBoost?

Made by `python src/evasion.py --ablation`. SimBA on XGBoost, same flows, 3 seeds, 95% bootstrap intervals over one-minute blocks. The table frees 3 features that Zaro's list does not.

| features free | epsilon | evaded | minus Zaro list |
|---|---|---|---|
| Zaro list | 0.2 | 0.0302 [0.0122, 0.0526] | +0.0000 [+0.0000, +0.0000] |
| Zaro list | 0.5 | 0.2683 [0.2187, 0.3178] | +0.0000 [+0.0000, +0.0000] |
| Zaro list + Bwd Packets/s | 0.2 | 0.0352 [0.0129, 0.0622] | +0.0050 [+0.0000, +0.0117] |
| Zaro list + Bwd Packets/s | 0.5 | 0.2878 [0.2375, 0.3389] | +0.0195 [+0.0124, +0.0278] |
| Zaro list + Down/Up Ratio | 0.2 | 0.0364 [0.0137, 0.0648] | +0.0062 [+0.0005, +0.0138] |
| Zaro list + Down/Up Ratio | 0.5 | 0.2673 [0.2183, 0.3170] | -0.0009 [-0.0089, +0.0066] |
| Zaro list + FWD Init Win Bytes | 0.2 | 0.2026 [0.1378, 0.2717] | +0.1724 [+0.1147, +0.2361] |
| Zaro list + FWD Init Win Bytes | 0.5 | 0.4686 [0.3895, 0.5457] | +0.2003 [+0.1608, +0.2396] |
| this project's table | 0.2 | 0.2302 [0.1638, 0.3005] | +0.2000 [+0.1393, +0.2630] |
| this project's table | 0.5 | 0.4856 [0.4075, 0.5620] | +0.2173 [+0.1777, +0.2590] |
| table - Bwd Packets/s | 0.2 | 0.2181 [0.1512, 0.2876] | +0.1879 [+0.1283, +0.2522] |
| table - Bwd Packets/s | 0.5 | 0.4749 [0.3967, 0.5502] | +0.2066 [+0.1693, +0.2451] |
| table - Down/Up Ratio | 0.2 | 0.2302 [0.1635, 0.3012] | +0.2000 [+0.1380, +0.2626] |
| table - Down/Up Ratio | 0.5 | 0.4892 [0.4098, 0.5663] | +0.2209 [+0.1771, +0.2648] |
| table - FWD Init Win Bytes | 0.2 | 0.0376 [0.0142, 0.0667] | +0.0074 [+0.0012, +0.0156] |
| table - FWD Init Win Bytes | 0.5 | 0.2920 [0.2409, 0.3426] | +0.0237 [+0.0161, +0.0317] |
