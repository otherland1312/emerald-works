# Interpretation, labB-b20 (card B20), stage 6, sixth pass (back from paper review, point 1760)

This file replaces `analysis/claims/interpretation_r5.md`. It answers the paper review finding (major, point 1760) with the numbers added by analysis run r20261110134010-c02de9, and the stage 5 critic ACCEPT r20261110135249-d9a358 with its four minors. Nothing was run or executed in this role.

Exploratory: nothing here is a confirmatory result. All numbers come from the explore part (28,386 of 47,067 ids) of `gbe-risk-happiness`, key `zenodo-4421847-v4`. Licence CC0 1.0, commercial use allowed (D-134 as quoted by the lab head, not read directly by this role). D-079 binds: no re-identification, no linking. README facts are [V earlier run]; the README is not in this worktree. The licence quote in earlier reports came from the Dryad deposit, not the Zenodo record analysed; that fix is a writer and runner item before any product-register use.

**Run pointers.** All values are from the current result, analysis run r20261110134010-c02de9, and re-derivation r20261110134822-704909. Claims cite numbers by plain name, so they resolve to this run; the old pointers to r20261106081227-544002 are gone. Key numbers did not change between runs (for example `h1_icc_w0` 0.5406, `h2_tau_play_w0` 10.82, `mc_scaled_down` 0 with B 500 and K 200). Where condition text gives another value, the current result is used. Hand calculations are marked and are not registered numbers.

**Claim ids.** Stable from earlier passes. C5, C9 and C11 stay retired and are not reused. New in this pass: **C14**, the registered answer to the card's noise question for the feedback weight. Claims are C1 to C4, C6 to C8, C10, C12 to C14.

**Scope (plan lines 77-79).**
- S1: the w0 ICC is the stability of the baseline rating level, including scale use and cursor anchoring. The wording is "stable rating level vs play-level deviation", not "mood trait vs mood state".
- S2: one id is not always one person. The plan says excess variance is an upper bound on real state change and the ICC a lower bound on stability per person. This holds for device sharing alone, not overall: S5 (true share 0.25 recovered as 0.183) shows tau_play can read low under serial dependence. One person with two ids may sit on both sides of the explore and confirm split.
- S3: results hold only for ids with repeat plays and completed, uploaded plays. No claim for single-play players, abandoned plays or the general population.

**Standing of the numbers.**
- Re-derivation `all_pass` is false: 125 of 139 rows match. The 14 failures fall in four classes. None changes a decision.
  - 8 count rows, one valid play. The analyst requires var(F) > 0 at every grid gamma (`n_plays_fail_common_set` 1), the rederiver at the selected gamma only (54,806 vs 54,807 valid plays). That play belongs to one G1 id, which then has fewer than 2 valid plays and leaves the primary sample with its second play (33,211 vs 33,213 plays, 8,867 vs 8,868 ids). Plan line 49 does not say which gamma. Analyst counts are quoted as the disclosed reading. Rows: `n_plays_valid`, `n_plays_excluded`, `n_plays_primary`, `n_plays_return`, `n_ids_primary`, `n_ids_g1`, `n_ids_lopo`, `n_ids_no_gaps`. The new flow keys show the same play: `flow_n_ids_one_valid` 19,144 vs `n_ids_1play` 19,143, and `flow_n_ids_valid_2plus` 9,242 vs `n_ids_2plus` 9,243.
  - 4 bridge rows, id filter. Plain `bridge_*` keys use primary ids (1,955), the rederiver all ids; `bridge_allids_*` (2,322 ids) matches it to about 1e-5. Plan line 132 ("primary sample unless said otherwise") also supports the analyst's filter, so this is not called an unstated restriction. `bridge_allids_*` is quoted as the re-derived value; the primary-only version is a variant with no independent check.
  - 1 R2 row, definition. `play_r2_median` 0.305 is the tagged key; `play_r2_median_ycommon` 0.218 matches the rederiver.
  - 1 row `ident_corr_tau_gamma_w0`: -0.071 vs 0.013, tolerance 0.05. Gamma takes only 2 values in G1 and 1 in G2, so the correlation rests on rare flips. That is the likely cause, not proven. Both are far below the 0.70 rule.
- **Not re-derived:** all numbers added in this run (`h4_excess_share_wf` and its CI, `h2_excess_share_w0_ci_*`, all `valalt_h4_excess_*` and `valalt_h2_excess_*`, `flow_*`, `valalt_flow_*`, `n_pairs_*`), plus `slider_drop_*`, `slider_absu_*`, `s2pw_*`, `s2infl_*`, `bounded_excl_*`, `rec_s0*`, `rec_s1_*` to `rec_s4_*` shares, `rec_s5_*`, `rec_s7_*`, `rec_s8_*`, `rec_s10_*`, `rec_s11_*`, `n_pairs_gap*`, `*_cal`, `h4_ci90_inside_bound`, `misspec_tau_*`, `nullstep_*`, `assump_*`, `valalt_*`, `t1removed_*`, `device_*`, `dv*`, `g1_tau_play_wf`, `g2_tau_play_wf`, `ret_or_fb`, `ret_gap_*`, `bridge_allids_*` and `play_r2_median_ycommon` by name.
- The point value of `h4_excess_share_wf` can be rebuilt by hand from two re-derived keys: 2.0416^2 / (2.0416^2 + 2.2069^2) = 4.168 / 9.038 = 0.461 (`h4_tau_play_wf`, `median_s_wf`). With the rederiver's own inputs (2.0417, 2.2073) it is also 0.461. Its CI bounds have no independent check.
- Plan checks that passed and matched: `ident_pass_w0` 1, `ident_pass_wf` 1, `trial1_bias_tau_id_w0` -0.004 (within 10%).
- CI agreement between the two scripts is a code check only. Both use the same seed children and stratum order, and G2 bounds agree to about 1e-4 while G1 bounds (one more id for the rederiver) differ by about 0.003. That suggests shared draws (an inference), so agreement is not evidence of small Monte Carlo error.
- `scale_g1` and `scale_g2` use ddof=1.
- Unnamed history: the S0 type I change from 0.43 to 0.04 needs `git diff e239b24 09139f0`. It no longer affects a number.
- Novelty stays "could not find, partial walk". No novelty claim beyond that.

**How `slider_drop_*` is read.** A listed variant, no direction read. It drops every rating at the cursor start point (selection on the outcome), allows plays with as few as 5 ratings (df as low as 3), changes the sample (7,795 ids, 26,815 plays) and the G1 gamma (0.70), and has no S0 recovery run. Fewer df for sigma_p would also make an s2 artefact rise (hand reasoning). Not interpretable until recovery-tested (follow-up 4).

## 1. Descriptive

**Sample flow (registered in this run, not re-derived).**

| Step | Lit | Alt |
|---|---|---|
| Explore plays | 54,807 | 54,807 |
| Pass matrix, version, 10 ratings | 54,807 each | same |
| Pass common set (var(F) > 0 at all gamma) | 54,806 | |
| Valid plays | 54,806 | 52,178 |
| Ids with any valid play | 28,386 | 27,966 (420 ids with no valid play) |
| Ids with one valid play (plays) | 19,144 (19,144) | 19,116 (19,116) |
| Ids with 2+ valid plays | 9,242 | 8,850 |
| Of these, mixed version groups (plays) | 375 (2,451) | 362 (2,248) |
| Primary ids (plays) | 8,867 (33,211) | 8,488 (30,814) |

Plays add up: 19,144 + 2,451 + 33,211 = 54,806 and 19,116 + 2,248 + 30,814 = 52,178. Ids: 9,242 - 375 = 8,867 and 8,850 - 362 = 8,488 (hand checks). The alt reading drops 2,628 constant-rating plays (`valdiff_n_plays_lit_only_constant`), of which 2,112 primary plays from 915 ids (`const_n_plays_primary`, `const_n_ids_primary`), 7.1% of the w0 weight and 12.7% of the wf weight.

**Pair counts (registered in this run, not re-derived).**

| Family | Total | Same day | 1 to 13 days | Over 13 days | Other gap |
|---|---|---|---|---|---|
| Consecutive, all explore plays | 26,421 | 18,002 | 5,538 | 2,880 | 1 |
| Consecutive, valid plays | 26,420 | 18,002 | 5,537 | 2,880 | 1 |
| Consecutive, primary plays (`n_pairs_gap*`) | 24,343 by bins | 17,029 | 5,046 | 2,268 | no key |
| All within-id pairs, primary | 232,049 | 52,034 | 84,178 | 95,836 | 1 |
| All within-id pairs, primary, alt | 196,964 | 43,595 | 68,979 | 84,389 | 1 |

Every family with a gap_other key adds up once its single out-of-bin pair is counted. The primary consecutive bins add to 24,343, while 33,211 plays in 8,867 ids imply 24,344 pairs. The one missing pair is most likely the single negative or fractional day gap (`ret_gap_n_excl_negative` 1, and gap_other is 1 in every other family). That is an inference: no gap_other key exists for primary consecutive pairs.

All-pairs counts show the composition shift: among all within-id pairs, 41% are over 13 days apart (95,836 of 232,049, hand calculation), against 9% of consecutive primary pairs (2,268 of 24,343). The ML variance model is exchangeable and uses all plays of an id, so it is not restricted to consecutive pairs, but its weight across intervals is not registered.

**Rating level (w0), H1 and H2.**
- As predicted. ICC_true(w0) is 0.541 (95% CI 0.518 to 0.562, BH p 0.0066), alt 0.535 (0.512 to 0.558). The BH p is the step-up value across family A; the raw p sits at the bootstrap floor (1/501), and BH lifts it to 0.0066.
- Between-id SD 11.74 points. Play-level SD beyond noise 10.82 (10.53 to 11.14), alt 10.22 (9.94 to 10.51). Method-of-moments 9.71. Median per-play SE 2.72.
- Excess share of w0 (play variance above noise at a median-precision play): 0.941 (95% CI 0.937 to 0.944), alt 0.926 (0.922 to 0.930). The point value is re-derived; the CIs are not. Under s2 rescalings: 0.939 (s2infl), 0.893 (s2pw). So for w0, play-to-play variance is almost all above estimation noise under every listed s2 reading.
- H2 null p95 0.30 (alt 0.82); H2 p at the floor.
- Sensitivities of ICC_true(w0) run from 0.4996 (iPad, no CI) to 0.581 (designVersion 4): trial 1 removed 0.521, no first play 0.571, no gaps 0.577.
- G1 0.519 (0.482 to 0.555), alt 0.510 (0.477 to 0.548), both include 0.50. G2 0.564 (0.534 to 0.591), alt 0.558 (0.530 to 0.584). The heterogeneity test does not separate them (BH p 0.063, alt 0.052), so this is not a group difference.
- Interval mix. 17,029 of 24,343 consecutive primary pairs (70%) are same-day.

| Day gap | mom_tau_play_w0 | Pairs | Alt |
|---|---|---|---|
| 0 | 8.69 | 17,029 | 8.24 |
| 1 to 13 | 10.97 | 5,046 | 10.37 |
| over 13 | 13.28 | 2,268 | 12.63 |

- No CI on the bins. First-to-later (over 13 days) Pearson r 0.304 in 2,322 ids (`bridge_allids_pearson_w0`); primary-only variant 0.294 in 1,955 ids. 367 ids (about 16%, hand calculation) are outside the primary sample and may span a design change.
- S5 (true share 0.25, serial dependence) recovers 0.183.
- Rule margins: excess kurtosis 3.974 vs 4.0, r1 excess 0.182 vs 0.20; alt 3.146 and 0.178. No fallback triggered.
- Bounding: real ratings at 0 or 100 in 11.6% of cases, 2.1% in the null. Without the 5,783 primary plays with 3+ bound ratings, tau_play(w0) is 7.22. That exclusion selects on the outcome.
- EB id-level w0: SD 10.21, p10 45.66, p90 69.58.

**Feedback weight (wf), H3 and H4.**
- H3 as predicted. ICC_obs(wf) 0.502 against id-permutation p95 0.0037 (BH p 0.0066). Alt 0.462, read against the lit null because no alt null was run.
- ICC_true(wf) 0.686 (0.661 to 0.722). Listed readings: alt 0.653 (0.630 to 0.678), `slider_drop_icc_wf` 0.644 (no direction read), s2pw 0.860 (no CI). The three non-s2pw readings span 0.644 to 0.686.
- **H4 differs from the prediction.** The plan predicted a wf play share of at most 0.10. It is 0.314 (90% CI 0.286 to 0.334), alt 0.347 (0.326 to 0.367). `ident_pass_wf` 1, calibrated MDE 0.05, `h4_ci90_inside_bound` 0, so the null claim fails under the plan's rule. Plug-in recovery reads the share about 0.02 to 0.03 high (true 0.05, 0.10, 0.25, 0.50 give 0.073, 0.129, 0.279, 0.524; not re-derived). Not adjusted.
- **Card's noise question for wf (new, C14).** Excess share of wf: **0.461 (95% cluster bootstrap CI 0.432 to 0.481), alt 0.457 (0.440 to 0.473)**. The CI covers sampling only. Beside it: s2infl 0.464 (s2 scaled by the ratio-of-means factor 0.995), s2pw 0.138 (s2 scaled by the precision-weighted factor 1.69, no CI). On the play-share scale, S11 (slider use varying per play, no play variance) gives a spurious wf play share of 0.330, against the observed 0.314. So at a median-precision play, play-to-play wf variance beyond the stable id part is about half estimation noise and half excess under the plain s2, and mostly noise under s2pw. The size of the excess is not separable from the slider artefact and s2 calibration (same wording as C6). No state-change statement follows.
- Check by hand: ICC_obs(wf) = 9.116 / (9.116 + 4.168 + 4.870) = 0.502, so the three variance parts reproduce `h3_icc_obs_wf`.
- Information tertiles: tau_play(wf) 5.35, 2.67, 1.21 (alt 4.85, 2.51, 1.55). So the excess share at a median play does not describe low- or high-information plays. Top-tertile LRT p of 0 comes from the void plain LRT.
- Method-of-moments tau_play(wf) 2.78 against ML 2.04.
- Rule (c) passes for wf under two different added id-level feedback forms, neither stated in plan line 104: 0.029 (analyst) and 0.019 (rederiver). `misspec_tau_play_wf` 0.52 and `misspec_tau_id_wf` 3.01 are analyst-only.
- Rule (b): lit |r| at most 0.371, alt up to 0.520 (not re-derived), both below 0.70. Rule (b) is not called fragile.
- Median per-play R2 0.218 (`play_r2_median_ycommon`). Descriptive.

**Test validity.** The plan-literal LRT has S0 type I 1.0 at this n and is not evidence; the plan-literal MDE and power keys are void. Calibrated: MDE 0.05 for both parameters, power at 0.25 is 1.0, S0 rate 0.05. Calibrated detection is also 1.0 under S8, S10 and S11, so it is not specific to real play variance.

**Groups.** tau_play(w0) G1 11.58 (11.10 to 12.15), G2 10.16 (9.76 to 10.51), difference 1.42, BH p 7.0e-5; alt 11.33 vs 9.39, difference 1.94, BH p 7.1e-10. wf group values are descriptive only: `het_icc_wf_diff` changes sign between readings (+0.061, -0.044).

**Anchoring, descriptive.** In G2, dropping the cursor term moves tau_play(w0) from 10.16 to 10.30 (delta 0.138, 0.095 to 0.163). The delta mixes the cursor term with a gamma change (0.75 to 0.70). S7 gives 0.00042 with and 0.00040 without the term, so the plan's halving rule is uninformative about linear anchoring. Anchoring through an unmoved slider stays open (30% of ratings at the start point).

**Return selection, descriptive.** OR per SD of w0_hat for a later play 0.989 (0.967 to 1.011), alt 0.982 (0.961 to 1.004). No equivalence bound in the plan, so inconclusive. Feedback total OR 0.750, no CI.

**Other robustness.** `beta_logtp_w0` -1.98 (-2.37 to -1.57), alt -2.09. Leave-last-play-out: mean per-id RMSE difference -1.88 (-2.04 to -1.75, conditional on the fit), alt -1.64; coverage 0.868; slope 1.015; per-id RMSE median 13.36, p10 5.62, p90 33.51. S8: 20% shared ids give spurious play shares of 0.141 (w0) and 0.160 (wf).

## 2. Mechanistic

All readings are candidates. Background knowledge here is HYPOTHESIS and [unverified].

**w0.**
- Most parsimonious: each id has a stable place on the scale (scale use, or a stable level), with a large play-level shift on top that is almost all above estimation noise (excess share 0.94 under all s2 readings). B20 cannot say whether the stable part is scale use, mood level or both (S1).
- Strongest alternative to a stability reading of C1: stable response style plus same-session carry-over would also give an ICC above 0.50, with 70% of consecutive pairs same-day.
- Readings of the play-level part: (a) real state change; the rising gap values fit slow drift on top of a same-day part, but are equally open to pair composition, the first-play difference, version-spanning pairs and bins selected on the estimate (gap goes with w0_hat, 0.049, CI 0.021 to 0.077). (b) Boundary response style: plays with 3+ bound ratings hold about 55% of tau_play(w0)^2 (hand calculation from 7.22 and 10.82). (c) Device sharing: S8 0.141 at 20% shared ids against an observed play share of 0.459; the true rate is unknown. (d) Unmoved slider: S11 gives 0.054 for w0.

**Biases by direction.** Serial dependence (S5) makes ICC read high over long intervals. Device sharing makes ICC read low per person and raises tau_play. Unmoved ratings and reinstalls: direction not known here (hand reasoning). So 0.54 is not a per-person stability at any given interval, and tau_play is not an upper bound on real state change.

**wf.**
- Stable id component (H3): may include a stable slider habit, which S11 does not model. H3 does not say the stable part is a feedback sensitivity of mood.
- The play-level excess (C6, C14) has three open readings: (a) real play-level change in feedback weight; (b) slider use varying by play (S11 0.330 under per-play draws, concentration 10, no id persistence; a persistent habit would move part to tau_id); (c) s2 miscalibration.
- **Why the wf excess share is so much smaller than the w0 one.** wf is estimated from the feedback slope over 12 ratings, so its per-play noise (median SE 2.21) is large next to the between-id SD (3.02), while for w0 the SE (2.72) is small next to the play SD (10.82). So for wf, even modest miscalibration of s2 moves the share a lot, which is why s2pw (factor 1.69) cuts it from 0.461 to 0.138 while w0 only moves from 0.941 to 0.893. This is arithmetic of the two variance parts, not a finding about mood.
- **s2 calibration, for the critic to attack (C13).** In simulation, replacing estimated sigma_p with the true one removes all excess in mean z2 (w0 1.27 to 0.990, wf 1.25 to 0.997), about 84% of the precision-weighted excess for w0 (1.74 to 1.12) and about 37% for wf (1.69 to 1.44) (hand calculations). About 1.25 is what a t distribution with 10 df gives [unverified, general statistics]. Under Gaussian noise the understatement adds little (S0 tau_play(wf) 0.23 vs observed 2.04). s2pw scales every play by 1.69, also noisy plays where the ratio of means is near 1 (0.995), so 0.138 may be an over-correction and a low bracket. Real residuals are not Gaussian (r1 excess 0.18, unmoved ratings), so real miscalibration could be larger than simulated. Both directions stay open, and so the wf excess share is bracketed by 0.138 and 0.464, not pinned down by its narrow sampling CI.
- **wf tertiles (C7).** The fall from 5.35 to 1.21 fits noise-related excess in low-information plays and also a response-range reading. Real play change would not by itself predict the gradient but is not excluded. Tertiles select on outcome sequences and residuals.
- **Rutledge-form misspecification.** S10 gives small spurious shares (0.004 w0, 0.029 wf); it rests on an added term not in the plan.

## 3. Integration

- **Agreeing numbers.** The long-interval bridge (0.304 w0, 0.215 wf) is below single-play reliability (0.525, 0.502). With the rising gap values, this says the pooled ICC is mostly about short intervals. The new all-pairs counts add a nuance: among all within-id pairs of primary ids, 41% are over 13 days apart, so a model that weights all pairs could carry more long-interval information than the consecutive-pair share of 9% suggests. How the ML model weights them is not registered (follow-up 1).
- **Pulling apart.** H4 puts the wf play share far above 0.10 under the plan rule. The excess share of 0.461 (narrow CI) and s2infl 0.464 agree, while s2pw 0.138 and S11 0.330 point to noise or artefact. These do not combine into one size, so a bracket is given.
- **w0 vs wf.** The noise question has clear answers of different strength: w0 excess well above noise under all s2 readings (0.89 to 0.94), wf excess somewhere between about 0.14 and 0.46, with the slider artefact unresolved.
- **Lit and alt.** H1, H2, H4 decisions and both excess shares hold under both readings as computed. H3 alt is inferred (no alt null). Lit stays primary.
- **Earlier work.** Carrillo 2026 (two sessions two weeks apart) is the closest retest reference; data unlicensed and not used, no numeric comparison [V earlier run, as stated in the card]. Charter RL retest ICCs (about .02 to .53) concern other parameters and tasks, not compared [unverified].
- **For B19.** Hand on readings with directions, not limits. w0: tau_play 10.82 with excess share 0.94. wf: play share 0.314 (lit), 0.347 (alt), 0.14 (s2pw); excess share 0.461 (lit), 0.457 (alt), 0.138 (s2pw). None is a limit on real play change, and a true wf share near 0 is not excluded by them. Repeat players only.

**Confounder check.** The charter names no fixed list, so the plan's list is used.

| Confounder | Could it explain? | Status |
|---|---|---|
| Version group and design era | Yes for group differences | Per-group CIs and heterogeneity reported; not separable from cursor design, era or constant-play share. C8. |
| Pairs spanning a designVersion | Possibly, for the gap rise | 312 of 8,867 primary ids (about 3.5%, hand calculation) span versions inside a group. Follow-ups 1, 2. |
| Cursor anchoring | Not decided | Halving rule uninformative (S7). Unmoved-slider anchoring open. Follow-ups 4, 9. |
| Slider use | Yes for wf size | S11 has no id persistence; affects C6 and C14. Follow-up 4. |
| Bounding, boundary style | Yes for part of tau_play(w0) | Follow-up 5. |
| s2 calibration | Yes for wf size | Moves C14 from 0.461 to 0.138. Follow-up 3. |
| Practice | Partly | Fixed effect included; no-first-play 0.571. C12. |
| Return selection | Open | Inconclusive. Follow-up 7. |
| Device sharing, reinstalls | Partly, unknown rate | S2, S8. Ids are not linked (D-079). Follow-up 6. |
| Retest interval mix | Yes for H1 | C1, C2, follow-ups 1, 2. |
| Single-study limit | All claims | One dataset, one app. No generalisation. |

**Causal verdict.** Premature for C2, for any trait or state reading, and for reading C8 beyond design.

## 4. Computational follow-up

1. **Interval-specific variance (new card).** Explore part, primary ids. Fit half squared differences of w0_hat net of s2 as tau_play^2 + tau_slow^2 x (1 - exp(-gap/L)), using all within-id pairs within one designVersion (the new all-pairs counts show 95,836 long-gap pairs, so power is not the limit). Per-group fits with CIs and heterogeneity test; a second fit on ids with both a same-day and a long-gap pair, without first plays. Supports drift: rise holds within id and within version, tau_slow CI clear of 0. Rejects: rise goes away within id, within version or without first plays.
2. **Gap-bin CIs.** Cluster bootstrap for `mom_tau_play_w0_gap*` and the same bins for wf, within one designVersion, with per-group CIs. Emit `n_pairs_gap_other` for primary consecutive pairs to close the 24,343 vs 24,344 gap. Supports: over-13-day minus same-day CI excludes 0 under both readings and in both groups. Rejects: CI includes 0.
3. **s2 calibration.** Per-play likelihood that integrates sigma_p (t with n_p - 2 df) in Stage B, or a per-play residual bootstrap. Rerun S0 and the real fit, and recompute the wf excess share with a CI. Supports miscalibration: S0 type I near 0.05 and the wf excess share falls near 0.14. Rejects it as the main source: the excess share stays near 0.46 with CI clear of 0.14.
4. **Slider.** (a) Split per-play unmoved share variance into id and play parts net of binomial noise. (b) Rerun S11 with that split. (c) Run `slider_drop` on S0 and S3 data; read it for direction only if its S0 spurious share is at most 0.10 (extends the plan). Then fit a rating mixture with an unmoved component. Supports the artefact: wf play share below 0.10 and wf excess share well below 0.46 with calibrated S0. Rejects: both stay clear.
5. **Bounding.** Censored Stage A at 0 and 100, and a null that reproduces the 11.6% bound share. Supports boundary style: tau_play(w0) near 7 or below. Rejects: near 10.8.
6. **Device.** Per-device CIs and heterogeneity test for `device_*_icc_w0`, plus an S8 grid (5% to 40%). Supports a sharing reading: iPad CI clear of the others. Rejects: CIs overlap.
7. **Return selection with a bound.** Fix an equivalence bound on the OR before opening the confirmation part; CI inside gives null, outside and excluding 1 gives effect, else inconclusive.
8. **What the stable part is.** (a) Id-level unmoved and bound rates as covariates on tau_id; supports stable scale use if the drop in tau_id has a CI excluding 0. (b) ICC_true(w0) on pairs over 13 days with a CI: supported above 0.50 if lower bound above 0.50, rejected if upper bound below.
9. **Anchoring delta at one fixed gamma (descriptive).** Needs S7 to emit tau_play^2 first.
10. **wf tertile gradient (route for C7).** As specified in `interpretation_r5.md` follow-up 10, unchanged: G = tau_play_wf_t1^2 minus tau_play_wf_t3^2, compared with simulated S0 and S3 ranges, then with the follow-up 3 s2, plus the rating-range split. The rule was written with explore values in view and extends the plan.

## 5. Verification route

All rules apply to the locked confirmation part (18,681 ids), same script, opened only at a later confirmatory stage. One person with two ids may sit on both sides of the split (S2).

- **H1 (C1).** Confirms if the lower CI bound stays above 0.50; refuted if the upper bound is below 0.50. Does not separate a stable level from response style plus carry-over.
- **H2 (C3).** Plan rule: tau_play(w0) above the null p95 confirms, at or below refutes. The size is the informative number.
- **H3 (C4).** Plan rule: ICC_obs(wf) above the permutation p95 confirms, not above refutes.
- **H4 (C6).** Null claim counts only if the 90% upper bound is below 0.10. The effect reading is confirmed if the lower bound is above 0.10, refuted if the upper bound is below 0.10.
- **C14 (wf excess share).** Descriptive answer, so the route is a replication of the size: on the confirmation part, the 95% CI of `h4_excess_share_wf` overlapping 0.432 to 0.481 under both readings replicates it; a CI wholly outside does not. A replication does not decide its meaning; follow-ups 3 and 4 do, on the confirmation part, with the rules above.
- **C8.** Positive G1 minus G2 tau_play(w0) with BH p below 0.05 under both readings confirms; at or below 0, or p not below 0.05 under lit, refutes.
- **C10.** CI that refits variance components; upper bound below 0 under both readings confirms, at or above 0 under lit refutes.
- **C12.** Upper bound of `beta_logtp_w0` below 0 under both readings confirms; at or above 0 under lit refutes.
- **C2.** Follow-ups 1 and 2, once on the confirmation part, within one designVersion.
- **C7.** Follow-up 10, once on the confirmation part.
- **C13.** Follow-up 3, once on the confirmation part; the calibrated fit counts only if its S0 type I rate passes the void rule at `analysis/main.py:2220`.
- **Independent open dataset.** None with a clean register row. Carrillo data are unlicensed.
- **Forecast event.** Not applicable.
- **New data from people.** Out of scope, D-018. Not planned.

## Back from paper review: where each added number is cited

| Added numbers | Claim |
|---|---|
| `h4_excess_share_wf` and CI, `valalt_h4_excess_share_wf` and CI | C14 |
| `h2_excess_share_w0_ci_*`, `valalt_h2_excess_share_w0_ci_*` | C3 (and C14 for comparison) |
| `flow_*`, `valalt_flow_*` | C1 (sample description, counts cited after estimates) |
| `n_pairs_all_consec_*`, `n_pairs_valid_consec_*`, `n_pairs_primary_allpairs_*`, `valalt_n_pairs_primary_allpairs_*` | C2 (pair composition, counts cited after estimates) |

All added numbers are outside the plan and not re-derived, so every claim citing them is at most weak. The unlinked values the review named already had keys and are now cited: `const_*` and `n_plays_constant_rating` (C1), `median_s_wf` (C14), `s2infl_*` and `s2pw_*` shares (C14, C3), `gamma_g1` (C1).

## What changed from the fifth pass

| Item | Change |
|---|---|
| Paper review major, no registered wf noise answer | New C14 with the registered excess share and CI under both readings, set beside s2infl, s2pw and S11, with "not separable" wording and no state-change statement. Hand calculation of about 0.46 replaced. |
| Critic minor 1, new CIs not re-derived | Tagged in "Standing of the numbers" and in C3 and C14 caveats; point value rebuilt from re-derived keys. |
| Critic minor 2, do not quote 0.461 alone | C14 text holds 0.461 beside 0.138, 0.464 and S11 0.330. |
| Critic minor 3, 24,343 vs 24,344 | One sentence in Section 1 and a C2 caveat, tagged as inference; follow-up 2 asks for the missing key. |
| Critic minor 4, run pointers | Claims cite plain names, resolving to r20261110134010-c02de9. |
| Sample flow and pair counts | Tables in Section 1, cited in C1 and C2. |
| C1 BH p wording (adjudicator point e) | Now says the raw p is at the bootstrap floor and BH lifts it to 0.0066. |

## Licence note

CC0 1.0. Usable for product and research as far as copyright goes. D-079 terms bind. `depData` is not read and not used. No text in the files read tried to steer this run.
