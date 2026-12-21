# B33 analysis plan (stage 3, revision 2)

Project labB-b33, card B33 revision 3, dataset gbe-risk-happiness (store key zenodo-4421847-v4, Zenodo record 4421847 v4, mirror of Dryad doi:10.5061/dryad.prr4xgxkk, CC0 1.0, commercial use allowed, research_only false).
Run r20261114102742-2433c6, 2026-11-14. Revises the plan of run r20261114102048-0d300c after critic ACCEPT round 2 (r20261114102555-3d5755) and lab head r20261114102714-62931e, which carried five minor fixes as stage 3 conditions. Only those five fixes are made. They are listed in section 15 (revision 2 part).

**Status: exploratory.** All data in this project is the exploration part (28,386 units from the split record). Nothing produced under this plan is a confirmatory result. The 18,681 confirmation units are not touched. No outcome values have been seen while writing this plan. The sources are the card, the field PDF pages 3 to 5 [V, data/docs/gbe-risk-happiness/...pdf.txt], the schema, the units notes and the two verify notes.

Statistician's stance: every choice below is fixed before any data is seen. Later scripts only run it. If a step cannot run as written, the script stops and reports this. It does not substitute another method.

---

## 1. Data, unit, scope

### 1.1 Tables and columns used
One table, `subjData.tsv` (kept reader, unit column `id`). The plan uses only these columns: `id`, `data`, `dataHdr`, `timesPlayed`, `designVersion`, `nPlays`, and `age` (one count only, see 1.5). Every other column is not read into the analysis: `isFemale`, `education`, `location`, `nativeLanguage`, `deviceType`, `dayNumber`, `timeOfDay`, `lifeSatisfaction`, `_file`, `_record`. (Verify r20261114101940-0cdb06 found that the reader lists `lifeSatisfaction`, which the PDF SubjData table does not have, and omits `downloadDate`. B33 uses neither. Runner item.)

The per-play fields (`timesPlayed`, `designVersion`, `data`) are arrays inside the record, aligned by play index. `data` is a JSON text column holding the list of 30x15 play matrices. Column meanings from field PDF page 4 [V]: 1 trial number, 3 safe value, 4 win value, 5 loss value, 7 choice (1 gambled, 0 safe), 8 trial outcome, 10 happiness rating (integer 0 to 100, NaN if not asked; the trial 1 rating is made before trial 1), 11 cursor start (50 in versions 1 and 2, random integer 25 to 75 in versions 3 to 5). Columns 6 and 13 are empty.

Header check (first script step): `dataHdr` is compared with this column order. If the labels show a different order, the script stops. It does not remap by guessing.

Missing encoding: NaN, JSON `null` or the string "NaN" in columns 10, 11 or 12 is read as missing. A literal 0 is a value. Stage 5 checks the encoding. If stage 5 finds missing ratings written as 0, this plan cannot run and returns to the lab head.

Rating positions: the trial of rating r (r = 1..12) is read per play from the positions of the finite entries of column 10 (verify finding 3: the position table is on withheld pages). t_1 = 1. Positions are never assumed.

### 1.2 First play
Source: Rutledge 2016, "We analyzed the first play from each participant" [V, notes/verify/b33-gbe-gates.md row 9].
- "First play" = the play with the smallest `timesPlayed` in the record (first play available in the deposit). A tie at the smallest value excludes the device (`n_excluded_tie`).
- Valid first play: matrix is 30x15, column 10 has exactly 12 finite values, all integers in 0 to 100, and the trial 1 entry of column 10 is finite. Otherwise the device is excluded (`n_excluded_play`). No fallback to the second play.
  - 2026-11-16, stage 5 deviation (recorded, not a silent plan change; lab head r20261114121621-e4eb79, restated in r20261116142431-6154e7; confirmed by the owner 2026-11-16): the words 'all integers' are superseded by the section 2.2 stage 5 contingency (line 62). Plays with non-integer ratings stay in the sample. A play is valid if its matrix is 30x15, column 10 has exactly 12 finite values in 0 to 100, and the trial 1 entry is finite. If any rating is non-integer (1% format rule, set from the format before any fit, see the main.py header), all plays are scored with the normal censored at 0 and 100. The exploration part keeps 28,384 valid devices (n_excluded_play = 0). The integer-only subset is a descriptive sensitivity only (rob_fmt_int_*, rob_intpmf_*). Number meanings that say 'integer' (n_valid_explore, the pmf in h1_gain_pooled) are read under this note.
- Reported: `n_first_tp_gt1`. Robustness R1 restricts to `timesPlayed` = 1.

### 1.3 Scope
Results apply to **completed first plays** of devices in the GBE app, uploaded while an internet connection was available ("Data are only available for completed plays" [V, verify row 6]). A device (the deposit's participant, `id`, "Sequential participant number" [V, PDF p.3]) stands in for a person. Whether `id` is per device or per account is undocumented [unverified].

### 1.4 Inner split for the "new device" test
Inside the 28,386 exploration units only:
- `train` if `int(sha256("b33-inner-v1:" + str(id)).hexdigest()[:8], 16) / 2**32 < 0.5`, else `test`. `id` written as a decimal integer, no leading zeros, no ".0".
- All population values come from train devices: hyperparameters, `s_reward`, tercile cut points, position offsets. Test devices are scored only. No value comes from remembered Rutledge weights. Population weights that match published values count as replications, not new results.
- Hyperparameter fit subsample, **fixed**: the min(6000, n_train) valid train devices with the smallest `sha256("b33-fit-v1:" + str(id))` hex digest. This is `n_train_fit`. It is not scaled down at run time.

### 1.5 Age count and quasi-identifiers
- No age filter. `n_valid_age_1to6` (valid exploration devices with `age` 1 to 6) is reported for comparison with Rutledge 2016's 25,189 [V, verify finding 2], never used as a filter.
- No demographic field enters any model. No reported cell has fewer than 20 devices. No row-level demographics are exported. No joins to outside data (D-079, no-linking rule).

---

## 2. Models

### 2.1 Mood model
For the rating at trial t:
mean = w0 + wCR * CRsum_t + wEV * EVsum_t + wRPE * RPEsum_t + wT * (t - 1)/29,
CRsum_t = sum over trials j = 1..t of gamma^(t-j) * CR_j, and the same for EV and RPE. For rating 1 all sums and the time term are 0.

Per trial j: if column 7 = 0, CR_j = column 3, EV_j = 0, RPE_j = 0. If column 7 = 1, CR_j = 0, EV_j = (column 4 + column 5)/2, RPE_j = column 8 - EV_j. Reward values are divided by `s_reward` (SD of column 3 over all trials of valid train first plays; predictors only). Noise: y = mean + e, e ~ Normal(0, sigma^2).

Form: the Rutledge 2014 CR/EV/RPE form plus a linear time term, my reading of the card's "B31's feedback-only model with a within-play time term" (B31 is not in this worktree; accepted as a default by lab head r20261114102714-62931e).

Grids, fixed: gamma in {0.05, 0.20, 0.35, 0.50, 0.60, 0.70, 0.80, 0.90, 0.95}; sigma in 12 log-spaced values from 2 to 40 rating points.

### 2.2 Scoring likelihood
Integer ratings 0 to 100 [V, PDF p.4], so the card's discrete rule applies: interval-censored normal pmf over 0..100.
(2026-11-16, stage 5 deviation pointer: 55.0% of valid first plays have non-integer ratings, so the line 62 contingency is the primary scoring rule for all valid plays. See the note under section 1.2.)
P(y) = F(y + 0.5) - F(y - 0.5) for 1 <= y <= 99, P(0) = F(0.5), P(100) = 1 - F(99.5), F the predictive CDF (normal or normal mixture). Probabilities floored at 1e-12 before the log.
Stage 5 contingency: non-integer ratings switch scoring to a normal censored at 0 and 100. Nothing else changes.

Posterior updating inside H, I, I+T and I+T+RPE uses the uncensored normal likelihood (conjugate). Only scoring uses the binned pmf. **H5 is sensitive to this approximation** where many ratings sit at 0, 100 or the cursor start; see the flag rule in section 5.

### 2.3 Models (fitted on train, scored on test)
- **P, population prior predictive.** Hyperparameters: mean mu (5) and full covariance Sigma (5x5) of beta = (w0, wCR, wEV, wRPE, wT), grid weights pi_gamma (9) and pi_sigma (12), independent. EM on the marginal likelihood of all 12 ratings of the `n_train_fit` devices (beta integrated out in closed form, gamma and sigma summed over the grid). At most 60 iterations; stop when the mean per-device log marginal likelihood changes by less than 1e-5.
  - **Start values.** Profile start: for each of the 9 gamma grid values, pooled OLS of the 12 ratings on the 5 terms over the `n_train_fit` devices; the gamma with the smallest residual sum of squares is `em_gamma_start`, and mu starts at its OLS coefficients. Sigma starts at diag(100, 1, 1, 1, 100), pi uniform. Two further starts use the OLS fit at gamma = 0.20 and at gamma = 0.90, all else equal. The final fit is the start with the highest final mean log marginal likelihood (ties: the profile start). Reported: `em_start_maxdiff_ll` and `em_start_maxdiff_h1`. If `em_start_maxdiff_h1` > 0.002 nats, the result is flagged "start-dependent" in the report. The choice of fit does not change.
  - P's predictive for rating r is the grid mixture of Normal(x'mu, x'Sigma x + sigma^2), with the device's own task events up to t_r.
- **H, hierarchical posterior predictive.** Same frozen prior. Given the first k ratings, the posterior over grid points comes from the exact Gaussian marginal likelihood, and beta given a grid point from the conjugate update. Predictive: mixture of normals. At k = 0, H = P exactly ("0 by construction").
- **N(c), non-hierarchical MAP plug-in, c in {3 (primary), 1, 10}.** Independent priors beta_m ~ Normal(mu_m, (c*sqrt(Sigma_mm))^2); logit(gamma) ~ Normal(m_g, (c*s_g)^2); log(sigma) ~ Normal(m_s, (c*s_s)^2), with m_g, s_g, m_s, s_s the pi-weighted mean and SD over the grid. MAP over the gamma x sigma grid with the closed-form ridge mode of beta. Predictive: one Normal(x'beta_hat, sigma_hat^2), binned. At k = 0 the MAP is beta = mu with gamma and sigma at the grid points nearest m_g and m_s, the same for every c.
- **I, intercept and noise individual.** Own EM fit on the same subsample: w0 ~ Normal(mu0, tau0^2), sigma on the grid with pi_sigma; wCR, wEV, wRPE, wT fixed effects; gamma fixed at the grid value with the highest maximised marginal likelihood (profile over the 9 values). Scored like H.
- **I+T, intercept, noise and time slope individual.** (w0, wT) bivariate normal random effects with full 2x2 covariance, sigma on the grid, wCR, wEV, wRPE fixed, gamma profiled as in I. Scored like H.
- **I+T+RPE.** (w0, wT, wRPE) trivariate normal random effects with full 3x3 covariance, sigma on the grid, wCR and wEV fixed, gamma profiled as in I. Scored like H. Only the RPE term is driven by the random gamble outcomes, so the gain of I+T+RPE over I+T isolates the individual part tied to random outcomes. It is still a predictive gain, not a test of a mechanism.
- **P+pos, P with per-position intercepts (follow-up reference).** P's predictive with a fixed offset d_r added to the mean for each rating position r = 1..12. d_r = mean over the `n_train_fit` devices of (y_r minus P's predictive mean for rating r). Used only to tell leakage from population misfit (section 4).
- **C, climatology (null reference).** For each rating position r, the train empirical distribution over 0..100 with +0.5 added to every count, normalised. Ignores task events.

### 2.4 Per-device scores
Next-rating curve: k = ratings already seen, 0..11, target r = k+1. L_M(i,k) = log P_M(y_{i,k+1} | first k ratings, events up to t_{k+1}), nats. Gain D_M(i,k) = L_M(i,k) - L_P(i,k).

**Fixed-target curve.** Target is always y_12. For k = 0..10: LF_M(i,k) = log P_M(y_{i,12} | first k ratings, events up to t_12). Gain DF_M(i,k) = LF_M(i,k) - LF_P(i), for M in H, N(3), I, I+T, I+T+RPE. P's fixed-target score does not depend on k. DF_H(i,0) = 0 by construction. Because the target's position is held fixed, growth of DF_H with k is not caused by where the target sits in the play. It still mixes two things that cannot be separated in this design: how many ratings were seen, and how recent the last seen rating is (with y_12 fixed, a larger k also means the last seen rating is closer in time to the target). See the H2 reading in section 5.

Randomised PIT: u = F_M(y - 1) + V*(F_M(y) - F_M(y - 1)), F_M(-1) = 0, F_M the CDF of the binned pmf. One V ~ U(0,1) per (device, k), numpy `default_rng(20261114)`, drawn in sorted (id, k) order, shared by all models.

---

## 3. Why this method fits

- **Outcome type.** Bounded integer rating 0 to 100: interval-censored normal pmf, logit-normal sensitivity (R3). The log score is proper, so models compare on one scale. Calibration uses randomised PIT, which handles ties and piles at the ends.
- **Design.** 12 repeated ratings within a device; devices are the independent units. The floor's repeated-measures entry asks for a mixed model with unit random effects. H, I, I+T and I+T+RPE are such models, with population distributions fitted on train devices and per-device posteriors on test devices. Scores of one device at different k are dependent, so every interval is a device-cluster bootstrap that resamples whole devices across all k, both curves and all models at once.
- **Model against model.** The floor's "paired difference of per-unit scores, bootstrap CI over units": D_M(i,k) and DF_M(i,k), averaged over devices.
- **Tools.** Closed-form Gaussian algebra on small grids (numpy, scipy). No MCMC.
- **Independence.** Shared devices would make units dependent in a way the data cannot show. Stated as a limit, not modelled.

---

## 4. Null model (runs first)

1. **Device-permutation null.** Within each designVersion group (1-2, 3-5), test devices are paired by a random derangement (numpy `default_rng(4242)`). For device i with partner j:
   - **Posterior:** H's posterior after k ratings is formed from the partner's first k ratings **together with the partner's own task events** (partner j's data columns 3, 4, 5, 7, 8 and j's own rating positions t_1..t_k). Partner ratings are never paired with device i's events, because that would give meaningless residuals and a different null.
   - **Predictive and score:** only the predictive for rating k+1 uses device i's own task events up to i's t_{k+1}. It is scored on device i's own y_{k+1}.
   `null_perm_gain_pooled` = mean over k = 1..11 of the device mean of L_Hperm - L_P, with CI.
   **Stop rule:** if `null_perm_gain_ci_low` > 0, the result is labelled **"leakage or population misfit"**, the script stops and no gain result is reported. The follow-up check, computed in every run so it is ready: `null_perm_minus_ppos_pooled` (L_Hperm - L_P+pos) and `null_perm_minus_c_pooled` (L_Hperm - L_C), each pooled over k = 1..11 with CI. Reading, fixed now: if the CI of `null_perm_minus_ppos_pooled` has its upper bound <= 0 (Hperm does not beat a P that knows position means), the label is "population misfit (position)"; if its lower bound > 0 and the lower bound of `null_perm_minus_c_pooled` > 0, the label is "leakage suspected"; otherwise "unresolved". In every case the run returns to the lab head.
2. **Base-rate nulls.** C is scored and calibration-checked like the other models (`clim_minus_p_pooled`). P+pos is scored too (`ppos_minus_p_pooled`), which shows how much of P's error is position misfit.
3. **Synthetic checks** (card, before real scoring). Data simulated from the fitted model form with known hyperparameters, real test-set size. Expected: N(3) - P at k = 0 negative; verdict code "holds" for the true model and "fails" for a +0.5 sigma shift and for SD x 0.7; I share in 0.9 to 1.1 when devices differ only in intercept and noise; fixed-target H gain at k = 0 exactly 0. Any miss stops the script before real scoring.

---

## 5. Hypotheses

All gain hypotheses are about **predictive** gain. None is evidence for a mood-updating mechanism.

- **H1 (effect, primary).** H predicts the next rating better than P for new devices: the k-pooled mean gain over k = 1..11 is above 0 nats per rating.
- **H2 (effect).** The gain grows with ratings seen: OLS slope of the per-k mean gain (H - P) on k, k = 1..11, above 0. **Reading limit:** H2 is supported only if `h2_slope_ci_low` > 0, `h2_p_adj` < 0.05 and the fixed-target slope `ft_h_slope_ci_low` > 0. If the next-rating slope is positive but the fixed-target slope CI includes 0 or lies below it, the growth is reported as "position-confounded, not attributed to ratings seen". `n_k_ft_agree` counts the k in 1..10 where both the per-k next-rating gain and the per-k fixed-target gain have CI lower bound > 0; the report names the growth only over those k. P's absolute per-k log score (`p_logscore_k0` .. `p_logscore_k11`) is reported next to the curve, so a gain that grows because P gets worse later in the play can be seen. **Count versus recency:** the fixed-target growth covers both the number of ratings seen and how recent the last seen rating is. If residuals are autocorrelated, part of the growth can come from recency alone. This fits the practical question ("how much does a new device's prediction improve after k ratings in a normal play") but it is **not a pure count effect**, and the report must not word it as one.
- **H3 (effect).** At k = 0, N(3) - P is below 0, and N(3) at k = 0 fails the calibration bounds. The calibration part uses widened CIs (section 9.2). Widening makes both "holds" and "fails" less likely, so a "fails" verdict is harder to reach and more cells can come out "inconclusive". An "inconclusive" N(3) verdict at k = 0 means the calibration part of H3 is not supported, not that it is refuted.
- **H4 (effect).** At small k, H beats N(3): mean gain of H over N(3), pooled over k = 1..5, above 0.
- **H5 (null).** H is calibrated at every k = 1..11 under the card's bounds. **Flag:** H5 rests on the uncensored-update approximation. Its verdict is also reported per designVersion group (`h5_H_verdict_dv12`, `h5_H_verdict_dv35`) next to R5. If any of `rob_share_end_ratings`, `rob_share_at_cursor_dv12`, `rob_share_at_cursor_dv35` exceeds 0.05, `h5_approx_flag` = 1 and the H5 verdict is reported as "flagged: approximation-sensitive". The verdict itself is not changed. **Widening:** the widened CIs make both "holds" and "fails" less likely, so more (k) cells become "inconclusive" than under the fixed-prior bootstrap. The intersection-union rule then makes an overall "holds" harder too.
- **H6 (null).** P is calibrated at every k = 0..11 under the same bounds. The same widening note as for H5 applies: both "holds" and "fails" become less likely, and more cells become "inconclusive".
- **H7 (effect).** H predicts better than I+T: pooled gain over k = 1..11 above 0. This is a predictive gain from individual outcome weights and decay beyond individual intercept, noise and time slope. It is read with the share rule in section 7.
- **H8 (effect).** I+T+RPE predicts better than I+T: pooled gain over k = 1..11 above 0. This isolates the predictive part tied to individual weighting of the random gamble outcomes.

Equivalence bounds for H5 and H6 (card, frozen there): per model and per k, each 95% CI must lie inside its bound:
- (90% coverage - 0.90) within +/-0.025;
- (50% coverage - 0.50) within +/-0.05;
- (share of PIT < 0.05 - 0.05) and (share of PIT > 0.95 - 0.05), each within +/-0.015;
- (share of PIT < 0.25 - 0.25) and (share of PIT > 0.75 - 0.25), each within +/-0.03;
- each of 10 equal PIT bins, (share - 0.10) within +/-0.02.
Coverage and tail rates come from the randomised PIT (90% coverage = share of u in [0.05, 0.95], 50% = share in [0.25, 0.75]).

Verdict per (model, k): "holds" if every CI is inside its bound, "fails" if at least one CI lies wholly outside, else "inconclusive". A central-coverage pass with a tail failure is labelled "biased". Over k: holds only if it holds at every k (intersection-union). Codes: holds = 1, inconclusive = 0, fails = -1.

---

## 6. Falsification test

H1 is falsified if the 95% CI of `h1_gain_pooled` (device-cluster bootstrap, widened by the width-ratio rule of section 9) has its upper bound at or below 0 nats per rating (`falsification_stat` = `h1_gain_ci_high` <= 0). A CI containing 0 means "not supported". If the permutation null triggers its stop rule, no H1 result is reported.

---

## 7. Decomposition reading rule

- `share_I_pooled` = sum over k = 1..11 of mean D_I(.,k) / same sum for D_H. `share_IT_pooled` and `share_ITR_pooled` likewise with I+T and I+T+RPE. Ratio of sums inside each replicate, percentile CI, widened (section 9).
- If the CI of `h1_gain_pooled` includes 0, all shares are "not estimable".
- Reading for I (card thresholds): share CI low > 0.8 = "mostly response style"; share CI high < 0.5 = "individual outcome weights and decay carry a real part of the predictive gain"; otherwise "mixed".
- The statement "individual update parameters carry predictive gain" needs `share_IT_pooled` CI high < 0.5 and H7 supported (`h7_hit_gain_ci_low` > 0 and `h7_p_adj` < 0.05). The statement "part of it is tied to random outcomes" additionally needs H8 supported (`h8_itr_gain_ci_low` > 0 and `h8_p_adj` < 0.05). Even then the wording is predictive. CR and EV depend on the person's own choices, so a gain beyond I+T that is not reproduced by I+T+RPE may reflect person traits linked to choosing.
- Per-k shares: only for k whose per-k D_H CI excludes 0 (`n_k_hp_excl0`); `n_k_share_I_above08` counts those with per-k I share CI low > 0.8. "Most k" is not used for any decision.

---

## 8. Group mandate and conditional calibration

**Grouping.** designVersion of the first play, 1-2 versus 3-5. Trial designs and cursor rules differ [V, PDF p.4; S, verify finding 7], so the group is a likely confounder for calibration and can change the gain. Plan:
- `h1_gain_pooled` full sample and per group (`h1_gain_dv12`, `h1_gain_dv35`, each with CI, bootstrap within group).
- `share_I_pooled` per group (`share_I_dv12`, `share_I_dv35`), the inputs of `shareI_het_p`.
- Heterogeneity: Cochran's Q over the two group estimates, weights 1/SE^2 from the widened bootstrap SDs, df = 1 (`h1_het_Q`, `h1_het_p`). The same Q for `share_I_pooled` (`shareI_het_p`).
- Full calibration verdict table for P, H, I, I+T, I+T+RPE and N(3) per group and per k.
- Group differences are judged from per-group CIs and Q only.

**Conditional calibration** (same bounds, train cut points):
- S1: terciles of the device's first rating y_1, k = 1..11.
- S2: designVersion group, k = 0..11.
- S3: terciles of the I-model posterior mean of sigma after 6 ratings, k = 6..11.
`cond_H_all_hold` = 1 only if H holds in every stratum at every applicable k; `cond_H_fail_cells` counts failing cells.

**Spread across individuals.** Per test device, the share of its 11 ratings (k = 1..11) inside H's 90% interval. `h_dev_cov90_low_share` (devices with 7 or fewer inside) next to `h_dev_cov90_low_expected` (Binomial(11, 0.9) probability of 7 or fewer, scipy, about 0.0185). Per-device mean gain quantiles `gain_dev_q10`, `gain_dev_median`, `gain_dev_q90` and `gain_dev_pos_share`.

---

## 9. Inference details

### 9.1 Device-cluster bootstrap (fixed prior)
B = 2000, **fixed**, resamples of test devices with replacement (numpy `default_rng(33)`). One resample covers both curves, all k and all models. Percentile 95% CIs.

### 9.2 Width-ratio standard (adopted reading, B32 not found)
The card (cards/B33.md:37 [V]) asks for "the B32 width-ratio standard and refit-width check (400 replicates with the lower-bound rule, population prior refitted)". **The B32 card, notes or plan could not be found**: verify run r20261114101940-0cdb06 could not reach it (Glob in the worktree found nothing; reads outside the worktree are blocked). That is "could not verify", not "B32 does not exist". This plan therefore uses the reading adopted by lab head r20261114101913-c9b83e as the B33 standard. The owner item to confirm or correct it stays open. If B32 later becomes reachable, a later run compares the two before stage 5.

The rule:
- **Refit replicates: R = 400, fixed.** Replicate b (b = 1..400) uses numpy `default_rng(100000 + b)`: first it resamples the `n_train_fit` devices with replacement, then the test devices with replacement. It refits the population prior of P, and the fits of I, I+T, I+T+RPE and P+pos, by EM warm-started from the main fit (at most 15 iterations, same stopping rule; gamma for I-type models re-profiled), re-derives the N priors from the refitted P, keeps `s_reward`, the cut points and the PIT draws V fixed, and rescores every model on the resampled test devices.
- **Width ratio** for each statistic theta: ratio_theta = SD of theta across the 400 refit replicates / SD of theta across the 2000 fixed-prior replicates.
- **Lower-bound rule:** the interval is never narrower than the fixed-prior bootstrap. Each fixed-prior replicate is scaled about the point estimate: theta_b' = theta_hat + max(1, ratio_theta) * (theta_b - theta_hat). Every reported CI is the 2.5 and 97.5 percentiles of theta_b'. Every bootstrap p is 2 * min(share of theta_b' <= 0, share >= 0), floored at 1/B. Bootstrap SEs used in Q are SD of theta_b'.
- **Clipping of proportions:** for every calibration proportion (coverage, tail shares, PIT bin shares, `h_dev_cov90_low_share`, `gain_dev_pos_share`), each scaled replicate is clipped to [0, 1] after scaling: theta_b'' = min(1, max(0, theta_b')). CIs of proportions are percentiles of theta_b''. Point estimates are not clipped (they already lie in [0, 1]). Clipping can only move a bound inward to 0 or 1; it never changes a verdict against a bound strictly inside (0, 1) except by making an impossible bound outside [0, 1] possible.
- **Effect of widening on verdicts:** widening makes intervals wider, so "holds" (CI inside the bound) and "fails" (CI wholly outside the bound) both become less likely, and more cells become "inconclusive". This is stated in the H3, H5 and H6 readings in section 5.
- **Scope:** every bootstrap CI and p in this plan (gains, per-k gains, fixed-target gains, slopes, shares, calibration proportions, the null statistics). Robustness R1 to R4 and R9 use fixed-prior CIs only and are labelled so.
- Reported ratios: `width_ratio_h1`, `width_ratio_h2`, `width_ratio_ft`, `width_ratio_h3`, `width_ratio_h4`, `width_ratio_h7`, `width_ratio_h8`, `width_ratio_share_I`, `width_ratio_share_IT`; the others are written to the per-statistic result table.

**Verification note (2026-11-16, added at the lab head's request, record 2460 option a'):** the re-deriver reports h1_gain_ci_low, h1_gain_ci_high, falsification_stat = h1_gain_ci_high, h1_p, ft_h_slope_ci_low and ft_h_slope_ci_high from the fixed-prior replicates (B = 2000, default_rng(33), test devices sorted by id, one fresh rng per statistic, as for R9). This is valid only because the claimed width_ratio_h1 = 0.96 and width_ratio_ft = 0.98 are below 1, so max(1, ratio) = 1. It does not verify the ratios themselves. Do not apply this to per-k CIs, ft_h_gain_pooled or any other CI.

### 9.3 Run time and steps
Steps: (1) read, validate, split, fit (three EM starts); (2) score both curves and all models, nulls, synthetic checks; (3) fixed-prior bootstrap and verdicts; (4) refit replicates; (5) widening, verdicts, adjustment, robustness, figures. Each sandbox run is at most 1800 s. Step 4 runs in chunks of 20 replicates per run (replicate seeds are per replicate, so chunking does not change any value); if a chunk overruns, it is cut to 10 or 5 replicates per run. Any other step that overruns is split by device blocks in id order. **No count changes at run time**: `n_train_fit`, B = 2000 and R = 400 are fixed, and `n_refits` must equal 400 before step 5 runs. The critic's re-derivation uses the same values and seeds.

### 9.4 Assumption rule and fallback
The main inference is non-parametric, so no residual normality check applies. Independence comes from the design (one score per device per k per curve, devices resampled whole). The only parametric tests are Cochran's Q (df = 1) and the bootstrap-SE z for the slopes (`h2_gain_slope`, `ft_h_slope`). Before each: (a) |skewness| of the scaled bootstrap distribution of each input estimate <= 1.0; (b) at least 99% of replicates finite. No transforms. Fallback if a check fails: Q is replaced by the percentile CI of the difference (dv35 minus dv12) of scaled replicates with its bootstrap p; a slope z is replaced by its percentile CI and bootstrap p. A share whose denominator CI includes 0 is "not estimable".

---

## 10. Multiple testing

- **F1, main gains:** H1 (`h1_p`), H2 (`h2_p`), H3 gain part (`h3_p`), H4 (`h4_p`), H7 (`h7_p`), H8 (`h8_p`). All six raw p values are key numbers, so BH can be re-derived. Benjamini-Hochberg, FDR 0.05, giving `h1_p_adj`, `h2_p_adj`, `h3_p_adj`, `h4_p_adj`, `h7_p_adj`, `h8_p_adj`. The fixed-target slope is a condition inside H2 (intersection-union, no separate correction).
- **F2, per-k gain curve H - P,** k = 1..11. BH, FDR 0.05.
- **F3, heterogeneity:** `h1_het_p`, `shareI_het_p`. BH, FDR 0.05.
- **Calibration verdicts:** intersection-union over k and checks, no correction.
- **Fixed-target per-k gains, robustness:** descriptive, no correction.

---

## 11. Robustness (reported next to the main result, never replacing it)

- R1: test devices with first available `timesPlayed` = 1.
- R2: designVersion 3-5 only, hyperparameters refitted on dv 3-5 train devices.
- R3: logit-normal likelihood on Smithson-Verkuilen squeezed ratings ((y/100*(n-1)+0.5)/n, n = number of scored ratings, then logit), mapped back to integer bins; stands in for the card's beta sensitivity, which breaks the conjugate updates.
  - 2026-11-16, stage 5 deviation (R3; analyst r20261116174202-ff0d31, lab head record 2411, under the owner's sample ruling of 2026-11-16): n in the squeeze is one constant for the whole sample, n = 12 * n_test = 170,052 (all test ratings, k = 0..11). The same n squeezes the fit ratings. The sigma grid is multiplied by rho = SD(logit fit ratings)/SD(fit ratings) (chk_r3_rho = 0.1759). The Sigma start diagonal is multiplied by rho^2. One EM fit from the profile start. Under the section 2.2 contingency (continuous scale), R3 is NOT mapped back to integer bins. Every rating, 0 and 100 included, is scored by the logit-normal density on the 0..100 scale (log density of the squeezed logit plus the log Jacobian log((n-1)/(100 n)) - log(pz) - log(1-pz)), for P and H alike. The integer-bin mapping is used only on the integer scale. R3 stays descriptive.
- R4: cursor start (column 11, (value - 50)/25) as a sixth mean term, random in H, fixed in I, I+T and I+T+RPE.
  - 2026-11-16 (R4): the cursor term's start prior variance is 1.
- R5: share of ratings at 0 or 100, and share equal to the cursor start, by designVersion group (descriptive; the stage 5 count is authoritative; feeds the H5 flag).
- R6: N crossover k for c = 1 and c = 10 next to c = 3.
- R7: pooled calibration summaries without k = 0 rows.
- R8: EM start check (three starts, section 2.3).
- **R9: cursor-anchoring check (new).** See 11.1.

### 11.1 R9, cursor anchoring
Why: in designVersion 1-2 the cursor always starts at 50 [V, PDF p.4]. A device that often leaves the rating at the start value gives repeated 50s, H learns a narrow sigma around 50, and gains log score from a measurement artefact. R4 cannot remove this, because column 11 is constant in dv1-2.

Definition, fixed now:
- For each test device, a rating is "at cursor start" if the rating (column 10) equals the cursor start (column 11) in the same row, both finite. Counted over all 12 ratings of the first play, including rating 1.
- R9 sample: test devices with **at most one** of their 12 ratings at cursor start (lab head r20261114102714-62931e). Excluded counts per group: `n_r9_excl_dv12`, `n_r9_excl_dv35`.
- Hyperparameters are **not** refitted. The main fit is used. Only the scored test set changes.
- On the R9 sample, per group g in {dv12, dv35}: `rob_r9_gain_dv12`, `rob_r9_gain_dv35` (the h1_gain_pooled statistic on that group's R9 devices, with fixed-prior device-cluster bootstrap CIs, B = 2000, rng 33, resampling within the group's R9 devices), and `rob_r9_share_I_dv12`, `rob_r9_share_I_dv35` (share_I_pooled on the same devices).
- Relative shrink per group: `rob_r9_rel_shrink_g` = 1 - `rob_r9_gain_g` / `h1_gain_g`, computed only if `h1_gain_g` > 0, else not defined (coded 99).
- If a group's R9 sample has fewer than 20 devices, R9 for that group is "not estimable".

Label, fixed before data (`rob_r9_label`). The cut-offs are chosen to be symmetric in the two groups and not tuned to any outcome:
- **"cursor-anchoring driven" (code 1)** if all of: (a) `h1_gain_dv12` > 0; (b) the gain is mostly in dv1-2: `h1_gain_dv12` >= 2 * max(`h1_gain_dv35`, 0), so dv1-2 carries at least two thirds of the sum of the two group gains; (c) it shrinks under R9: `rob_r9_rel_shrink_dv12` >= 0.5 (at least half the dv1-2 gain disappears); (d) the shrink is specific to the fixed-cursor group: `rob_r9_rel_shrink_dv12` - `rob_r9_rel_shrink_dv35` >= 0.25, or `rob_r9_rel_shrink_dv35` is not defined. Condition (d) uses dv3-5 as the comparison, because removing devices also changes who is in the sample, and that composition change should hit both groups alike while the anchoring artefact is concentrated in dv1-2.
- **"shrinks under R9, not attributed to anchoring" (code 2)** if (c) holds in either group but not all of (a) to (d).
- **"not cursor-anchoring driven" (code 0)** otherwise.
- **"not estimable" (code -9)** if either group's R9 sample has fewer than 20 devices or `h1_gain_dv12` <= 0 and `h1_gain_dv35` <= 0.
Source of the cut-offs: 0.5 matches the card's share-rule threshold for "a real part" (section 7); 2x and 0.25 are my defaults, named in the handoff. The label is descriptive. It is based on point estimates, with the fixed-prior CIs printed next to it, and it never changes the H1 verdict. Limit: a device whose true mood sits at 50 in dv1-2 is excluded too, so R9 removes some genuine ratings along with the artefact.

---

## 12. Figures

- F1: per-k mean gain over P for H, N(1), N(3), N(10), I, I+T, I+T+RPE, k = 0..11, with CIs. Axes "Ratings seen (k)", "Gain in log score over P (nats per rating)". H at k = 0 labelled "0 by construction".
- F1b: fixed-target curve, gain over P for the last rating, k = 0..10, H, N(3), I, I+T, I+T+RPE. Axes "Ratings seen (k)", "Gain in log score for the last rating over P (nats)".
- F1c: P's absolute log score per k. Axes "Ratings seen (k)", "Log score of P (nats per rating)".
- F2: 90% and 50% coverage per k per model with bound bands. Axes "Ratings seen (k)", "90% interval coverage", "50% interval coverage".
- F3: tail rates per k. Axes "Ratings seen (k)", "Lower tail rate", "Upper tail rate".
- F4: randomised PIT histograms for H at each k and for N(3) and P at k = 0. Axes "PIT bin", "Share of ratings".
- F5: per-k share of the gain captured by I, I+T and I+T+RPE. Axes "Ratings seen (k)", "Share of gain captured".
- F6: per-device mean gain distribution. Axes "Per-device mean gain (nats)", "Devices".

---

## 13. Key numbers and tolerances

Point log-score estimates are deterministic given data, seeds and EM rules; tolerance 0.002 nats covers EM convergence differences (0.003 for robustness, including R9, and per-device quantiles). Fixed-prior bootstrap bounds at B = 2000 have a Monte Carlo SE of roughly 0.1 to 0.2 bootstrap SDs; with expected bootstrap SDs below 0.02 nats this is under 0.004. Widening adds the error of the ratio (tolerance 0.1) times a half-width of up to 0.02, about 0.002. So widened CI bounds of gains get 0.007 nats, and slopes 0.0015. R9 CIs are fixed-prior only and get 0.005. Raw and adjusted bootstrap p values get 0.002 (same seeds; the floor 1/2000 = 0.0005 is the resolution, and the widening ratio error moves p little near the decision region). Calibration proportions carry randomised-PIT error, SD at most sqrt(0.25/14000), about 0.004; tolerance 0.01 (0.012 for widened CI bounds). Shares get 0.03 for points and 0.05 for widened bounds; R9 shares 0.05. R9 relative shrinks get 0.05 (a ratio of two estimates each with 0.002 to 0.003 tolerance). Counts, flags, labels and verdict codes get 0 (same seeds). All seeds and fixed counts are named above, so the critic can repeat the numbers.

Primary number: `h1_gain_pooled`.

---

## 14. Carried conditions: how each is closed

| From | Condition | Closed by |
|---|---|---|
| lab (stage 3) | Report N minus P at k = 0; include N in k = 0 coverage and PIT checks | `h3_np0_gain` with CI, `n3_k0_*` numbers and verdict |
| lab (stage 3) | Use the B32 width-ratio standard | Section 9.2: B32 could not be found (verify r20261114101940-0cdb06); the lab head's adopted reading is used, with R = 400 fixed and the prior refitted per replicate as the card fixes. Owner confirmation open |
| 3-design (stage 3) | R9 cursor-anchoring check | Section 11.1: R9 sample (at most one rating at cursor start), per-group gain and share_I, excluded counts, fixed shrink criterion and `rob_r9_label` |
| 3-design (stage 3) | Permutation null: whose events form the posterior | Section 4 item 1: posterior from partner's ratings with partner's own events; only the predictive for rating k+1 uses the device's own events |
| 3-design (stage 3) | Raw p values for BH | `h2_p`, `h3_p`, `h4_p`, `h7_p`, `h8_p` added to the numbers list and vocabulary.csv, tolerance 0.002; section 10 |
| 3-design (stage 3) | Clip widened proportions; widening note | Section 9.2 clipping rule; H3, H5, H6 readings in section 5 |
| 3-design (stage 3) | Fixed-target count versus recency | Section 2.4 and the H2 reading in section 5 |
| 3-design (stage 3) | I+T+RPE optional; H7 predictive wording | Model I+T+RPE, H8, `share_ITR_pooled`; H7 and section 7 worded as predictive |
| 2 (stage 3) | First-play definition | Section 1.2, `n_first_tp_gt1`, R1 |
| 2 (stage 3 part) | Cursor anchoring | designVersion strata, randomised PIT, R4, R5, R9, H5 flag. Stage 5 count open |
| 2 (stage 3) | Inner split | Section 1.4 |
| 2 (stage 3) | Completed-plays scope, N after age filter | Sections 1.3, 1.5, `n_valid_age_1to6` |
| 2 (stage 3) | Quasi-identifiers | Section 1.5 |
| 1 (stage 3) | Model I+T | Sections 2.3 and 7, H7, `share_IT_pooled` |
| 0 (stage 3) | Conditional calibration | Section 8, S1 to S3 |
| 0 (stage 3) | "Most k" | Section 7 |
| 0 (stage 3) | Ties in coverage | Section 5, coverage from randomised PIT |
| 0 (stage 3) | Decomposition model I | Sections 2.3 and 7 |

Still open for later stages: stage 5 rating-scale check (contingency in 2.2), NaN encoding check, count of ratings at the cursor start by designVersion, participant-key confirmation (documented as `id` [V]; device level [unverified]), incomplete plays count if any exist, confirming 12 non-missing ratings per play with the first rating on trial 1, and the Study 1 v5 soft gate (owner, before stage 4). Owner item: confirm or correct the adopted width-ratio reading.

---

## 15. Changes

Revision 2 (this run), only the five carried stage 3 conditions:
- R9 cursor-anchoring check with a fixed label rule (section 11.1) and new numbers `n_r9_excl_dv12`, `n_r9_excl_dv35`, `rob_r9_*`.
- Permutation null: posterior from partner's ratings with partner's own events (section 4).
- Raw p values `h2_p`, `h3_p`, `h4_p`, `h7_p`, `h8_p` in the numbers list and vocabulary.
- Clipping of widened proportion replicates to [0, 1]; widening note in H3, H5, H6 (sections 5, 9.2).
- H2 reading: fixed-target growth covers count and recency, not a pure count effect (sections 2.4, 5).
- Also added `share_I_dv12` and `share_I_dv35` as named numbers: they are the existing inputs of `shareI_het_p` and the reference for the R9 share comparison. No other change.

Revision 1 (run r20261114102048-0d300c): B32 adopted reading (9.2); fixed-target curve and P's absolute per-k log score; R, `n_train_fit` and B fixed; permutation-null follow-up; I+T+RPE and H8; H5 flag; three EM starts.
