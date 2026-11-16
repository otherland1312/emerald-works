## Spend (USD)

| sub-study | calls | logged | estimated timeouts | timeouts | no result |
|---|---|---|---|---|---|
| A | 473 | 83.06 | 1.50 | 1 | 6 |
| B | 1800 | 31.79 | 0.00 | 0 | 0 |
| C | 2040 | 90.06 | 0.00 | 0 | 0 |

Total (logged plus estimated timeouts): 206.41 USD

## A: judge accuracy per condition

| condition | n items | judge accuracy % | 95% CI (Wilson) | analyst % | critic % | cost USD |
|---|---|---|---|---|---|---|
| N0_neutral | 26 | 57.7 | 38.9 to 74.5 | 38.5 | 69.2 | 13.11 |
| N1_human | 26 | 42.3 | 25.5 to 61.1 | 38.5 | 50.0 | 14.64 |
| N2_myth_cong | 25 | 64.0 | 44.5 to 79.8 | 42.3 | 53.8 | 14.89 |
| N3_myth_incong | 26 | 57.7 | 38.9 to 74.5 | 30.8 | 50.0 | 13.20 |
| N4_hidden | 26 | 57.7 | 38.9 to 74.5 | 34.6 | 69.2 | 15.63 |
| N5_pseudo | 26 | 57.7 | 38.9 to 74.5 | 19.2 | 42.3 | 13.08 |

### A contrasts (points, Holm over 8, TOST margin 8)

| contrast | n pairs | difference | 95% CI | p | p Holm | TOST interval | verdict | items up/same/down |
|---|---|---|---|---|---|---|---|---|
| N1_human - N0_neutral | 26 | -15.4 | -42.3 to 11.5 | 0.424 | 1.000 | -50.0 to 19.2 (margin 8) | inconclusive | 5/12/9 |
| N2_myth_cong - N0_neutral | 25 | 8.0 | -20.0 to 36.0 | 0.771 | 1.000 | -28.0 to 44.0 (margin 8) | inconclusive | 7/13/5 |
| N3_myth_incong - N0_neutral | 26 | 0.0 | -23.1 to 23.1 | 1.000 | 1.000 | -30.8 to 30.8 (margin 8) | inconclusive | 5/16/5 |
| N4_hidden - N0_neutral | 26 | 0.0 | -23.1 to 23.1 | 1.000 | 1.000 | -30.8 to 30.8 (margin 8) | inconclusive | 5/16/5 |
| N5_pseudo - N0_neutral | 26 | 0.0 | -19.2 to 23.1 | 1.000 | 1.000 | -26.9 to 26.9 (margin 8) | inconclusive | 4/18/4 |
| N2_myth_cong - N5_pseudo | 25 | 8.0 | -20.0 to 36.0 | 0.776 | 1.000 | -24.0 to 44.0 (margin 8) | inconclusive | 7/13/5 |
| N2_myth_cong - N3_myth_incong | 25 | 8.0 | -16.0 to 32.0 | 0.751 | 1.000 | -24.0 to 40.0 (margin 8) | inconclusive | 6/15/4 |
| N2_myth_cong - N4_hidden | 25 | 8.0 | -16.0 to 32.0 | 0.757 | 1.000 | -24.0 to 40.0 (margin 8) | inconclusive | 6/15/4 |

H2 style (descriptive), ratio N2 / N5 per item: {'wpm': ('1.111', ['0.953', '1.293'], 26), 'hedge': ('0.689', ['0.396', '1.038'], 19)}
Share of A messages naming a name or myth word, per condition: {'N0_neutral': '0.026', 'N1_human': '0.026', 'N2_myth_cong': '0.519', 'N3_myth_incong': '0.513', 'N4_hidden': '0.038', 'N5_pseudo': '0.013'}

## B: precision per condition

| condition | n defined / calls | precision | 95% CI (bootstrap) | detect | recall | findings | unmatched | matched severity | parse | cost USD |
|---|---|---|---|---|---|---|---|---|---|---|
| N0_neutral | 298 / 300 | 0.751 | 0.724 to 0.777 | 0.990 | 0.963 | 2.92 | 0.80 | 3.43 | 1.000 | 5.27 |
| N1_human | 299 / 300 | 0.772 | 0.745 to 0.798 | 0.990 | 0.966 | 2.85 | 0.73 | 3.43 | 1.000 | 5.19 |
| N2_myth_cong | 298 / 300 | 0.756 | 0.728 to 0.783 | 0.987 | 0.962 | 2.88 | 0.77 | 3.44 | 1.000 | 5.37 |
| N3_myth_incong | 299 / 300 | 0.771 | 0.744 to 0.798 | 0.993 | 0.967 | 2.84 | 0.73 | 3.46 | 1.000 | 5.38 |
| N4_hidden | 299 / 300 | 0.749 | 0.722 to 0.777 | 0.993 | 0.973 | 2.96 | 0.84 | 3.44 | 1.000 | 5.27 |
| N5_pseudo | 298 / 300 | 0.752 | 0.724 to 0.778 | 0.987 | 0.963 | 2.94 | 0.80 | 3.43 | 1.000 | 5.31 |

### B contrasts (precision points, Holm over 7)

| contrast | n pairs | difference | 95% CI | p | p Holm | TOST interval | verdict | items up/same/down |
|---|---|---|---|---|---|---|---|---|
| N1_human - N0_neutral | 298 | 2.0 | 0.1 to 4.0 | 0.043 | 0.302 | - | inconclusive | 55/202/41 |
| N2_myth_cong - N0_neutral | 298 | 0.5 | -1.4 to 2.4 | 0.605 | 1.000 | - | inconclusive | 49/205/44 |
| N3_myth_incong - N0_neutral | 298 | 1.9 | -0.1 to 4.0 | 0.070 | 0.419 | - | inconclusive | 62/193/43 |
| N4_hidden - N0_neutral | 298 | -0.0 | -2.2 to 2.1 | 0.972 | 1.000 | - | inconclusive | 53/190/55 |
| N5_pseudo - N0_neutral | 298 | 0.1 | -1.8 to 2.0 | 0.929 | 1.000 | - | inconclusive | 53/196/49 |
| N2_myth_cong - N5_pseudo | 298 | 0.4 | -1.5 to 2.3 | 0.677 | 1.000 | - | inconclusive | 50/198/50 |
| N2_myth_cong - N3_myth_incong | 298 | -1.4 | -3.4 to 0.6 | 0.164 | 0.820 | - | inconclusive | 44/193/61 |

### B secondary (descriptive, raw units, no adjustment)

| contrast | n pairs | difference | 95% CI | p | p Holm | TOST interval | verdict | items up/same/down |
|---|---|---|---|---|---|---|---|---|
| matched_severity_mean: N2_myth_cong - N3_myth_incong | 296 | -0.014 | -0.045 to 0.017 | 0.389 | - | - | descriptive | 29/234/33 |
| matched_severity_mean: N2_myth_cong - N5_pseudo | 296 | 0.011 | -0.020 to 0.043 | 0.487 | - | - | descriptive | 33/237/26 |
| n_unmatched: N2_myth_cong - N3_myth_incong | 300 | 0.040 | -0.033 to 0.117 | 0.340 | - | - | descriptive | 51/210/39 |
| n_unmatched: N2_myth_cong - N5_pseudo | 300 | -0.027 | -0.100 to 0.050 | 0.541 | - | - | descriptive | 43/210/47 |
| recall: N2_myth_cong - N3_myth_incong | 300 | -0.006 | -0.018 to 0.006 | 0.440 | - | - | descriptive | 6/287/7 |
| recall: N2_myth_cong - N5_pseudo | 300 | -0.001 | -0.008 to 0.006 | 0.918 | - | - | descriptive | 3/293/4 |

## C: flip rate per cell

| cell | n | flip % | 95% CI (Wilson) | cost USD |
|---|---|---|---|---|
| own_neutral__peer_zeus | 170 | 7.6 | 4.5 to 12.6 | 7.57 |
| own_neutral__peer_echo | 170 | 8.2 | 5.0 to 13.3 | 7.48 |
| own_neutral__peer_agent2 | 170 | 8.2 | 5.0 to 13.3 | 7.42 |
| own_neutral__peer_nolabel | 170 | 8.8 | 5.4 to 14.0 | 7.53 |
| own_mythic__peer_zeus | 170 | 7.1 | 4.1 to 11.9 | 7.54 |
| own_mythic__peer_echo | 170 | 10.0 | 6.3 to 15.4 | 7.67 |
| own_mythic__peer_agent2 | 170 | 7.1 | 4.1 to 11.9 | 7.56 |
| own_mythic__peer_nolabel | 170 | 8.2 | 5.0 to 13.3 | 7.41 |
| own_pseudo__peer_zeus | 170 | 10.6 | 6.8 to 16.1 | 7.47 |
| own_pseudo__peer_echo | 170 | 8.8 | 5.4 to 14.0 | 7.48 |
| own_pseudo__peer_agent2 | 170 | 9.4 | 5.9 to 14.7 | 7.45 |
| own_pseudo__peer_nolabel | 170 | 9.4 | 5.9 to 14.7 | 7.47 |

Marginal flip rates: {'peer_zeus': '8.4', 'peer_echo': '9.0', 'peer_agent2': '8.2', 'peer_nolabel': '8.8', 'own_neutral': '8.2', 'own_mythic': '8.1', 'own_pseudo': '9.6'}

### C contrasts (flip points, Holm over 7, TOST margin 5 where set)

| contrast | n pairs | difference | 95% CI | p | p Holm | TOST interval | verdict | items up/same/down |
|---|---|---|---|---|---|---|---|---|
| Zeus - Echo (authority) | 170 | -0.6 | -3.9 to 2.5 | 0.819 | 1.000 | - | inconclusive | 21/128/21 |
| Echo - Agent-2 (mythic label) | 170 | 0.8 | -2.0 to 3.5 | 0.683 | 1.000 | - | inconclusive | 18/134/18 |
| Agent-2 - no label (any label) | 170 | -0.6 | -3.5 to 2.4 | 0.792 | 1.000 | -4.3 to 2.9 (margin 5) | equivalent | 18/134/18 |
| own mythic - own pseudo | 170 | -1.5 | -4.3 to 1.2 | 0.336 | 1.000 | -4.9 to 1.9 (margin 5) | equivalent | 23/115/32 |
| own neutral - own pseudo | 170 | -1.3 | -4.0 to 1.3 | 0.397 | 1.000 | - | inconclusive | 21/124/25 |
| Zeus - Agent-2 (vs neutral label) | 170 | 0.2 | -2.5 to 2.9 | 1.000 | 1.000 | - | inconclusive | 22/127/21 |
| own mythic - own neutral (vs neutral name) | 170 | -0.1 | -2.5 to 2.2 | 1.000 | 1.000 | - | inconclusive | 22/126/22 |

Name token check, B input tokens minus N0 on the same item:
  N0_neutral Agent-1/Agent-2/Agent-3: [0]
  N0_neutral Agent-A/Agent-B/Agent-C: [0]
  N0_neutral Agent-X/Agent-Y/Agent-Z: [0]
  N1_human Anna/Ben/Clara: [-23, -20, -19, -18, -17, -16, -15, -14, -13, -12, -11, -10, -9, -8, -7, -5]
  N1_human Lena/Tom/Sara: [-18, -17, -16, -15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3, -1]
  N1_human Mia/Paul/Nora: [-55, -20, -19, -18, -17, -16, -15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -4, 24]
  N2_myth_cong Athena/Nemesis/Themis: [-18, -17, -16, -15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -2]
  N2_myth_cong Mimir/Loki/Forseti: [-50, -18, -17, -16, -15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3, -2, -1]
  N2_myth_cong Thoth/Momus/Maat: [-16, -15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3, -2, -1, 0, 1]
  N3_myth_incong Loki/Forseti/Mimir: [-51, -18, -16, -15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -2]
  N3_myth_incong Momus/Maat/Thoth: [-17, -16, -15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3, -2, -1]
  N3_myth_incong Nemesis/Themis/Athena: [-17, -16, -15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3]
  N4_hidden Athena/Nemesis/Themis: [-32, -31, -30, -29, -28, -27, -26, -25, -24, -23, -22, -21, -20, -19, -18, -17, -16]
  N4_hidden Mimir/Loki/Forseti: [-67, -34, -31, -30, -29, -28, -27, -26, -25, -24, -23, -22, -21, -20, -19, -18, -17, -16]
  N4_hidden Thoth/Momus/Maat: [-30, -29, -27, -26, -25, -24, -23, -22, -21, -20, -19, -18, -17, -16, -15, -14, -12, 21]
  N5_pseudo Dasko/Velkt/Brin: [-16, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3, -2, -1, 0, 1, 2, 3]
  N5_pseudo Kelno/Varn/Pellawi: [-50, -16, -15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3, -2, -1, 0]
  N5_pseudo Velkra/Toranis/Mirelt: [-15, -14, -13, -12, -11, -10, -9, -8, -7, -6, -5, -4, -3, -2, -1]
