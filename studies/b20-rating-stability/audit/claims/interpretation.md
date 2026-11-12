# Interpretation, labB-b20 (card B20), stage 6

Run r20261106090736-20803d. Exploratory: nothing here is a confirmatory result. All numbers come from the explore part (28,386 of 47,067 ids) of `gbe-risk-happiness`, key `zenodo-4421847-v4`. Licence CC0 1.0, commercial use allowed (D-134 as quoted by the lab head). D-079 binds: no re-identification, no linking. README facts are [V earlier run]; the README is not in this worktree.

Values are from the current result (analysis run r20261106081227-544002) and re-derivation (r20261106083543-e0e07c). Where the carried condition text gives another value, the current result is used.

**Scope (plan lines 77-79).**
- S1: the w0 ICC is the stability of the baseline rating level, including scale use and cursor anchoring. The wording is "stable rating level vs play-level deviation", not "mood trait vs mood state".
- S2: one id is not always one person. Excess variance is an upper bound on real state change, and the ICC is a lower bound on stability per person. One person with two ids may sit on both sides of the explore and confirm split.
- S3: results hold only for ids with repeat plays and completed, uploaded plays, after deletion requests were removed. No claim is made for single-play players, abandoned plays or the general population.

**Standing of the numbers.**
- Re-derivation `all_pass` is false: 125 of 139 rows match. The 14 failures fall in four classes.
  - 8 count rows: one play. The analyst requires var(F) > 0 at every grid gamma, the rederiver at the selected gamma only (54,806 vs 54,807 valid plays, 33,211 vs 33,213 primary plays, 8,867 vs 8,868 primary ids). Analyst counts are quoted as the disclosed reading. Plan line 49 does not say which gamma.
  - 4 bridge rows: id filter. The plain `bridge_*` keys use primary ids; the rederiver used all ids and `bridge_allids_*` matches it to about 1e-5.
  - 1 R2 row: definition. `play_r2_median_ycommon` 0.218 matches the rederiver.
  - 1 row `ident_corr_tau_gamma_w0`: -0.071 vs 0.013, tolerance 0.05. The cause is likely rare gamma flips, not proven. Both are far below 0.70.
- `play_r2_median`, `bridge_pearson_*`, `bridge_spearman_w0` and the 8 counts carry a mismatch tag.
- **Not re-derived:** `slider_drop_*`, `s2pw_*`, `bounded_excl_*`, `rec_s5_*`, `rec_s8_*`, `rec_s11_*`, `n_pairs_gap*`, `*_cal`, `misspec_tau_*`, `valalt_*`, `bridge_allids_*` by name, and `play_r2_median_ycommon` by name. `bridge_allids_*` and `play_r2_median_ycommon` do agree with rederiver rows filed under the plain names.
- CI agreement between the two scripts is a code check only. The scripts appear to share bootstrap draws (an inference), so agreement is not evidence of small Monte Carlo error.
- `scale_g1` and `scale_g2` use ddof=1.
- Unnamed history: the S0 type I change from 0.43 to 0.04 needs `git diff e239b24 09139f0`. It no longer affects a number.
- Novelty stays "could not find, partial walk". The Bedder 2023 citing-works walk (plan line 177) has not run and has no route at this stage. This file makes no novelty claim beyond that.

## 1. Descriptive

**Rating level (w0), H1 and H2.**
- Result matches the prediction in direction. In 8,867 primary ids and 33,211 plays, ICC_true(w0) is 0.541 (95% CI 0.518 to 0.562, BH p 0.0066). Under the alt validity reading it is 0.535 (0.512 to 0.558).
- Between-id SD is 11.74 points. Play-level SD beyond per-play noise is 10.82 (10.53 to 11.14), or 10.22 (9.94 to 10.51) under alt. The median per-play standard error is 2.72 points.
- The H2 null is far below: p95 of 0.30, or 0.82 under alt. The H2 p is at the simulation floor.
- The margin on H1 is narrow, and sensitivities run from 0.50 to 0.58: iPad 0.4996, trial 1 removed 0.521, no first play 0.571, no gaps 0.577.
- G1 is 0.519 (0.482 to 0.555), so it includes 0.50. G2 is 0.564 (0.534 to 0.591). The heterogeneity test does not separate them (BH p 0.063, alt 0.052), so "above 0.50 in one group, not in the other" is not a group difference.
- The single ICC mixes retest intervals. Of 24,343 consecutive primary pairs, 17,029 (70%) are same-day. Method-of-moments play SD:

| Day gap | mom_tau_play_w0 | Pairs |
|---|---|---|
| 0 | 8.69 | 17,029 |
| 1 to 13 | 10.97 | 5,046 |
| over 13 | 13.28 | 2,268 |

- These bins have no CI. First-play to later-play (over 13 days) Pearson r is 0.304 in 2,322 ids (`bridge_allids_pearson_w0`). The primary-only variant is 0.294 in 1,955 ids (not re-derived).
- Recovery S5 (true share 0.25, serial dependence) recovers 0.183, so the exchangeable model under-reads play share when deviations are serially dependent.
- Rule margins: excess kurtosis 3.974 vs the 4.0 cut, r1 excess 0.182 vs the 0.20 cut. Neither triggered a fallback. Under alt they are 3.146 and 0.178, and `valalt_assump_norm_fail_w0` is 0. This answers the lab head's open question: valalt kurtosis is emitted.
- Real ratings sit at 0 or 100 in 11.6% of cases, against 2.1% in the H2 null. Excluding the 5,783 primary plays with 3 or more bound ratings gives tau_play(w0) 7.22 instead of 10.82. That exclusion selects on the outcome.
- Id-level empirical Bayes w0 has SD 10.21, with p10 45.66 and p90 69.58 points.

**Feedback weight (wf), H3 and H4.**
- H3 matches the prediction. ICC_obs(wf) is 0.502 against an id-permutation p95 of 0.0037 (BH p 0.0066).
- ICC_true(wf) is 0.686 (0.661 to 0.722). Other readings: 0.653 under alt (0.630 to 0.678), 0.644 with start-point ratings dropped, 0.860 with s2 scaled by the precision-weighted factor (no CI).
- **H4 differs from the prediction.** The plan predicted a wf play share of at most 0.10. The share is 0.314 (90% CI 0.286 to 0.334), or 0.347 (0.326 to 0.367) under alt. The identifiability rule passes (`ident_pass_wf` 1), the calibrated MDE is 0.05, and `h4_null_claim_counts` is 0. So the null claim fails under the plan's rule.
- Separately, by review condition and not by plan rule, the size of the share is not separable from two things: the slider artefact (S11 spurious share 0.330 with no play variance) and s2 calibration (0.140 under s2pw). Plug-in recovery reads the wf share about 0.02 to 0.03 high (true 0.05, 0.10, 0.25, 0.50 give 0.073, 0.129, 0.279, 0.524; S1, S2 and S4 are not re-derived).
- Tertiles by wf information: tau_play(wf) is 5.35, 2.67 and 1.21, or 4.85, 2.51 and 1.55 under alt. Descriptive only. The top-tertile LRT p values of 0 (`tau_play_wf_t3_lrt_p`, `tau_play_w0_t3_lrt_p`) come from the plain LRT, whose S0 type I rate at the plan critical value is 1.0, so they are void. Plan line 137 cannot open a state-change reading.
- Rule (c) of identifiability passes for wf under two different added id-level feedback forms, neither stated in plan line 104: spurious share 0.029 (analyst) and 0.019 (rederiver). `misspec_tau_play_wf` 0.52 and `misspec_tau_id_wf` 3.01 are analyst-only.
- Rule (b): lit |r| is at most 0.371 (`ident_corr_tau_s2_wf`). Alt reaches 0.520 (`valalt_ident_corr_tau_s2_wf`, not re-derived). Both are below 0.70, and rule (b) is not called fragile.
- Median per-play R2 is 0.218 (`play_r2_median_ycommon`: common terms removed from the rating before the SST, 0 undefined plays). Descriptive only.

**Test validity.** The plan-literal LRT has S0 type I 1.0 at this n and is not evidence. The plan-literal MDE and power keys are void. Calibrated versions: MDE 0.05 for both parameters, power at share 0.25 is 1.0, S0 calibrated rate 0.05. Calibrated detection is also 1.0 under S8, S10 and S11, so calibrated detection is not specific to real play variance.

**Groups and anchoring.**
- tau_play(w0) is 11.58 in G1 (11.10 to 12.15) and 10.16 in G2 (9.76 to 10.51), difference 1.42 (BH p 7.0e-5). Under alt the difference is 1.94 (BH p 7.1e-10).
- No wf group claim: `het_icc_wf_diff` is +0.061 under lit and -0.044 under alt.
- In G2, dropping the cursor term moves tau_play(w0) from 10.16 to 10.30. The delta is 0.138 (0.095 to 0.163), with `c_cursor_g2` 4.89 points per unit.

**Other robustness.**
- Practice: `beta_logtp_w0` is -1.98 points per log play (-2.37 to -1.57), alt -2.09 (-2.46 to -1.67). No claim on `beta_logtp_wf`, which changes sign between readings (-0.108, +0.050).
- Return: OR per SD of w0_hat is 0.989 (0.967 to 1.011), alt 0.982 (0.961 to 1.004), so the CI includes 1. OR for feedback total is 0.750 (no CI registered). Among plays with a next play, the log(1+gap) coefficient on w0_hat is 0.049 (0.021 to 0.077).
- Leave-last-play-out: mean per-id RMSE difference, id-informed minus population parameters, is -1.88 points (-2.04 to -1.75), alt -1.64 (-1.76 to -1.51). The CI is conditional on the fit, because it holds per-id differences fixed. Coverage of the 90% PI is 0.868, under 0.90. Calibration slope 1.015. Per-id RMSE median 13.36, p10 5.62, p90 33.51.
- Device sharing size (S8, descriptive, not re-derived): 20% shared ids give a spurious play share of 0.141 for w0 and 0.160 for wf.

## 2. Mechanistic

All readings below are candidates. They are not decided here. Background knowledge in this section is HYPOTHESIS and [unverified].

**w0.**
- Most parsimonious: each id has a stable place on the scale (scale use, or a stable level) and a large play-level shift on top. Stage A noise is small next to it (excess share 0.94). B20 cannot say what the stable part is. It may be scale use, mood level or both (S1).
- Alternatives for the play-level part:
  - (a) Real state change between plays, of the kind the charter wants to separate. The rise of the gap values fits slow drift on top of a same-day component, but it is equally open to pair composition (frequent replayers supply the same-day pairs) and to the first-play difference.
  - (b) Boundary response style. Plays with ratings stuck at 0 or 100 hold about 55% of tau_play(w0)^2 (hand calculation from 7.22 and 10.82), and the null has far less bounding than real data. The null therefore shows excess over Gaussian-noise bounding only, not over boundary style. The exclusion can also remove true extremes.
  - (c) Device sharing (S2). S8 gives 0.141 at 20% shared ids, against an observed w0 play share of 0.459 (`s2infl_play_share_w0` 0.458, primary 1 minus 0.541). Sharing at that size would not cover it alone. The true sharing rate is unknown. iPad has the lowest ICC (0.4996) and the highest tau_play (11.97), which fits more sharing on that device but has no CI and no test.
  - (d) Unmoved slider. S11 gives only 0.054 spurious w0 share. Plays with more start-point ratings have smaller |deviation| (Spearman -0.336), and dropping those ratings raises tau_play to 12.68. So unmoved ratings seem to go with less w0 deviation, not more.

**Rough order of size by interval.** A hand calculation of 1 - gap variance / 254.9 gives 0.70, 0.53 and 0.31 for the three gap bins. It mixes unweighted moments with ML, so it is order of size only, and it is not a registered number.

**Two biases pull in opposite directions on H1.** Serial dependence (S5) makes the model under-read play share, so ICC reads high for a person over long intervals. Device sharing and reinstalls make ICC read low for a person (S2). Neither size is known in this data, so 0.54 is not a stability value for a person at any given interval.

**wf.**
- A stable id component is the plain reading of H3: 0.502 against a null p95 of 0.0037. It may include stable slider habits, since an id that rarely moves the slider has a low fitted wf at every play. So H3 does not say the stable part is a feedback sensitivity of mood.
- The play-level part has three open readings:
  - (a) Real play-level change in feedback weight.
  - (b) Slider use varying by play. S11 alone gives 0.330, but `slider_drop_tau_play_wf` rises to 2.38 instead of falling, and the per-play Spearman with |u| is only -0.095. So this reading is not clean either. S11 also rests on an assumed Beta concentration of 10.
  - (c) s2 miscalibration.

**s2 calibration, a new reading.**
- `rec_s0_z2mean_wf` is 1.25 and `rec_s0_z2mean_w0` is 1.27, while the d3 variant with s2 from the true sigma_p gives 0.997 and 0.990. So most of the understatement in simulation goes with using an estimated sigma_p as if known.
- About 1.25 is what a t distribution with 10 degrees of freedom would give (10 of 12 ratings left after 2 parameters) [unverified, general statistics]. If so, the LRT with known s2 inflates with n, which fits type I 1.0.
- Under Gaussian noise this adds little: S0 gives tau_play(wf) 0.23 and share 0.006, against observed 2.04 and 0.314. Scaling all s2 by 1.69 in s2pw also raises s2 on noisy plays, where the ratio of means is near 1 (0.995). So s2pw may over-correct, and 0.140 may be a low bracket.
- Real residuals are not Gaussian (r1 excess 0.18, unmoved ratings), so real miscalibration could be larger than the simulation shows. Both directions stay open.

**wf tertiles.** The fall of tau_play(wf) with information (5.35 to 1.21) fits noise-related excess in low-information plays. It also fits plays with little outcome variance being poorly fitted for other reasons. A real play-level change in wf would not by itself predict this gradient, but the tertile also selects on outcome sequences, so it does not exclude it.

**Rutledge-form misspecification.** S10 gives small spurious shares (0.004 for w0, 0.029 for wf), so under that generator it is an unlikely main source. This rests on an added term that is not in the plan.

## 3. Integration

- **Numbers that agree.** The long-interval bridge (0.304, raw) is below the single-play reliability of w0 (0.525), and wf shows the same drop (0.215 vs 0.502). Both agree with the rising gap values that the pooled ICC is mostly about short intervals.
- **Numbers that pull apart.** H4 says the share is far above 0.10 under the rule. S11 says the slider alone could give the whole 0.33 in simulation. `slider_drop` moves the wrong way for that reading. s2pw halves the share, S0 suggests the understatement adds little under Gaussian noise. These do not combine into one size, so a range is given, not a value.
- **Lit and alt.** No H1 to H4 decision changes between the two validity readings. The readings differ by 2,628 constant-rating plays (2,112 primary, from 915 ids, 7.1% of the w0 weight and 12.7% of the wf weight), mostly G1. Lit stays primary.
- **Earlier work.** Carrillo 2026 (two sessions two weeks apart, card novelty row) is the closest retest reference, but its data are unlicensed and not used, so there is no numeric comparison here [V earlier run, as stated in the card]. RL retest values in the charter (ICC about .02 to .53) concern other parameters and tasks, and are not compared [unverified].
- **For B19.** The upper bound on play-level noise should not be taken from tau_play(wf) alone. Pass the range. Id-level parameters are for repeat players only (S3).

**Confounder check.** The charter names no fixed confounder list, so the plan's list is used. Each row asks whether it could explain the result.

| Confounder | Could it explain? | Status |
|---|---|---|
| Version group and design era | Yes for group differences | Per-group CIs and heterogeneity reported. Cannot be split from cursor design, era or constant-play share with this data. Caveat in C8. |
| Cursor anchoring | Linear part: no, under the plan's halving rule | C9. The rule's other arm (above null only in G2) has no per-group null. G1, with fixed cursor, has tau_play 11.58 against the pooled null p95 0.30. Unmoved-slider anchoring is not covered. |
| Slider use | Yes for wf size, little for w0 | Follow-up 4. |
| Bounding, boundary style | Yes for part of tau_play(w0) | Follow-up 5. |
| s2 calibration | Yes for wf size | Follow-up 3. |
| Practice | Partly | Fixed effect included; no-first-play refit 0.571. Lower rating with more plays cannot be split from selection (C12). |
| Return selection | Open | w0 CI includes 1, feedback total OR 0.750, plan has no bound. Inconclusive (C11). |
| Device sharing, reinstalls | Partly, unknown rate | S2, S8. Cannot be tested directly: ids are not linked (D-079). Follow-up 6 is an indirect check. |
| Retest interval mix | Yes for H1 | C1, C2, follow-ups 1 and 2. |
| Single-study limit | All claims | One dataset and one app. No generalisation. |

**Causal verdict.** Premature for any trait or state reading.

## 4. Computational follow-up

1. **Interval-specific variance (new card, not a rerun).** Explore part, primary ids. Fit half squared differences of w0_hat, net of s2, as tau_play^2 + tau_slow^2 x (1 - exp(-gap/L)). Restrict a second fit to ids with both a same-day and a long-gap pair, and exclude pairs that hold a first play. Supports the drift reading: the rise holds within id, with tau_slow CI clear of 0. Rejects it: the rise goes away within id or without first plays.
2. **Gap-bin CIs.** Cluster bootstrap for `mom_tau_play_w0_gap*`, and the same bins for wf, which are not registered now. Supports: the over-13-day minus same-day CI excludes 0 under both validity readings. Rejects: the CI includes 0.
3. **s2 calibration.** Replace known s2 with a per-play likelihood that integrates sigma_p (t with n_p - 2 df) in Stage B, or use a per-play residual bootstrap. Rerun S0 and the real fit. Supports miscalibration: S0 type I near 0.05 and the wf share drops near 0.14. Rejects it as the main source: the wf share stays near 0.3 with CI above 0.10.
4. **Slider.** Estimate the per-play unmoved-share distribution instead of assuming concentration 10. Fit a rating-level mixture with an unmoved component, and rerun S11 and the real fit. Supports the artefact: wf play share drops below 0.10 in a model with calibrated S0. Rejects it: the share stays clear of 0.10.
5. **Bounding.** Stage A with censoring at 0 and 100, and a null that reproduces the real bound share (11.6%). Supports boundary style: tau_play(w0) falls near 7 or below. Rejects it: tau_play(w0) stays near 10.8.
6. **Device.** Per-device bootstrap CIs and heterogeneity test for `device_*_icc_w0`, plus an S8 grid (5%, 10%, 20%, 40% shared ids) to bound the share explainable by sharing. Supports a sharing reading: iPad differs with a CI clear of the others. Rejects: CIs overlap. This cannot prove sharing, since no id is linked.
7. **Return selection with a bound.** Fix an equivalence bound on the OR per SD of w0_hat in advance, and give feedback total a CI.

## 5. Verification route

- **H1, H2, H3, H4.** Locked confirmation part of the same dataset (18,681 ids), same script and rules, opened only by a later confirmatory stage.
  - H1 confirms if the lower CI bound stays above 0.50, and is refuted if the upper bound is below 0.50.
  - H2 confirms if tau_play(w0) is above the null p95, and is refuted if at or below it.
  - H3 confirms if ICC_obs(wf) is above the permutation p95, and is refuted if not.
  - H4: the null claim counts only if the 90% upper bound is below 0.10.
  - Limit: one person with two ids may sit on both sides of the split (S2).
- **Readings beyond the plan** (interval decay, s2, slider, bounding). Develop on the explore part. Then fix the rule and test it once on the confirmation part.
- **Independent open dataset.** None has a clean register row for this question. Carrillo data have no licence and are not used. A later scout could look for one.
- **Forecast event.** Not applicable.
- **New data from people.** Out of scope, D-018. Not planned.

## Conditions closed in this file

- One-play difference, classes of the 14 rows, CI agreement, tags: "Standing of the numbers".
- H1: gap values with n, bridge, S5, margins, no "mostly stable" for longer intervals: Section 1, C1, C2.
- H2: 11.6% vs 2.1%, 7.22 beside 10.82, no state-change wording, S8 beside S2: Section 1, C3.
- H3 range: C5. Current value of s2pw ICC is 0.860. The carried text says 0.861.
- H4: rule first, then review condition, bias clause: C6.
- Void LRT, *_cal only, calibrated detection not specific: "Test validity", C3, C7.
- S10 two forms, analyst-only values: C6.
- Bridge, R2, ddof: C1, C5, "Standing of the numbers".
- LOPO conditional CI and under-coverage: C10.
- Group: design-group difference only, no wf group claim: C8.
- Novelty and README tags: header.
- No text in the files read tried to steer this run.

## Licence note

CC0 1.0. Usable for product and research as far as copyright goes. D-079 terms bind. `depData` is not read and not used.
