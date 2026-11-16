# B22 interpretation (stage 6, exploratory)

Run interpreted: analysis r20261110133928-301f52, re-derivation r20261110135754-3c6a6d (447 of 512 matched, all_pass false; every miss is accounted for, see section 6). All results are exploratory. Nothing here is a confirmatory result.

Data: GBE risk and happiness task, Zenodo 4421847 v4 (Dryad 10.5061/dryad.prr4xgxkk), CC0 1.0, commercial use allowed. Exploration part only (28,386 ids). Under owner waiver record 180 (cited at analysis/main.py:92-101; the runner still has to confirm it is in the ledger), these stay [unverified] assumptions: what an id is (device, install or person), what timesPlayed and dayNumber mean, the first-play label, where the slider starts, and the rating-1 convention (rating 1 read as a pre-trial rating, T = 0).

Rating scale checked at stage 5: 0 to 100, r = 0.01 on the scaled axis, 101 distinct values. k = 0 is 0 by construction for H over P (gain_HP_k0) and for every frozen-reference contrast. Both scripts pass the plan's code check |value| < 1e-9 (all values below 3e-14). The re-derivation misses on these 10 checks come from tolerance 0 on float values. That is a wording defect in the plan, not a re-derivation failure.

## 1. Descriptive

- **H1 (prediction met).** For new held-out ids (n_ids_heldout 10,159; 111,749 ratings scored), the individual hierarchical model H beat its own prior predictive P by h1_gain_HP_mean 0.618 nats per rating (95% id-bootstrap CI 0.604 to 0.631), averaged over k = 1 to 11. The simultaneous band stays above 0 at every k (gain_HP_band_min_low 0.412), so falsification_trigger is 0. Per-id gains are spread out: 10th percentile -0.053, median 0.453, 90th percentile 1.481.
- **H1b (prediction met).** The gain rises with k: gain_HP_k1 0.437, gain_HP_k5 0.614, gain_HP_k11 0.740. The mean per-id slope is 0.0274 (CI 0.0252 to 0.0296). The kurtosis check failed (8.29 against a limit of 7), so the sign-flip fallback was used.
- **H3, H4 (predictions met).** Updating the individual intercept helps: upd_H0_mean 0.305 (CI 0.291 to 0.318). Updating the individual residual SD helps on top of that: h4_gain_H0sH0m_mean 0.082 (CI 0.078 to 0.086). H0 beats the last-rating baseline R1 by only 0.060 (CI 0.053 to 0.067), and that band goes below 0 at some k (min low -0.026).
- **H2 (plan expected a negligible contrast; the frozen rule gives code 2, inconclusive).** H over H_wg: h2_HHwg_mean 0.0886 (CI 0.0846 to 0.0927). The band is above +0.02 at every k from 6 to 11 (min low 0.080). The E condition fails: h2_E_band_min_low_k6to11 is -0.001, below +0.02. The permutation null came out positive (h2_HHwgperm_mean 0.063), although plan.md:180 expected it at or below 0. This expectation also failed in the synthetic data: under S0, which has no individual dynamics, the permuted k 6 to 11 gain is 0.117 and E low is -0.160. Under S1, E low is 0.143, and under S1g it is 0.014. So 77% of the real k 6 to 11 gain survives permutation (posthoc_h2_perm_share_k6to11 0.771). This share cannot be read as an artefact share. The label code is 0.
- **H5 (plan predicted a null; the result goes the other way, code 1).** H0sd over H0sd_w: mean 0.090 (CI 0.087 to 0.093). The gain sits late in the play: k5 0.044, k11 0.235. The S0d and S1d reachability rules allow code 1 to stand.
- **H6 (plan predicted calibration; partly met, code 0).** The PIT bound was missed by a small amount, and the coverage bounds were met. cov90_H 0.892 (CI 0.890 to 0.894) and cov50_H 0.521 (CI 0.518 to 0.525) are inside their bounds. pit_maxdev_H_ci_high is 0.0123 against a bound of 0.01. The model puts too little mass on the scale ends: end_mass_obs 0.069 against end_mass_pred_H 0.028. Without end ratings the interior is too wide: cov90 0.914, cov50 0.543.
- **H7 (prediction met at the planned width, but it depends on that width).** H_fix over N, k = 1 to 3: 0.178 (CI 0.171 to 0.185) with N's prior SD set to 3 times the between-id SD. At 1 times the SD the gain is 0.006, and at 10 times it is 0.745. Against N_map at 1 times it is -0.007.
- **Groups.** gain_HP_design12_mean 0.744 (CI 0.720 to 0.767) against design35 0.550 (CI 0.535 to 0.565); Cochran Q p_adj 2e-40. The time block (fit on design 3-5, score on design 1-2) gives 0.756. Age, reported only by code: the gain rises from code 1-2 (0.556) to code 6-7 (0.713). The same order appears inside each design family (design12: 0.654 to 0.866; design35: 0.505 to 0.619), but there is no within-design heterogeneity test. Location: no claim. loc1 is almost all design12 (1,749 of 1,751 ids), and the location differences mostly shrink within design. The n = 2 cell is not quoted.
- **Robustness of H1.** rb8 (second split) 0.620, rb9 (family-specific population models) 0.620, rb6 (zero-variance ids out) 0.585, rb7 (design 3-5 only) 0.551. Including the ids with no first play gives 0.623, and reading rating 1 as coming after trial 1 gives 0.604. Under the logit-normal likelihood (rb4) the gain is 1.021, and HHwg is 0.320 against 0.0886.

## 2. Mechanistic

- **H1 and H1b.** The simplest reading: each id has a stable level and spread of slider use, and as ratings accumulate the posterior learns it. H0 alone recovers about half of the H over P gain (0.305), and H0s adds a lot (0.478 over its prior). So most of the gain is a level and spread signal. "Individual baseline or response style" fits as well as "individual mood". H0 is only 0.060 above R1, and R1 copies the last rating, so much of the level signal is also in the most recent rating.
- **H5 code 1.** Three mechanisms are possible: (a) a stable individual drift slope; (b) within-play autocorrelation, where the slope fit to a short series tracks the recent level; (c) a response style, such as anchoring, a slider start rule, or end use. The tests cannot separate them. S0ar has AR(1) residuals and no spread in drift, and it also gives code 1 (E low 0.104 against 0.069 in the real data). Under both S0ar and S1d, U_H0sd_w falls from k5 to k11, as it does in the real data. The real permuted H5 mean is +0.012, while all synthetic scenarios are negative, so no scenario reproduces this feature. rho 0.5 overshoots the real lag-1 r (0.288 against 0.132). Causal verdict: premature.
- **H2 code 2.** H's advantage over H_wg is largely kept under within-id permutation. That fits a gain from fitting the individual's distribution (level, spread, end use) through the outcome weight and forgetting parameters, not from rating-trial coupling. The permutation null itself holds positive mass under S0, so E is a very conservative test, and the S1g scenario does not clear it either. The data do not allow a claim for or against individual outcome dynamics.
- **H6.** The Gaussian-on-bins likelihood with censoring at 0 and 1 underpredicts end ratings and spreads the interior too wide. Near-nominal coverage partly comes from these two errors offsetting each other.
- **H7.** H_fix over N mostly measures how wide N's prior is. At matched width (N_map at 1 times), full covariance gives about 0.
- **Design gap.** Design 1-2 ids score higher on H over P and on HHwg. This could come from an earlier cohort, a different app version, different slider behaviour, or a different population mix. Per README line 20 [V, per stage 5 critic], survey answers for early downloaders could be overwritten after updates, so age and location coding may also differ by design.

## 3. Integration

- The per-k results fit together: U_H0 is flat over k (0.277 to 0.300) while the H over P gain rises (0.437 to 0.740). So the rise with k comes from the parts beyond the intercept (spread, drift, weights). This fits the H5 late gain and the HHwg rise over k.
- Charter confounders checked for each group comparison:
  - Population or cohort differences: design family differs by period, app version and possibly survey coding. Not separable with this data.
  - Response style and slider use: the start-value mode is 50 with share 0.36, and only 9% of start values equal the previous rating. The start rule is undocumented [unverified]. This is untested for the H5 and H2 contrasts.
  - Task framing: the same task in all designs, but the trial and reward structure across designVersion was not checked here.
  - Likelihood choice: gain sizes are not model-free (rb4).
  - EM non-convergence: all six fits hit the 5,000 cap (H last change 9.9e-5 against tolerance 1e-6). The plan (plan.md:57) says 500, and main.py uses 5,000. This is a deviation, and the 500-cap run is the plan-literal comparison. For main-set contrasts the effect is cap sensitivity (HHwg 0.0895 at 500 against 0.0886 at 5,000). For rb6, rb7 and rb9 the cap is the most likely cause of the misses, but this was not tested. Neither cap meets the stop rule.
- H_wgm and pi_gs_mi depend on the cap and did not converge at either cap. HHwgm minus HHwg is 0.015 at cap 500 and 0.028 at cap 5,000. pi_gs_mi is 0.594 at cap 500 and 1.034 at cap 5,000. The synthetic S1g gives 0.711, although S1g draws sigma independently of gamma. So pi_gs_mi is not an estimate of g-s coupling, and no claim rests on these numbers. The 5,000-cap values were not re-derived independently; the match is at cap 500 on the same loop.
- The floor fix had no effect on real-rating scoring of the main set (nofloor numbers equal the main numbers). This does not extend to rb4. rb4 is not reproduced and is unstable (code 1 in main, 2 in the re-derivation; E low 0.0208 clears +0.02 by only 0.0008). The end-target check did not support the idea that end ratings explain the rb4 gain sizes (no-ends rb4 gain 0.970).
- Donor swap (descriptive, noisy repeats): -1.022 in main, -1.035 in the re-derivation. It is below 0, as concavity requires.
- chk_dup_profile_heldout_in_train (5,756) is an upper bound, not a leakage estimate.

## 4. Computational follow-up

1. Cross-play stability (needs a lab round; not planned). Use the 9,243 multi-play exploration ids. Fit the H0sd drift slope and the H outcome weights on play 1, and score play 2 with those individual parameters against H0sd_w and H_wg built from the population prior. Confirm a stable trait: the gain carries over to play 2 above +0.02 at k = 1 to 3 of play 2. Refute it (autocorrelation or within-play style): the play-2 gain from the play-1 slope is inside +-0.02.
2. Slider-start control. Add the start value of each rating as a covariate in H0sd and H0sd_w and rerun H5. If the H5 band stays above +0.02 at k 6 to 11, start anchoring is not the explanation. If it falls inside the bound, response style is the likelier reading.
3. AR-matched synthetic. Rerun S0ar with rho set to match the real lag-1 r (0.132), not 0.5. If S0ar then gives code 0 or 2 while the real data give 1, within-play autocorrelation is weakened as the explanation.
4. Converged EM. Run H and H_wg to the stop rule, with a log-domain or accelerated EM, then report pi_gs_mi and HHwgm again.
5. Calibration. Add a point mass at 0 and 1 to the H predictive, then check H6 again, with and without end ratings.
6. Within-design age heterogeneity. Run a Cochran Q across age codes inside design12 and inside design35.

## 5. Verification routes

- First route for all hypotheses: the locked confirmation part of the same deposit (18,681 ids), with the frozen plan, the same rules and seeds, and the EM cap fixed in advance.
- Independent open dataset: I could not identify a dataset with a clean register row and task-based momentary happiness ratings for new people. Study 1b candidates (the Schaaf et al. 2024 OSF deposit, Influenca) are named in the charter but have no register row for this question [unverified].
- Forecast event: not applicable.
- New data from people: out of scope, D-018.

## 6. Re-derivation notes carried into claims

- 30 age year-band numbers are not estimable in main.py, because age is coded 1 to 7. The re-derivation mapped codes to years with no named source. Age is reported only as code groups.
- 10 tolerance-0 float checks pass the plan's 1e-9 code check in both scripts.
- compute_level was not derived. falsification_k_first is NaN in both scripts (a runner artefact).
- 8 sim_* misses: sim_D_raw_mean_S0 (0.0007 vs -0.0031), sim_D_raw_mean_S1 (0.2419 vs 0.2440), sim_HHwg_mean_S1 (0.1915 vs 0.1950), sim_HHw_mean_S1 (0.1913 vs 0.1946), sim_HHwg_mean_S1g (0.0474 vs 0.0538), sim_HHw_mean_S1g (0.0157 vs 0.0127), sim_HwHwg_mean_S1g (0.0317 vs 0.0411), sim_h5_decision_code_S1d_half (1 vs 2). The rule-bearing sim codes (S0, S1, S1g, S0d, S1d) all match. The 0.002 tolerance on sim_* numbers has no fixed data seeds behind it. S1d_half is not used as support.
- Cap-related misses: pi_gs_mi, the h2_HHwgm_* numbers, h2_HHwg_k11, gamma_HwHwg_k11, and band_max_high for rb6, rb7 and rb9.
- Other misses: rb4_h2_decision_code, null_gain_HP_mean, null_swap_sd.

## Claims

See the structured output (C1 to C12). Strengths are proposals. The runner caps them at moderate, and a claim that cites a number that was not re-derived is capped at weak.
