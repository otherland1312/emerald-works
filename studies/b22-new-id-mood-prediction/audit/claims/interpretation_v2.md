# B22 interpretation, revision 2 (stage 6, exploratory)

This replaces analysis/claims/interpretation.md after critic REVISE r20261110141626-bbd058 (1 major, 6 minor, all wording). No numbers changed. The changes are listed at the end.

Run interpreted: analysis r20261110133928-301f52, re-derivation r20261110135754-3c6a6d (447 of 512 matched, all_pass false; every miss is accounted for, see section 6). All results are exploratory. Nothing here is a confirmatory result.

Data: GBE risk and happiness task, Zenodo 4421847 v4 (Dryad 10.5061/dryad.prr4xgxkk), CC0 1.0, commercial use allowed. Exploration part only (28,386 ids). Under owner waiver record 180 (cited at analysis/main.py:92-101 and :2807; the runner still has to confirm it is in the ledger, and if it is not, the field definition finding reopens as major), these stay [unverified] assumptions: what an id is (device, install or person), what timesPlayed and dayNumber mean, the first-play label, where the slider starts, and the rating-1 convention (rating 1 read as a pre-trial rating, T = 0).

Rating scale checked at stage 5: 0 to 100, r = 0.01 on the scaled axis, 101 distinct values. k = 0 is 0 by construction for H over P (gain_HP_k0) and for every frozen-reference contrast. Both scripts pass the plan's code check |value| < 1e-9 (all values below 3e-14). The 10 re-derivation misses on these checks come from tolerance 0 on float values. That is a wording defect in the plan, not a re-derivation failure.

## 1. Descriptive

- **H1 (prediction met).** For new held-out ids (n_ids_heldout 10,159; 111,749 ratings scored), the individual hierarchical model H beat its own prior predictive P by h1_gain_HP_mean 0.618 nats per rating (95% id-bootstrap CI 0.604 to 0.631), averaged over k = 1 to 11. The simultaneous band stays above 0 at every k (gain_HP_band_min_low 0.412), so falsification_trigger is 0. Per-id gains are spread out: 10th percentile -0.053, median 0.453, 90th percentile 1.481.
- **H1b (prediction met).** The gain rises with k: gain_HP_k1 0.437, gain_HP_k5 0.614, gain_HP_k11 0.740. The mean per-id slope is 0.0274 (CI 0.0252 to 0.0296). The kurtosis check failed (8.29 against a limit of 7), so the sign-flip fallback was used, as planned.
- **H3, H4 (predictions met).** Updating the individual intercept helps: upd_H0_mean 0.305 (CI 0.291 to 0.318), measured against H0's own prior. Updating the individual residual SD helps on top of that: h4_gain_H0sH0m_mean 0.082 (CI 0.078 to 0.086). H0 beats the last-rating baseline R1 by only 0.060 (CI 0.053 to 0.067), and that band goes below 0 at some k (min low -0.026).
- **H2 (plan expected a negligible contrast; the frozen rule gives code 2, inconclusive).** H over H_wg: h2_HHwg_mean 0.0886 (CI 0.0846 to 0.0927). The band is above +0.02 at every k from 6 to 11 (min low 0.080). The E condition fails: h2_E_band_min_low_k6to11 is -0.001, below +0.02. The permutation null came out positive (h2_HHwgperm_mean 0.063), although plan.md:180 expected it at or below 0. This expectation also failed in the synthetic data: under S0, which has no individual dynamics, the permuted k 6 to 11 gain is 0.117 and E low is -0.160. Under S1, E low is 0.143, and under S1g it is 0.014. 77% of the real k 6 to 11 gain survives permutation (posthoc_h2_perm_share_k6to11 0.771). This share cannot be read as an artefact share. The label code is 0. No "needs dynamics" wording applies.
- **H5 (plan predicted a null; the null was rejected, code 1).** H0sd over H0sd_w: mean contrast 0.090 (CI 0.087 to 0.093), per-k means 0.044 at k5 and 0.235 at k11; the frozen rule gives code 1 in both scripts. The S0d and S1d reachability rules allow code 1 to stand. The band half-width maximum is 0.0199, close to 0.02. Reading: individual drift or within-play autocorrelation or response style (section 2).
- **H6 (plan predicted calibration; partly met, code 0).** PIT bound missed by a small amount; coverage bounds met. cov90_H 0.892 (CI 0.890 to 0.894) and cov50_H 0.521 (CI 0.518 to 0.525) are inside their bounds. pit_maxdev_H_ci_high is 0.0123 against a bound of 0.01. The model puts too little mass on the scale ends: end_mass_obs 0.069 against end_mass_pred_H 0.028. Without end ratings the interior is too wide: cov90 0.914, cov50 0.543.
- **H7 (prediction met at the planned width, but the gain depends on how wide the independent prior is).** H_fix over N, k = 1 to 3: 0.178 (CI 0.171 to 0.185) with N's prior SD at 3 times the between-id SD. At 1 times the SD the gain is 0.006, and at 10 times it is 0.745. Against N_map at 1 times it is -0.007. The benefit of full covariance at matched width is small (0.006 and -0.007; no CI, no equivalence test).
- **Groups.**
  - Design: gain_HP_design12_mean 0.744 (CI 0.720 to 0.767) against design35 0.550 (CI 0.535 to 0.565); Cochran Q p_adj 2e-40. HHwg: design12 0.119 (CI 0.111 to 0.127) against design35 0.072 (CI 0.068 to 0.077); Q p_adj 9e-22. The time block (fit on design 3-5, score on design 1-2) gives 0.756.
  - Age, reported only by code group: gain_HP_age_code1to2_mean 0.556 (CI 0.536 to 0.575), code 3 0.653, code 4 0.673, code 5 0.663, code 6-7 0.713 (CI 0.642 to 0.787). So higher age codes go with a higher gain, but the order is not strictly monotone (code 5 is below code 4). Whether a higher code means an older person is [unverified: code order assumed to follow age; mapping undocumented]. Inside each design family code 6-7 is also above code 1-2 (design12: 0.654, CI 0.621 to 0.688, against 0.866, CI 0.755 to 0.981; design35: 0.505, CI 0.483 to 0.530, against 0.619, CI 0.539 to 0.703). No within-design heterogeneity test was run. The pooled Q (het_p_HP_age_adj 3e-13) mixes design families.
  - Location: no claim. loc1 is almost all design12 (1,749 of 1,751 ids), and location differences mostly shrink within design. The n = 2 cell is not quoted.
- **Robustness of H1.** Second split rb8 0.620 (CI 0.606 to 0.633). Family-specific population models rb9 0.620 (CI 0.606 to 0.633). Zero-variance ids out, rb6 0.585 (CI 0.573 to 0.598). Including ids with no first play, 0.623 (CI 0.610 to 0.636). Rating 1 read as after trial 1, 0.604 (CI 0.590 to 0.617). rb7 (design 3-5 only, refitted) gives 0.551 (CI 0.536 to 0.568). That is a subset estimate and matches the design35 group mean (0.550), so it is not a robustness check of the pooled number. Under the logit-normal likelihood (rb4) the gain is 1.021 and HHwg is 0.320, against 0.618 and 0.0886.

## 2. Mechanistic

- **H1 and H1b, decomposed along the ladder, every step measured against the step below it (all raw contrasts on the same targets).** H0 over P: gain_H0P_mean 0.273 (CI 0.258 to 0.285), about 44% of the 0.618. H0s over H0: gain_H0sH0_mean 0.199 (CI 0.189 to 0.208). H0sd over H0s: 0.027. Hg over H0sd: 0.110. H over Hg: 0.010. These steps add up to 0.619, close to 0.618. So the largest parts are the individual level (0.273) and the individual spread (0.199). The update gains quoted in section 1 (U_H0 0.305, U_H0s 0.478) are each measured against the model's own prior, not against P, and are not used for this split.
  - Simplest reading: each id has a stable level and spread of slider use, and the posterior learns it as ratings accumulate. "Individual baseline or response style" fits as well as "individual mood". H0 is only 0.060 above R1, which copies the last rating, so much of the level signal is also in the most recent rating.
  - The Hg over H0sd step (0.110) is the step that adds outcome weights and forgetting. It is the step H2 asks about, and H2 is inconclusive (below).
- **H5 code 1.** Three mechanisms are possible: (a) a stable individual drift slope; (b) within-play autocorrelation, where the slope fit to a short series tracks the recent level; (c) a response style, such as anchoring, a slider start rule, or end use. The tests cannot separate them. S0ar has AR(1) residuals and no drift spread, and it also gives code 1 (E low 0.104 against 0.069 in the real data). Under both S0ar and S1d, U_H0sd_w falls from k5 to k11, as it does in the real data (0.450 to 0.340). The real permuted H5 mean is +0.012, while all synthetic scenarios are negative, so no scenario reproduces this feature. rho 0.5 overshoots the real lag-1 r (0.288 against 0.132). The E band and the S0ar size are not used as evidence for or against drift. Causal verdict: premature. Strongest alternative: most of the gain may be response style or slider use.
- **H2 code 2.** H's advantage over H_wg is largely kept under within-id permutation. That fits a gain from fitting the individual's rating distribution (level, spread, end use) through the outcome weight and forgetting parameters, not from rating-trial coupling. But the permutation null holds positive mass even under S0, so E is a very conservative test, and S1g does not clear it either. The data allow no claim for or against individual outcome dynamics.
- **H6.** The Gaussian-on-bins likelihood with censoring at 0 and 1 underpredicts end ratings and spreads the interior too wide. Near-nominal coverage partly comes from these two errors offsetting each other.
- **H7.** H_fix over N mostly measures how wide N's prior is. At matched width the contrast is small (0.006 and -0.007), with no CI and no equivalence test.
- **Design gap.** Design 1-2 ids score higher on H over P and on HHwg. This could come from an earlier cohort, a different app version, different slider behaviour, or a different population mix. Per README line 20 [V, per stage 5 critic], survey answers of early downloaders could be overwritten after updates, so age and location coding may also differ by design.
- **Age codes.** If the code order follows age [unverified], older players might use the slider in a more stable, more individual way, which a person-level model learns faster. This is a hypothesis from no test here. It could also be a cohort or design-mix effect left inside each family.

## 3. Integration

- The per-k results fit together: U_H0 is flat over k (0.277 to 0.300) while the H over P gain rises (0.437 to 0.740). So the rise with k comes from parts beyond the intercept (spread, drift, weights). This fits the late H5 gain and the HHwg rise over k.
- Charter confounders, checked for each group comparison:
  - Population or cohort differences: design family differs by period, app version and possibly survey coding. Not separable with this data. This also affects the age and location groups.
  - Response style and slider use: the start-value mode is 50 with share 0.36, and only 9% of start values equal the previous rating. The start rule is undocumented [unverified]. Untested for the H5 and H2 contrasts.
  - Task framing: the same task in all designs, but the trial and reward structure across designVersion was not checked here.
  - Likelihood choice: gain sizes are not model-free (rb4).
  - EM non-convergence: all six fits hit the 5,000 cap (H last change 9.9e-5 against tolerance 1e-6). plan.md:57 says 500, and main.py uses 5,000. This is a deviation, and the 500-cap run is the plan-literal comparison. For main-set contrasts the effect is cap sensitivity (HHwg 0.0895 at 500 against 0.0886 at 5,000). For rb6, rb7 and rb9 the band misses are "cap most likely, not tested". Neither cap meets the stop rule.
- H_wgm and pi_gs_mi depend on the cap and did not converge at either cap. HHwgm minus HHwg is 0.015 at cap 500 and 0.028 at cap 5,000. pi_gs_mi is 0.594 at cap 500 and 1.034 at cap 5,000, and the synthetic S1g gives 0.711 although S1g draws sigma independently of gamma. So pi_gs_mi is not an estimate of g-s coupling, and no claim rests on these numbers. The 5,000-cap values were not re-derived independently; the match is at cap 500 on the same loop.
- The floor fix had no effect on real-rating scoring of the main set (nofloor numbers equal the main numbers). This does not extend to rb4. rb4 is not reproduced and unstable (code 1 in main, 2 in the re-derivation; E low 0.0208 clears +0.02 by only 0.0008). The end-target check did not support the idea that end ratings explain the rb4 gain sizes (no-ends rb4 gain 0.970).
- Donor swap (descriptive, noisy repeats): -1.022 in main, -1.035 in the re-derivation. It is below 0, as concavity requires.
- chk_dup_profile_heldout_in_train (5,756) is an upper bound, not a leakage estimate.

## 4. Computational follow-up

1. Cross-play stability (lab head suggestion; needs a lab round before it is a card). Use the 9,243 multi-play exploration ids. Fit the H0sd drift slope and the H outcome weights on play 1, and score play 2 with them against H0sd_w and H_wg built from the population prior. A stable trait is supported if the carried-over gain is above +0.02 at k = 1 to 3 of play 2. Autocorrelation or within-play style is supported if it is inside +-0.02.
2. Slider-start control. Add each rating's start value as a covariate in H0sd and H0sd_w and rerun H5. If the H5 band stays above +0.02 at k 6 to 11, start anchoring is not the explanation. If it falls inside the bound, response style is the likelier reading.
3. AR-matched synthetic. Rerun S0ar with rho set to match the real lag-1 r (0.132), not 0.5. If S0ar then gives code 0 or 2 while the real data give 1, within-play autocorrelation is weakened as the explanation.
4. Converged EM. Run H and H_wg to the stop rule with a log-domain or accelerated EM, then report HHwg, pi_gs_mi and HHwgm again, also for rb6, rb7 and rb9.
5. Calibration. Add a point mass at 0 and 1 to the H predictive, then check H6 again, with and without end ratings.
6. Within-design age heterogeneity. Run a Cochran Q across age codes inside design12 and inside design35. Get the code-to-year mapping from the deposit .m or PDF before any age wording.
7. H7 at matched width. Report a CI and an equivalence test for H_fix over N_map at 1 times the prior SD.

## 5. Verification routes

- First route for all hypotheses: the locked confirmation part of the same deposit (18,681 ids), with the frozen plan, the same rules and seeds, and the EM cap fixed in advance.
- Independent open dataset: I could not identify a dataset with a clean register row and task-based momentary happiness ratings for new people. The Study 1b candidates named in the charter (Schaaf et al. 2024 OSF, Influenca) have no register row for this question [unverified].
- Forecast event: not applicable.
- New data from people: out of scope, D-018.

## 6. Re-derivation notes carried into claims

- 30 age year-band numbers are not estimable in main.py, because age is coded 1 to 7. The re-derivation mapped codes to years with no named source. Age is reported only as code groups, and the year-band values are not quoted.
- 10 tolerance-0 float checks (gain_HP_k0, h2_HHwg_k0, h2_HHwgm_k0, gamma_HwHwg_k0, h2_Dm_k0, upd_k0_maxabs, hw/hwg/hwgm/h0sdw_prior_maxabs) pass the plan's 1e-9 code check in both scripts.
- compute_level was not derived. falsification_k_first is NaN in both scripts (runner artefact).
- 8 sim_* misses: sim_D_raw_mean_S0 (0.0007 vs -0.0031), sim_D_raw_mean_S1 (0.2419 vs 0.2440), sim_HHwg_mean_S1 (0.1915 vs 0.1950), sim_HHw_mean_S1 (0.1913 vs 0.1946), sim_HHwg_mean_S1g (0.0474 vs 0.0538), sim_HHw_mean_S1g (0.0157 vs 0.0127), sim_HwHwg_mean_S1g (0.0317 vs 0.0411), sim_h5_decision_code_S1d_half (1 vs 2). The rule-bearing sim codes (S0, S1, S1g, S0d, S1d) all match, and the reachability rules depend only on them. The 0.002 tolerance on sim_* numbers has no fixed data seeds behind it. S1d_half is not used as support.
- Cap-related misses: pi_gs_mi, the h2_HHwgm_* numbers, h2_HHwg_k11, gamma_HwHwg_k11, and band_max_high for rb6, rb7 and rb9.
- Other misses: rb4_h2_decision_code (unstable), null_gain_HP_mean and null_swap_sd (donor swap, descriptive).
- The code-based age numbers (gain_HP_age_code*) were not re-derived under their own names. The re-derivation's year-band value for the first band (0.55560) equals main's code 1-2 value (0.55559), which shows the same computation but is not a formal match.

## Changes from revision 1

- C10 (major): "older codes" replaced by "higher age codes", with the code order tagged [unverified]. The claim now leads with gain_HP_age_code1to2_mean and states that the order is not strictly monotone.
- C5: per-k means are no longer called "the band". The mechanism wording is in the claim text. claim_kind is now effect, and the text says the H5 null was rejected.
- C8: "near 0" replaced by "small at matched width (0.006 and -0.007; no CI, no equivalence test)".
- C9: HHwg group CIs added, cap sensitivity added to caveats.
- C12: CIs for rb6, rb7, rb9 added; rb7 called a subset estimate; "similar" removed.
- Section 2: the ladder decomposition now uses contrasts against the step below (gain_H0P_mean 0.273, gain_H0sH0_mean 0.199), not update gains against each model's own prior.

## Claims

See the structured output (C1 to C12). Strengths are proposals. The runner caps them at moderate, and a claim that cites a number that was not re-derived is capped at weak.
