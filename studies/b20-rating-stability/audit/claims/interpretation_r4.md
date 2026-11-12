# Interpretation, labB-b20 (card B20), stage 6, fourth pass

This file replaces `analysis/claims/interpretation_r3.md` (run r20261106093218-8fa2f8) after critic REVISE r20261106093648-ef8a05 and the lab head route r20261106094045-950595. All fixes are text edits. Nothing was rerun or executed.

Exploratory: nothing here is a confirmatory result. All numbers come from the explore part (28,386 of 47,067 ids) of `gbe-risk-happiness`, key `zenodo-4421847-v4`. Licence CC0 1.0, commercial use allowed (D-134 as quoted by the lab head). D-079 binds: no re-identification, no linking. README facts are [V earlier run]; the README is not in this worktree.

Values are from the current result (analysis run r20261106081227-544002) and re-derivation (r20261106083543-e0e07c). Where the carried condition text gives another value, the current result is used. Hand calculations are marked as such and are not registered numbers.

**Claim ids.** Ids stay stable from the earlier passes. C5, C9 and C11 are retired as claims and their ids are not reused. Their content is in Section 1, the confounder table and follow-ups 4, 7 and 9. The remaining claims are C1 to C4, C6 to C8, C10, C12 and C13.

**Scope (plan lines 77-79).**
- S1: the w0 ICC is the stability of the baseline rating level, including scale use and cursor anchoring. The wording is "stable rating level vs play-level deviation", not "mood trait vs mood state".
- S2: one id is not always one person. The plan says "Excess variance is an upper bound on real state change, and the ICC is a lower bound on stability per person". **This holds for device sharing alone, not overall.** S5 (true share 0.25 recovered as 0.183) shows tau_play can read low under serial dependence. So this file does not use tau_play as an upper bound on real state change. One person with two ids may sit on both sides of the explore and confirm split.
- S3: results hold only for ids with repeat plays and completed, uploaded plays, after deletion requests were removed. No claim is made for single-play players, abandoned plays or the general population.

**Standing of the numbers.**
- Re-derivation `all_pass` is false: 125 of 139 rows match. The 14 failures fall in four classes. None changes a decision.
  - 8 count rows: one valid play. The analyst requires var(F) > 0 at every grid gamma, the rederiver at the selected gamma only (54,806 vs 54,807 valid plays). That play belongs to one G1 id. Without it the id has fewer than 2 valid plays and leaves the primary sample, so its second play leaves too. That is why primary plays differ by 2 (33,211 vs 33,213) and primary ids by 1 (8,867 vs 8,868). Analyst counts are quoted as the disclosed reading. Plan line 49 does not say which gamma. Rows: `n_plays_valid`, `n_plays_excluded`, `n_plays_primary`, `n_plays_return`, `n_ids_primary`, `n_ids_g1`, `n_ids_lopo`, `n_ids_no_gaps`.
  - 4 bridge rows: id filter. The plain `bridge_*` keys use primary ids; the rederiver used all ids, and `bridge_allids_*` matches it to about 1e-5. Rows: `bridge_pearson_w0`, `bridge_pearson_wf`, `bridge_spearman_w0`, `n_ids_bridge`.
  - 1 R2 row: definition. `play_r2_median` is the tagged key; `play_r2_median_ycommon` 0.218 matches the rederiver.
  - 1 row `ident_corr_tau_gamma_w0`: -0.071 vs 0.013, tolerance 0.05. The cause is likely rare gamma flips, not proven. Both are far below 0.70.
- These 14 names are the full mismatch-tag list. `bridge_spearman_wf` matched and carries no tag.
- **Not re-derived:** `slider_drop_*`, `slider_absu_*`, `s2pw_*`, `s2infl_*`, `bounded_excl_*`, `rec_s0*`, `rec_s1_*` to `rec_s4_*` shares, `rec_s5_*`, `rec_s7_*`, `rec_s8_*`, `rec_s10_*`, `rec_s11_*`, `n_pairs_gap*`, `*_cal`, `misspec_tau_*`, `nullstep_*`, `assump_*`, `valalt_*`, `t1removed_*`, `device_*`, `dv*`, `g1_tau_play_wf`, `g2_tau_play_wf`, `ret_or_fb`, `ret_gap_*`, `bridge_allids_*` by name and `play_r2_median_ycommon` by name. `bridge_allids_*` and `play_r2_median_ycommon` do agree with rederiver rows filed under the plain names.
- Plan checks that passed: `ident_pass_w0` 1 and `ident_pass_wf` 1, both matched. Trial-1 check: `trial1_bias_tau_id_w0` is -0.004, within the plan's 10% limit, matched.
- CI agreement between the two scripts is a code check only. The scripts appear to share bootstrap draws (an inference), so agreement is not evidence of small Monte Carlo error.
- `scale_g1` and `scale_g2` use ddof=1.
- Unnamed history: the S0 type I change from 0.43 to 0.04 needs `git diff e239b24 09139f0`. It no longer affects a number.
- Novelty stays "could not find, partial walk". The Bedder 2023 citing-works walk (plan line 177) has not run and has no route at this stage. This file makes no novelty claim beyond that.

**How `slider_drop_*` is read in this file.** It is a listed variant and no direction is read from it. It drops every rating equal to the cursor start point (`analysis/main.py:2401`), which selects ratings on the outcome. It allows plays with as few as 5 ratings (`analysis/main.py:193`, `:2371`), so df can fall to 3 (`analysis/main.py:589`). It changes the sample (7,795 ids and 26,815 plays, against 8,867 and 33,211) and the G1 gamma (0.70 against 0.65). It has no S0 recovery run. Fewer ratings per play also leave fewer df for sigma_p, so a rise is what an s2 artefact would predict too (hand reasoning, not simulated). It is not interpretable until recovery-tested (follow-up 4).

## 1. Descriptive

**Rating level (w0), H1 and H2.**
- Result matches the prediction in direction. In 8,867 primary ids and 33,211 plays, ICC_true(w0) from the ML variance model is 0.541 (95% CI 0.518 to 0.562, BH p 0.0066). Under the alt validity reading it is 0.535 (0.512 to 0.558).
- Between-id SD is 11.74 points. Play-level SD beyond per-play noise is 10.82 (10.53 to 11.14), or 10.22 (9.94 to 10.51) under alt. The unweighted method-of-moments value is 9.71 (`mom_tau_play_w0`). The median per-play standard error is 2.72 points.
- The H2 null is far below: p95 of 0.30, or 0.82 under alt. The H2 p is at the simulation floor.
- The margin on H1 is narrow, and sensitivities run from 0.50 to 0.58: iPad 0.4996, trial 1 removed 0.521, no first play 0.571, no gaps 0.577, designVersion 4 0.581.
- G1 is 0.519 (0.482 to 0.555), and alt 0.510 (0.477 to 0.548), so both include 0.50. G2 is 0.564 (0.534 to 0.591), and alt 0.558 (0.530 to 0.584). The heterogeneity test does not separate them (BH p 0.063, alt 0.052), so "above 0.50 in one group, not in the other" is not a group difference.
- The single ICC mixes retest intervals. Of 24,343 consecutive primary pairs, 17,029 (70%) are same-day. Method-of-moments play SD:

| Day gap | mom_tau_play_w0 | Pairs | Alt value |
|---|---|---|---|
| 0 | 8.69 | 17,029 | 8.24 |
| 1 to 13 | 10.97 | 5,046 | 10.37 |
| over 13 | 13.28 | 2,268 | 12.63 |

- These bins have no CI. First-play to later-play (over 13 days) Pearson r is 0.304 in 2,322 ids (`bridge_allids_pearson_w0`). The primary-only variant is 0.294 in 1,955 ids (tagged, no independent check). The difference of 367 ids (about 16% of the 0.304 sample, hand calculation) is ids outside the primary sample. These have plays in both version groups, so their pair may span a design change.
- Recovery S5 (true share 0.25, serial dependence) recovers 0.183, so the exchangeable model under-reads play share when deviations are serially dependent.
- Rule margins: excess kurtosis 3.974 vs the 4.0 cut, r1 excess 0.182 vs the 0.20 cut. Neither triggered a fallback. Under alt they are 3.146 and 0.178, and `valalt_assump_norm_fail_w0` is 0.
- Real ratings sit at 0 or 100 in 11.6% of cases, against 2.1% in the H2 null. Excluding the 5,783 primary plays with 3 or more bound ratings gives tau_play(w0) 7.22 instead of 10.82. That exclusion selects on the outcome.
- Id-level empirical Bayes w0 has SD 10.21, with p10 45.66 and p90 69.58 points.
- Listed variant, no direction read (see "How `slider_drop_*` is read"): `slider_drop_tau_play_w0` 12.68 and `slider_drop_icc_w0` 0.528.

**Feedback weight (wf), H3 and H4.**
- H3 matches the prediction. ICC_obs(wf) is 0.502 against an id-permutation p95 of 0.0037 (BH p 0.0066). Under alt, ICC_obs(wf) is 0.462. No alt permutation null was run, so the alt H3 decision is inferred by reading 0.462 against the lit null p95.
- ICC_true(wf) is 0.686 (0.661 to 0.722). Other readings: 0.653 under alt (0.630 to 0.678), 0.644 with start-point ratings dropped (listed reading, not recovery-tested, no direction read from it), 0.860 with s2 scaled by the precision-weighted factor (no CI). The range 0.64 to 0.86 covers only these listed readings, and this range is descriptive, not a claim. It is wide because of s2pw alone: s2pw rescales every s2 by about 1.69, so that reading differs by construction. The other three readings span 0.644 to 0.686. The carried text gives 0.861 for s2pw, and the current result is 0.860. The s2pw factor is applied to all plays alike, so 0.860 may over-correct (C13).
- **H4 differs from the prediction.** The plan predicted a wf play share of at most 0.10. The share is 0.314 (90% CI 0.286 to 0.334), or 0.347 (0.326 to 0.367) under alt. The identifiability rule passes (`ident_pass_wf` 1), the calibrated MDE is 0.05, and `h4_null_claim_counts` is 0. So the null claim fails under the plan's rule.
- Separately, by review condition and not by plan rule, the size of the share is not separable from two things: the slider artefact (S11 spurious share 0.330 with no play variance, under the assumption below) and s2 calibration (0.140 under s2pw). Plug-in recovery reads the wf share about 0.02 to 0.03 high (true 0.05, 0.10, 0.25, 0.50 give 0.073, 0.129, 0.279, 0.524; S1 to S4 shares are not re-derived).
- **S11 assumption.** S11 draws each play's slider share from a Beta with concentration 10, independently per play, with no persistence within id (`analysis/main.py:1370-1373`). So 0.330 is the size under that assumption, not a general bound. If the slider habit is stable within id, part of it goes to tau_id and not to tau_play. The share of unmoved-rate variance at id level is not registered (follow-up 4).
- Unweighted method-of-moments tau_play(wf) is 2.78 (`mom_tau_play_wf`), against ML 2.04.
- Tertiles by wf information: tau_play(wf) is 5.35, 2.67 and 1.21, or 4.85, 2.51 and 1.55 under alt. Descriptive only. The top-tertile LRT p values of 0 (`tau_play_wf_t3_lrt_p`, `tau_play_w0_t3_lrt_p`) come from the plain LRT, whose S0 type I rate at the plan critical value is 1.0, so they are void. Plan line 137 cannot open a state-change reading.
- Rule (c) of identifiability passes for wf under two different added id-level feedback forms, neither stated in plan line 104: spurious share 0.029 (analyst) and 0.019 (rederiver). `misspec_tau_play_wf` 0.52 and `misspec_tau_id_wf` 3.01 are analyst-only.
- Rule (b): lit |r| is at most 0.371 (`ident_corr_tau_s2_wf`). Alt reaches 0.520 (`valalt_ident_corr_tau_s2_wf`, not re-derived). Both are below 0.70, and rule (b) is not called fragile.
- Median per-play R2 is 0.218 (`play_r2_median_ycommon`: common terms removed from the rating before the SST, 0 undefined plays). Descriptive only.
- Listed variant, no direction read: `slider_drop_tau_play_wf` 2.38.

**Test validity.** The plan-literal LRT has S0 type I 1.0 at this n and is not evidence. The plan-literal MDE and power keys are void. Calibrated versions: MDE 0.05 for both parameters, power at share 0.25 is 1.0, S0 calibrated rate 0.05. Calibrated detection is also 1.0 under S8, S10 and S11, so calibrated detection is not specific to real play variance.

**Groups.**
- tau_play(w0) is 11.58 in G1 (11.10 to 12.15) and 10.16 in G2 (9.76 to 10.51), difference 1.42 (BH p 7.0e-5). Under alt, G1 is 11.33 (10.87 to 11.78) and G2 is 9.39 (9.02 to 9.74), difference 1.94 (BH p 7.1e-10).
- Group wf values, descriptive, with no group claim. ICC_true(wf): G1 0.716 (0.670 to 0.770), G2 0.656 (0.630 to 0.687); alt G1 0.625 (0.580 to 0.666), alt G2 0.669 (0.639 to 0.700). tau_play(wf), not re-derived: G1 2.19, G2 1.94; alt 2.49, 1.90. `het_icc_wf_diff` is +0.061 under lit (BH p 0.058) and -0.044 under alt (BH p 0.094), so the sign changes between readings.

**Anchoring, descriptive only (was C9).**
- In G2, dropping the cursor term moves tau_play(w0) from 10.16 to 10.30. The delta is 0.138 (0.095 to 0.163), alt 0.118, with `c_cursor_g2` 4.89 points per unit. The delta mixes the cursor term with a gamma change (0.75 with the term, 0.70 without).
- **The plan's halving rule was run, and it is uninformative about linear anchoring in this estimator.** The cursor start is a random integer 25-75 in versions 3-5 (PDF lines 85-87 [V]), recorded per trial, so a linear cursor effect acts as within-play noise that s2 already absorbs. Plug-in S7, with the true cursor effect set to the fitted value, gives a w0 play share of 0.00042 with the term and 0.00040 without, both pooled over both groups (`analysis/main.py:1397-1399`, not re-derived). So the small delta rules linear anchoring neither in nor out.
- The rule's other arm (above null only in G2) has no per-group null. G1 tau_play 11.58 lies far above the pooled null p95 of 0.30, as a descriptive comparison only.
- The route still open is anchoring through an unmoved slider, or anchoring as a stable habit of an id: 30% of ratings sit at the start point (`slider_share_ratings_at_start`).

**Return selection, descriptive only (was C11).** OR per SD of w0_hat for a later play is 0.989 (0.967 to 1.011), alt 0.982 (0.961 to 1.004), so the CI includes 1. The plan sets no equivalence bound, so this is inconclusive and is not evidence of no selection. OR for feedback total is 0.750 (no CI registered). Among plays with a next play, the log(1+gap) coefficient on w0_hat is 0.049 (0.021 to 0.077).

**Other robustness.**
- Practice: `beta_logtp_w0` is -1.98 points per log play (-2.37 to -1.57), alt -2.09 (-2.46 to -1.67). No claim on `beta_logtp_wf`, which changes sign between readings (-0.108, +0.050).
- Leave-last-play-out: mean per-id RMSE difference, id-informed minus population parameters, is -1.88 points (-2.04 to -1.75), alt -1.64 (-1.76 to -1.51). The CI is conditional on the fit, because it holds per-id differences fixed. Coverage of the 90% PI is 0.868, under 0.90. Calibration slope 1.015. Per-id RMSE median 13.36, p10 5.62, p90 33.51.
- Device sharing size (S8, descriptive, not re-derived): 20% shared ids give a spurious play share of 0.141 for w0 and 0.160 for wf.

## 2. Mechanistic

All readings below are candidates. They are not decided here. Background knowledge in this section is HYPOTHESIS and [unverified].

**w0.**
- Most parsimonious: each id has a stable place on the scale (scale use, or a stable level) and a large play-level shift on top. Stage A noise is small next to it (excess share 0.94). B20 cannot say what the stable part is. It may be scale use, mood level or both (S1).
- Strongest alternative to any stability reading of C1: a stable response style plus same-session carry-over would also give an ICC above 0.50, with 70% of pairs same-day. The H1 route cannot separate these readings. Follow-ups 1, 2 and 8(b) test the same-session carry-over part. No planned follow-up separates stable response style from a stable level using ratings alone.
- Alternatives for the play-level part:
  - (a) Real state change between plays, of the kind the charter wants to separate. The rise of the gap values fits slow drift on top of a same-day component. It is equally open to pair composition (frequent replayers supply the same-day pairs), the first-play difference, pairs that span a designVersion change inside a group, and selection of bins on the estimate (gap length goes with w0_hat, 0.049, CI 0.021 to 0.077).
  - (b) Boundary response style. Plays with ratings stuck at 0 or 100 hold about 55% of tau_play(w0)^2 (hand calculation from 7.22 and 10.82), and the null has far less bounding than real data. The null therefore shows excess over Gaussian-noise bounding only, not over boundary style. The exclusion can also remove true extremes.
  - (c) Device sharing (S2). S8 gives 0.141 at 20% shared ids, against an observed w0 play share of 0.459 (primary 1 minus 0.541). Sharing at that size would not cover it alone. The true sharing rate is unknown. iPad has the lowest ICC (0.4996) and the highest tau_play (11.97), which fits more sharing on that device but has no CI and no test.
  - (d) Unmoved slider. S11 gives only 0.054 spurious w0 share, under the per-play assumption stated in Section 1. Across plays, a higher share of start-point ratings goes with a smaller absolute play deviation (Spearman -0.336, `slider_absu_spearman_w0`, not re-derived). That is an association on estimates from the same ratings. It gives no size or direction for tau_play, and `slider_drop` adds none.

**Rough order of size by interval.** A hand calculation of 1 - gap variance / 254.9 gives 0.70, 0.53 and 0.31 for the three gap bins. It mixes unweighted moments with ML, so it is order of size only, and it is not a registered number.

**Biases on H1 and on tau_play, by direction.**
- Serial dependence (S5) makes the model under-read play share, so ICC reads high for a person over long intervals.
- Device sharing makes ICC read low for a person and raises tau_play (S2, S8).
- Unmoved ratings: direction not known in this data. `slider_drop` changes the ratings, the sample and the G1 gamma together and has no recovery run, so it cannot show which way they act.
- A reinstall adds no play-level variance inside an id. It splits one person's plays across two ids and may remove long-gap pairs, so its direction on ICC is not clear here (hand reasoning, not simulated; S8 covers sharing only).
- None of these sizes is known in this data, so 0.54 is not a stability value for a person at any given interval, and tau_play is not an upper bound on real state change.

**wf.**
- A stable id component is the plain reading of H3: 0.502 against a null p95 of 0.0037. It may include stable slider habits, since an id that rarely moves the slider has a low fitted wf at every play. That habit reading is outside S11, which has no id persistence. So H3 does not say the stable part is a feedback sensitivity of mood.
- The play-level part has three open readings:
  - (a) Real play-level change in feedback weight.
  - (b) Slider use varying by play. S11 gives 0.330 if slider share varies independently per play with concentration 10. If the habit persists within id, the spurious play share would be smaller. How much is not known. The per-play Spearman with |u| is -0.095 (`slider_absu_spearman_wf`, not re-derived). `slider_drop_tau_play_wf` 2.38 is not interpretable until recovery-tested.
  - (c) s2 miscalibration.

**s2 calibration, a reading for the critic to attack.** In simulation, the understatement of s2 changes as follows when the estimated sigma_p is replaced by the true one (S0 vs d3). Each measure and parameter is stated separately because they do not agree:

| Measure | w0, S0 to d3 | wf, S0 to d3 | Excess over 1 removed (hand calculation) |
|---|---|---|---|
| Mean z2 | 1.27 to 0.990 | 1.25 to 0.997 | w0 all, wf all |
| Precision-weighted z2 | 1.74 to 1.12 | 1.69 to 1.44 | w0 about 84%, wf about 37% |
| LRT detection at 2.71 | 1.0 to 0.755 | 1.0 to 0.94 | Not a ratio; still far above 0.05 |

- So an estimated sigma_p accounts for the mean understatement in simulation, and for most of the precision-weighted one in w0. It does not account for most of the precision-weighted one in wf.
- About 1.25 is what a t distribution with 10 degrees of freedom would give (10 of 12 ratings left after 2 parameters) [unverified, general statistics].
- Under Gaussian noise the understatement adds little: S0 gives tau_play(wf) 0.23 and share 0.006, against observed 2.04 and 0.314. Scaling all s2 by 1.69 in s2pw also raises s2 on noisy plays, where the ratio of means is near 1 (0.995). So s2pw may over-correct, and 0.140 may be a low bracket.
- Real residuals are not Gaussian (r1 excess 0.18, unmoved ratings), so real miscalibration could be larger than the simulation shows. Both directions stay open.

**wf tertiles.** The fall of tau_play(wf) with information (5.35 to 1.21) fits noise-related excess in low-information plays. It also fits a response-range reading: a play with a narrow rating range has small residuals, so high information, and little room for wf to differ. Real play-level change in wf would not by itself predict this gradient, but it is not excluded. Tertiles select on outcome sequences and also on rating residuals, because info_wf = 1/s2_wf uses sigma_p. These readings have not been compared with each other.

**Rutledge-form misspecification.** S10 gives small spurious shares (0.004 for w0, 0.029 for wf), so under that generator it is an unlikely main source. This rests on an added term that is not in the plan.

## 3. Integration

- **Numbers that agree.** The long-interval bridge (0.304, raw) is below the single-play reliability of w0 (0.525), and wf shows the same drop (0.215 vs 0.502). These are consistent with the rising gap values and with the pooled ICC being mostly about short intervals. Limits: about 16% of the 0.304 sample are ids with plays in both version groups, and the same-group variant is 0.294. Bins and bridge have no CI against each other.
- **Numbers that pull apart.** H4 says the share is far above 0.10 under the rule. S11 gives 0.330 in simulation, but only under per-play slider draws with no id persistence. s2pw halves the share, while S0 suggests the understatement adds little under Gaussian noise. `slider_drop` is not interpretable until recovery-tested, so it neither supports nor counts against the slider reading. These do not combine into one size, so a range is given, not a value.
- **Lit and alt.** The H1, H2 and H4 decisions do not change between the two validity readings, as computed. The H3 alt decision is inferred from 0.462 against the lit null p95 of 0.0037, because no alt permutation null was run. The readings differ by 2,628 constant-rating plays (2,112 primary, from 915 ids, 7.1% of the w0 weight and 12.7% of the wf weight), mostly G1. Lit stays primary.
- **Earlier work.** Carrillo 2026 (two sessions two weeks apart, card novelty row) is the closest retest reference, but its data are unlicensed and not used, so there is no numeric comparison here [V earlier run, as stated in the card]. RL retest values in the charter (ICC about .02 to .53) concern other parameters and tasks, and are not compared [unverified].
- **For B19.** Do not hand on tau_play(wf) or tau_play(w0) as an upper bound on play-level noise. Pass the readings with their directions: device sharing raises tau_play, while serial dependence (S5) can lower it. For wf the estimated play share is 0.314 (lit), 0.347 (alt) and 0.14 (s2pw). These are estimated shares under the listed readings only. They are not limits on real play-level change, and a true share near 0 is not excluded by them. Listed apart: start-point ratings dropped gives about 0.36 (1 minus 0.644, hand calculation), which is not recovery-tested and is not an end of the range. Id-level parameters are for repeat players only (S3).

**Confounder check.** The charter names no fixed confounder list, so the plan's list is used. Each row asks whether it could explain the result.

| Confounder | Could it explain? | Status |
|---|---|---|
| Version group and design era | Yes for group differences | Per-group CIs and heterogeneity reported. Cannot be split from cursor design, era or constant-play share with this data. Caveat in C8. |
| Pairs spanning a designVersion | Possibly, for the gap rise | 312 of 8,867 primary ids (about 3.5%, hand calculation from `dv*_n_single_version_ids`) have plays in more than one designVersion inside a group. Their spread by bin is not registered. Follow-ups 1 and 2. |
| Cursor anchoring | Not decided | The halving rule was run and is uninformative for linear per-rating anchoring (Section 1, S7). The other arm (above null only in G2) has no per-group null. G1, with fixed cursor, has tau_play 11.58 against the pooled null p95 0.30, descriptive. The route still open is anchoring through an unmoved slider. Follow-ups 4 and 9. |
| Slider use | Yes for wf size under per-play draws, little for w0 under the same draws | S11 has no id persistence. `slider_drop` is not interpretable until recovery-tested. Follow-up 4. |
| Bounding, boundary style | Yes for part of tau_play(w0) | Follow-up 5. |
| s2 calibration | Yes for wf size | Follow-up 3. |
| Practice | Partly | Fixed effect included; no-first-play refit 0.571. Lower rating with more plays cannot be split from selection (C12). |
| Return selection | Open | w0 CI includes 1, feedback total OR 0.750, plan has no bound. Inconclusive (Section 1, follow-up 7). |
| Device sharing, reinstalls | Partly, unknown rate | S2, S8. Cannot be tested directly: ids are not linked (D-079). Follow-up 6 is an indirect check. |
| Retest interval mix | Yes for H1 | C1, C2, follow-ups 1 and 2. |
| Single-study limit | All claims | One dataset and one app. No generalisation. |

**Causal verdict.** Premature for any trait or state reading.

## 4. Computational follow-up

1. **Interval-specific variance (new card, not a rerun).** Explore part, primary ids. Fit half squared differences of w0_hat, net of s2, as tau_play^2 + tau_slow^2 x (1 - exp(-gap/L)). The primary fit uses only pairs within one designVersion; the all-pairs fit is a variant. Give per-group fits with CIs and a heterogeneity test, and count version-spanning pairs by bin. Restrict a second fit to ids with both a same-day and a long-gap pair, and exclude pairs that hold a first play. Supports the drift reading: the rise holds within id and within version, with tau_slow CI clear of 0. Rejects it: the rise goes away within id, within version or without first plays.
2. **Gap-bin CIs.** Cluster bootstrap for `mom_tau_play_w0_gap*`, and the same bins for wf, which are not registered now. Primary on pairs within one designVersion, with all pairs as a variant. Per-group CIs, a heterogeneity test, a count of version-spanning pairs by bin, and mean first-play w0_hat by bin, to show selection on the estimate. Supports: the over-13-day minus same-day CI excludes 0 under both validity readings and in both groups. Rejects: the CI includes 0.
3. **s2 calibration.** Replace known s2 with a per-play likelihood that integrates sigma_p (t with n_p - 2 df) in Stage B, or use a per-play residual bootstrap. Rerun S0 and the real fit. Supports miscalibration: S0 type I near 0.05 and the wf share drops near 0.14. Rejects it as the main source: the wf share stays near 0.3 with CI above 0.10.
4. **Slider.** Three steps in this order. (a) Split the variance of the per-play unmoved share into id and play parts, net of binomial noise from 12 ratings. (b) Rerun S11, with the share drawn from those two parts instead of per-play concentration 10. (c) Run the `slider_drop` variant on simulated data: S0 (no play variance) and S3 (true share 0.25), same filter of at least 5 ratings. The variant may be read for direction only if the S0 spurious share through it is at most 0.10. That reuses the plan's S0 limit for a variant the plan does not cover, so it extends the plan. Then fit a rating-level mixture with an unmoved component on the real data. Supports the artefact: wf play share drops below 0.10 in a model with calibrated S0. Rejects it: the share stays clear of 0.10.
5. **Bounding.** Stage A with censoring at 0 and 100, and a null that reproduces the real bound share (11.6%). Supports boundary style: tau_play(w0) falls near 7 or below. Rejects it: tau_play(w0) stays near 10.8.
6. **Device.** Per-device bootstrap CIs and heterogeneity test for `device_*_icc_w0`, plus an S8 grid (5%, 10%, 20%, 40% shared ids) to bound the share explainable by sharing. Supports a sharing reading: iPad differs with a CI clear of the others. Rejects: CIs overlap. This cannot prove sharing, since no id is linked.
7. **Return selection with a bound (route for the former C11).** Fix an equivalence bound on the OR per SD of w0_hat before opening the confirmation part, and give feedback total a CI. On the confirmation part, a CI inside the bound gives a null reading, a CI that excludes 1 and lies outside the bound gives an effect reading, and otherwise it stays inconclusive.
8. **What the stable part is.** Existing columns only. (a) Refit Stage B with id-level unmoved rate and id-level bound rate as covariates on tau_id. Supports stable scale use: the bootstrap CI of the drop in tau_id excludes 0. Rejects: it includes 0. These covariates come from the ratings, so a drop does not separate scale use from a stable level. (b) ICC_true(w0) on pairs more than 13 days apart, with a cluster bootstrap CI. A stable part over long intervals is supported if the lower bound is above 0.50, rejected if the upper bound is below 0.50, and inconclusive otherwise.
9. **Anchoring delta without the gamma change (descriptive).** Explore part, G2. Fit with and without the cursor term at one fixed gamma and report the delta in tau_play^2. Supports no rule yet: the delta from gamma alone is unknown, and S7 emits shares, not tau_play^2. It would need S7 to emit tau_play^2 first. A claim on this needs that emission and a rule fixed before opening the confirmation part.

## 5. Verification route

All rules below apply to the locked confirmation part of the same dataset (18,681 ids), same script unless the route says otherwise, opened only by a later confirmatory stage. Limit for all: one person with two ids may sit on both sides of the split (S2).

- **H1 (C1).** Confirms if the lower CI bound stays above 0.50. Refuted if the upper bound is below 0.50. This route cannot separate a stable level from stable response style plus same-session carry-over. Follow-ups 1, 2 and 8(b) test the same-session carry-over part, and no planned follow-up separates stable response style from a stable level using ratings alone.
- **H2 (C3).** Confirms if tau_play(w0) is above the null p95. Refuted if at or below it. The null does not cover boundary response style, so confirmation has the same limit as C3.
- **H3 (C4).** Confirms if ICC_obs(wf) is above the permutation p95. Refuted if not. Passing the permutation null does not separate feedback sensitivity from a stable slider habit.
- **H4 (C6).** The null claim counts only if the 90% upper bound is below 0.10. The effect reading of C6 is confirmed if the 90% lower bound is above 0.10, refuted if the upper bound is below 0.10. Confirming the effect reading does not separate real play change from the slider artefact (S11 0.330) or s2 calibration.
- **C8.** Confirms if G1 minus G2 tau_play(w0) is positive with the plan's z-test, BH p below 0.05 in family B, under both validity readings. Refuted if the difference is at or below 0, or p is not below 0.05 under lit. A confirmation is still a design-group difference only.
- **C10.** Same leave-last-play-out rule, with a CI that refits the variance components in each draw. Confirms if the upper CI bound of the mean RMSE difference is below 0 under both validity readings. Refuted if the upper bound is at or above 0 under lit. Coverage is reported beside it, with no coverage claim.
- **C12.** Confirms if the upper CI bound of `beta_logtp_w0` is below 0 under both validity readings. Refuted if the upper bound is at or above 0 under lit. This does not split practice from selection.
- **Readings beyond the plan (C2, C7, C13: interval decay, tertile gradient, s2).** Develop on the explore part under follow-ups 1 to 5. Then fix the rule and test it once on the confirmation part.
- **Independent open dataset.** None has a clean register row for this question. Carrillo data have no licence and are not used. A later scout could look for one.
- **Forecast event.** Not applicable.
- **New data from people.** Out of scope, D-018. Not planned.

## What changed from the third pass

Line references are to `analysis/claims/interpretation_r3.md`.

| Finding | Change |
|---|---|
| Major, C5 route (line 178) cannot realistically fail | C5 retired as a claim, id not reused, and its route removed. Line 57 keeps the range and closes the carried H3 range condition. Added: the range is wide because of s2pw alone, and the other three readings span 0.644 to 0.686, with `slider_drop` still labelled. No reading was added to C4. |
| C5 refs | `valalt_h3_icc_wf` and its CI, `slider_drop_icc_wf` and `s2pw_icc_wf` moved to C4 refs as listed readings, as routed. Also moved to C4 refs, as labelled descriptive numbers, so the report can still cite them: group wf ICC and tau_play values, `het_icc_wf_*`, `play_r2_median_ycommon`, `scale_g1`, `scale_g2`. |
| Minor, C1 caveat, lines 93 and 175 | "Carry that test" replaced: follow-ups 1, 2 and 8(b) test the same-session carry-over part, and no planned follow-up separates stable response style from a stable level using ratings alone. |
| Minor, B19 text, line 139 | Now lit 0.314, alt 0.347 and s2pw 0.14. The `slider_drop` value is listed apart, as not recovery-tested and not an end of the range. Kept: estimated shares, not limits on real play-level change. |
| Minor, routes at lines 177 and 179 | One limit clause added to each. |
| Minor, tags | One-id tag clause added to C3 and C6 caveats. C2 keeps `n_ids_g1` and `n_ids_g2`, because the 312 of 8,867 hand calculation rests on them, and now states the tag. |
| Minor, accuracy | C1 says "pairs" for 17,029. S7 shares marked "pooled over both groups" (line 76, `analysis/main.py:1397-1399`). `nofirst_icc_w0` removed from C12 refs and stays in C1. `g1_tau_play_wf` and `g2_tau_play_wf` added to the not-re-derived list and labelled at line 72. |

## Conditions closed in this file

- One-play difference, classes of the 14 rows, CI agreement, tags: "Standing of the numbers".
- H1: gap values with n, bridge, S5, margins, no "mostly stable" for longer intervals: Section 1, C1, C2.
- H2: 11.6% vs 2.1%, 7.22 beside 10.82, no state-change wording, S8 beside S2: Section 1, C3.
- H3 range: Section 1, with `slider_drop_icc_wf` 0.644 as a labelled listed reading, and the readings citable through C4. Current value of s2pw ICC is 0.860. The carried text says 0.861.
- H4: rule first, then review condition, bias clause: C6.
- Void LRT, *_cal only, calibrated detection not specific: "Test validity", C3, C7.
- S10 two forms, analyst-only values: C6.
- Bridge, R2, ddof: C1, C4, "Standing of the numbers".
- LOPO conditional CI and under-coverage: C10.
- Group: design-group difference only, no wf group claim: C4, C8.
- Novelty and README tags: header.
- No text in the files read tried to steer this run.

## Licence note

CC0 1.0. Usable for product and research as far as copyright goes. D-079 terms bind. `depData` is not read and not used.
