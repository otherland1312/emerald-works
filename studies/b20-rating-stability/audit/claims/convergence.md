# Convergence, labB-b20 (card B20), stage 7

Exploratory. Nothing here is a confirmatory result, and it does not say that H1 to H4 are true. No claim is re-interpreted and no new claim is made. All values come from the current result (run r20261110134010-c02de9) and the re-derivation record (run r20261110134822-704909, `reviews/725/rederive.py`). Hand calculations are marked. Code facts come from an earlier convergence round, where I read `analysis/main.py:1256-1295` and `1744-1868` [V earlier run]. The analyst handoff says the newer changes only append values at the end of `boot_compute` and `ctx_points`. I did not read the body of `est`, `stageB_pair` or `rederive.py`.

Data: GBE, Zenodo record 4421847 v4, explore part only. CC0 1.0, commercial use allowed (card text and D-134 as quoted there, [V earlier run]). D-079 terms still bind: no re-identification, no linking.

Changes from the last convergence round: the run id now points to the current result, C14 (new, the wf excess share above noise) is checked and listed, and the values were re-read from the current result. None of the C1, C4 or C10 values I cite changed.

## Step 1: the shared conclusion

**Shared conclusion.** Among repeat players in the GBE explore part, the fitted feedback-only parameters carry a stable id-level part across plays. This holds over a mix of intervals dominated by same-day replays, and the part is not shown to be mood.

**Contributing claims:** C1, C4, C10.

- C1 supports it for rating level w0: ICC_true(w0) 0.541 (0.518 to 0.562).
- C4 supports it for wf: ICC_obs(wf) 0.502 against an id-permutation p95 of 0.0037.
- C10 supports it for w0 and wf together: id parameters from earlier plays lower last-play RMSE by a mean of 1.88 points (2.04 to 1.75 lower). C10 does not separate w0 from wf.

**Claims left out, and why:**

| Claim | Why it is not contributing |
|---|---|
| C3, C6, C14 | They answer the other half of the question: play-level variation and how much of it lies above noise. None supports a stable part. All three are arithmetic neighbours of C1 and C4 from the same variance model. C6's share is 1 - ICC_true(wf). C1's ICC has C3's tau_play in its denominator. C14's 0.461 is h4_tau_play_wf^2/(h4_tau_play_wf^2 + median_s_wf^2), built from the same fit as C4. Counting them would count one fit twice. |
| C2, C7, C13 | HYPOTHESIS claims. C2 and C7 limit the conclusion. C13 is about s2 calibration. |
| C8 | A design-group difference in tau_play(w0). It makes no statement on a stable part. |
| C12 | Mean level across plays. The ICC model already holds this term fixed. |

A wider sentence, "stable part plus a play-level remainder above noise", would not meet the rule. C10 says nothing on the remainder, and C3, C6 and C14 say nothing on the stable part. For wf, the size of the remainder is also not separable from the slider artefact and s2 calibration (C6, C14). So I keep the narrower sentence.

## Step 2: independence

| Label | Answer | Evidence |
|---|---|---|
| shared_subjects | true | All three use `subjData.tsv`, explore part, unit `id`, in the same primary sample: `n_ids_primary` 8,867 for C1 and C4, `n_ids_lopo` 8,867 for C10. C10's earlier and last plays are plays of those same ids. |
| shared_code | true | All three come from `analysis/main.py`. `perm_compute` (main.py:1256-1268) returns the w0 and wf null values from one call. `boot_compute` (main.py:1278-1290) gives `icc_w0` and `icc_wf` from one bootstrap draw, and its field list includes `lopo_drmse` (main.py:1271-1275). Stage A gives w0_hat and wf_hat together. C10's `lopo_eb` (main.py:1744-1758) uses the same Stage A form and the same `est` route, with last plays left out. Line numbers are from an earlier read [V earlier run]. |
| shared_confounding | true | The same structures act on all three: stable scale use and cursor anchoring (S1), device sharing and reinstalls (S2), repeat-player and upload selection (S3), the version groups G1 and G2, and the same-day share of pairs (17,029 of 24,343, about 70%, hand calculation). |

The five tests from the task:

1. **One analysis chosen to explain another:** I see no sign of this. H1 and H3 are separate hypotheses, and leave-last-play-out is a listed robustness check in the plan.
2. **Shared confounding structure:** yes, as in the table.
3. **One measure a direct product of another:** partly. C10's predictions are built from empirical Bayes id effects, shrunk with tau_id and tau_play from the same kind of variance model (main.py:1752-1757). So a non-zero tau_id favours C10 in advance, and C10 mainly confirms it on left-out ratings. Holding out the last play does give it a different target from C1 and C4. C1 and C4 are two outcomes of one per-play regression.
4. **Shared subjects:** yes.
5. **Shared code:** yes.

The agreement between `main.py` and `reviews/725/rederive.py` is a code check, not a second source. It uses the same explore data, and the draws appear largely shared (an inference from the carried condition).

## Step 3: the upgrade rule

Shared subjects and shared code are both true, so the rule allows no upgrade. No separate dataset or cohort exists in this project.

- **Original strength:** weak for C1, C4 and C10 (ledger rule: exploratory, cites numbers that were not re-derived).
- **Proposed strength:** weak.
- **upgrade_justified:** false.

The three claims are one finding seen three ways in one dataset. They are not three lines of evidence.

## Step 4: dissenting signals

No claim or number points to the absence of a stable id-level part. The signals below limit its size, its scope or its meaning, or they are failed checks. I list every one because the rule asks for it, and none is dropped for being small.

### Against the size or scope of the stable part

| Claim | Signal |
|---|---|
| C1 | `g1_icc_w0` CI 0.482 to 0.555 (alt 0.477 to 0.548) includes the plan's 0.50 cut, so G1 does not clear the H1 cut. Its lower bound is still far above the pooled id-permutation p95 of 0.0043. |
| C1 | `device_iPad_icc_w0` 0.4996 (no CI) is below 0.50. |
| C1 | `het_icc_w0_p_adj` 0.063 (alt 0.052): the test does not separate G1 from G2, so the gap between the G1 and G2 CIs cannot be read as a group difference. |
| C1 | `mom_tau_play_w0_gap0` 8.69, `gap1_13` 10.97, `gap14plus` 13.28: play SD is larger at longer gaps, so the pooled ICC does not carry over to longer intervals. The bins have no CI. |
| C1 | `bridge_allids_pearson_w0` 0.304 (2,322 ids) against `h1_icc_obs_w0` 0.525: same direction, much smaller at over 13 days. |
| C1 | `rec_s5_share_med_w0` 0.183 for a true share of 0.25: under serial dependence the model under-reads play share, so the ICC reads high. Not re-derived. |
| C1 | `assump_norm_w0_play_exkurt` 3.974 vs cut 4.0 and `assump_r1_excess` 0.182 vs cut 0.20 (alt 3.146, 0.178): the method choice sits near fixed rules, and no ICC is reported under the fallback. |
| C2 | HYPOTHESIS: play-to-play differences may grow with retest interval. If that holds, the stable part is smaller at long intervals. `bridge_allids_pearson_wf` 0.215 against `h3_icc_obs_wf` 0.502 shows the same pattern for wf, descriptive only. |
| C3 | `h2_tau_play_w0` 10.82 is close to `tau_id_w0` 11.74, so play-level variance is about 46% of true w0 variance (1 - 0.541, hand calculation). "Stable part" must not be read as "mostly stable". |
| C10 | `lopo_cov90` 0.868 (alt 0.864) is under 0.90, and the CI holds per-id differences fixed, so it is too narrow. |
| C10 | `lopo_rmse_id_p90` 33.51 against median 13.36 and p10 5.62: prediction error is large for some ids. The last play is often same-day, so C10 does not test long intervals. |
| C10 | `valalt_lopo_drmse_mean` -1.64 against -1.88: the size depends on the validity reading. The direction holds (alt CI -1.76 to -1.51). |

### Against wf specifically

| Claim | Signal |
|---|---|
| C4 | `valalt_h3_icc_obs_wf` 0.462 is read against the lit null, because no alt permutation null exists. The alt H3 decision is inferred, not computed. |
| C4 | `het_icc_wf_diff` changes sign between readings (+0.061 lit, -0.044 alt; BH p 0.058, 0.094), so wf has no stable group pattern. |
| C4 | ICC_true(wf) runs from `slider_drop_icc_wf` 0.644 to `s2pw_icc_wf` 0.860 (lit 0.686, alt 0.653). s2pw has no CI, and slider_drop is not recovery-tested. |
| C4 | `null_perm_icc_obs_wf_p95` 0.0037: the id permutation removes all id-level structure, including stable scale, device and slider habits, so passing it does not name the source. A stable slider habit could give a stable low wf. |
| C6 | MISMATCH with prediction: H4 predicted a wf play share of at most 0.10, and the null claim fails under the plan's rule (0.314, 90% CI 0.286 to 0.334; alt 0.347, 0.326 to 0.367; `h4_p_equiv_adj` 1.0). The stable share of wf falls short of the predicted level. |
| C6 | `rec_s11_share_med_wf` 0.330 and `s2pw_play_share_wf` 0.140: by review condition and not by plan rule, the size of the wf play share cannot be separated from the slider artefact and s2 calibration. |
| C6 | `mom_tau_play_wf` 2.78 against `h4_tau_play_wf` 2.04: the two estimators differ. For w0 the difference goes the other way (`mom_tau_play_w0` 9.71 against 10.82). |
| C6 | `slider_drop_tau_play_wf` 2.38 is higher than 2.04, not lower. It is a listed variant, not recovery-tested, and no direction is read from it. |
| C14 | `h4_excess_share_wf` 0.461 (CI 0.432 to 0.481; alt 0.457) against `h2_excess_share_w0` 0.941: at a median-precision play, a little over half of the within-id play-to-play wf variance is estimation noise (hand reading of 1 - 0.461). This is far more than for w0. |
| C14 | `s2pw_excess_share_wf` 0.138 (no CI) against `s2infl_excess_share_wf` 0.464 and the plain 0.461: the wf excess share depends strongly on s2 calibration. The CI covers sampling only. |
| C14 | The CI bounds of `h4_excess_share_wf`, all `valalt_h4_excess_share_wf*` values, and the CI of `h2_excess_share_w0` are not re-derived. Only the point value 0.461 is rebuilt by hand from re-derived `h4_tau_play_wf` and `median_s_wf`. |
| C7 | `tau_play_wf_t1` 5.35, `t2` 2.67, `t3` 1.21 (alt 4.85, 2.51, 1.55): wf play variance is not uniform across plays, so one wf ICC does not fit all plays. The sources have not been compared and no CI is registered. |
| C7 | `tau_play_wf_t3_lrt_p` and `tau_play_w0_t3_lrt_p` are 0 from the plain LRT, which has S0 type I 1.0 at this n. They are treated as void and do not count as support. |
| C13 | HYPOTHESIS: s2 miscalibration could move wf numbers in either direction. Even under true sigma, S0 detection at 2.71 stays at 0.94 (wf) and 0.755 (w0), so estimating sigma_p does not explain all of it. |

### Against the meaning of the stable part

| Claim | Signal |
|---|---|
| C1 | Strongest alternative: stable response style plus same-session carry-over would also give an ICC above 0.50. Follow-ups 1, 2 and 8(b) test only the carry-over part. Follow-up 8(a) addresses response style only in part. |
| C3 | `nullstep_real_bound_share_ratings` 0.116 against `nullstep_bound_share_ratings` 0.021, and `bounded_excl_tau_play_w0` 7.22 against 10.82: the excess is over Gaussian-noise bounding only, not over boundary response style. The exclusion selects on the outcome. |
| C3 | `rec_s8_share_med_w0` 0.141 and `rec_s8_share_med_wf` 0.160 at 20% shared ids: device sharing can create play share, and the ICC then reads low per person. Not re-derived. |
| C3 | `slider_drop_tau_play_w0` 12.68 is higher than 10.82. It is a listed variant and no direction is read from it. |
| C14 | Device sharing (S8, 0.160 for wf) would add play variance that is neither noise nor state change, so the wf excess share does not name its source. |
| C8 | `het_tau_play_w0_diff` 1.42 (alt 1.94): w0 play variance differs by design group, and cursor design, era and constant-play share are all confounded with it. |
| C10 | The target is the rating on the same scale, so stable scale use helps this prediction with no mood content (S1). |
| C12 | `ret_or_w0` 0.989, CI 0.967 to 1.011 (alt 0.982, 0.961 to 1.004), crosses 1, and the plan sets no equivalence bound. Return selection is inconclusive, so it cannot be ruled out as a source of the repeat-player result. |
| C12 | `beta_logtp_w0` -1.98 shows a mean-level drift across plays. `beta_logtp_wf` changes sign between readings (-0.108, +0.050). |

### Void plan-literal numbers

| Claim | Signal |
|---|---|
| C3 | `h2_lrt_p_w0`, `h2_mde_play_share_w0` and `recovery_power_share25_w0` are flagged void, because `rec_s0_typeI_crit271_w0` is 1.0. Only the `_cal` keys are usable. |
| C6 | `h4_lrt_p_wf`, `h4_mde_play_share_wf`, `recovery_power_share25_wf` and `h4_null_claim_counts` are flagged void. The decision rests on `h4_ci90_inside_bound` 0. |

### Failed re-derivation rows

`all_pass` is false: 125 of 139 rows match. All 14 failed rows are listed below. No row changes a decision.

| Claim | Row | Claimed vs derived | Class |
|---|---|---|---|
| C1 | `n_plays_valid` | 54,806 vs 54,807 | Count, one play |
| C1 | `n_plays_excluded` | 1 vs 0 | Count, one play |
| C1 | `n_ids_primary` | 8,867 vs 8,868 | Count, one play |
| C1 | `n_plays_primary` | 33,211 vs 33,213 | Count, one play (that id's second play leaves too) |
| C1 | `n_ids_no_gaps` | 6,423 vs 6,424 | Count, one play |
| C8 | `n_ids_g1` | 3,691 vs 3,692 | Count, one play |
| C10 | `n_ids_lopo` | 8,867 vs 8,868 | Count, one play |
| C12 | `n_plays_return` | 54,806 vs 54,807 | Count, one play |
| C2 | `bridge_pearson_w0` | 0.294 vs 0.304 | Bridge, id filter |
| C2 | `bridge_spearman_w0` | 0.303 vs 0.311 | Bridge, id filter |
| C2 | `bridge_pearson_wf` | 0.226 vs 0.215 | Bridge, id filter |
| C2 | `n_ids_bridge` | 1,955 vs 2,322 | Bridge, id filter |
| C4 | `play_r2_median` | 0.305 vs 0.218 | R2 definition; `play_r2_median_ycommon` 0.218 matches |
| C6 | `ident_corr_tau_gamma_w0` | -0.071 vs 0.013 | Likely rare gamma flips, not proven; both far below the 0.70 rule |

## Reasoning

The three claims agree in direction, but they are not independent. They use the same ids and the same script, and they share confounding structure. C10 is partly a consequence of the variance model behind C1 and C4. So the upgrade rule gives no upgrade, and the conclusion stays weak.

**What does hold up.** I checked the sensitivity fits for a stable id-level part, and all of them keep it:

- **w0 (ICC_true):** first play dropped 0.571, no gaps 0.577, mixed 0.530, id x group 0.538, gamma shifts 0.536 and 0.548, trial 1 removed 0.521, bounded excluded 0.573, slider_drop 0.528, designVersion 0.533 to 0.581, devices 0.4996 to 0.565.
- **wf (ICC_true):** first play dropped 0.734, no gaps 0.719, mixed 0.677, id x group 0.685, gamma shifts 0.711 and 0.658, trial 1 removed 0.658, bounded excluded 0.703, designVersion 0.652 to 0.740, devices 0.661 to 0.706.
- **Interval check:** the first-to-later correlations are positive for both parameters (0.304, 0.215).

These sensitivities use the same data and pipeline. They show stability to specification, not independent support, so their agreement adds nothing to the strength.

**What the conclusion does not say.** It does not say the stable part is mood or a trait. It does not say the parameters are mostly stable over longer intervals, or that play-level variation is real state change. C14 does not change this: it sizes the wf remainder above noise, and that size cannot be separated from calibration and slider artefacts. The causal verdict stays premature for any trait or state reading.

**HYPOTHESIS for a later question, not a claim.** Taken together, C1, C3, C4, C6 and C14 may describe one two-part split per parameter: a stable part plus a play-level remainder. Its balance could differ between w0 and wf and over retest interval, and for wf a large part of the within-id spread may be noise. Testing this needs a model with interval-dependent play variance and calibrated s2 on the confirmation part, and that is a new card. No claim here carries it.

**all_agreed:** false.
