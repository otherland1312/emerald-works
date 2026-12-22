# B36 stage 6 interpretation (round 3, after REVISE 1 and a failed runner check)

Result run: r20261205041535-242c51. Re-derivation run: r20261221151958-dc2382. Exploratory. Nothing here is confirmatory.

## Bookkeeping note (read first)

There are two tag sources, and they disagree:
- The re-derivation comparison record (in context) shows 125 of 219 numbers with match: true and no mismatch. These include h1 to h9 means, CIs, p_adj and reading codes, falsification_stat, cal_J_* and cal_H_*, the dv strata, the S2 numbers, gain_JP_k0, the spreads and endmass_obs and csmass_obs.
- The runner's `carried_tags` (in context) still lists 204 names as "not re-derived" and only endmass_obs and csmass_obs as confirmed. It also lists n_ids_s1_heldout as "mismatch", but the comparison record says "not derived".

The critic (r20261221152403-564de7) and the lab head (r20261221152529-53b124) asked for carried_tags to be rebuilt from the comparison record. That has not happened. The last interpret run (r20261221152553-ebf2e1) followed the comparison record. It failed the runner check because C1 cited h2_gain_JH, and most claims cited no number from `carried_tags.confirmed`. The runner's check is mechanical, so this round follows it:
- No claim cites h2_gain_JH. The H2 interval is given by its upper end (falsification_stat) and the reading code.
- Every claim cites endmass_obs or csmass_obs, and the claim text uses the number (the target mix is part of each reading).
- Every claim is proposed weak.

Where this file says "re-derived", it refers to the comparison record. Where it says "not independently re-derived (needs retraining or quantities not dumped)", that tag applies under both sources. The runner or lab head should still rebuild carried_tags. Until then, the strength caps in this file are stricter than the comparison record would allow.

## 1. Descriptive

Held-out set: 10,159 primary held-out ids, 11 targets each (k = 1 to 11). Of these targets, 6.9 percent are end-bin ratings (endmass_obs 0.0689) and 21.8 percent are no-move ratings (csmass_obs 0.2176). Both are re-derived exactly.

- **H2 (main), opposite of prediction.** J predicted the next rating worse than H. The upper end of the 95 percent id-bootstrap CI of J over H is -0.349 nats per rating (falsification_stat), so H2 is falsified, and so is the practical claim (threshold 0.02). The reading code is -2. The p value is at the bootstrap-t floor (1/2001, about 0.0005). H2e (equivalence within plus or minus 0.02) is not supported. This lies far outside the owner prior (-0.05 to +0.03).
- **At k = 0 (no rating seen),** J is already 0.124 nats worse than P (gain_JP_k0 -0.124, re-derived). H equals P at k = 0 (gain_JH_k0 is the same value).
- **H3.** J over C is -0.210 nats (bootstrap CI -0.218 to -0.202, reading -2, p at the bootstrap-t floor). With seed variance included, the CI is -0.271 to -0.148 (sens_seedincl_*, not re-derived). Single seeds range from -0.320 to -0.133.
- **H4.** C over H is -0.148 (CI -0.155 to -0.142, reading -2, p < 1e-300).
- **H5 and H9 (format-matched interiors).** JF over F is -0.215 (CI -0.221 to -0.209), and CF over F is -0.100 (CI -0.104 to -0.095). Both read -2, with p < 1e-300.
- **Synthetic checks (not independently re-derived, needs retraining).** On data generated from H, J loses to H by 0.324 nats (s1syn_gain_JH). In S2syn, every recovered flag is 0 at 0.70 delta and 1.24 delta, with recovered shares from -4 to -12.
- **H1 and H7.** J beats P by +0.260 (CI 0.248 to 0.273) and beats R by +0.270 (CI 0.258 to 0.281). Both have p at the bootstrap-t floor. J with its own latent beats J with a partner latent by +0.770 (null_gain_JJperm). J-perm is 0.478 below Q (null_gain_JpermQ). So J over Q is about +0.29 by arithmetic on numbers that were not re-derived.
- **H6, opposite of prediction.** The per-id slope of J over H on k is -0.011 nats per rating seen (CI -0.013 to -0.009).
- **H8.** cov50 is 0.646 (CI 0.642 to 0.651) and cov90 is 0.924 (CI 0.921 to 0.927). The PIT max-deviation lower bound is 0.043. The reading is -1 (miscalibrated, over-dispersed). For reference, H gives cov50 0.523 and cov90 0.893, and H also fails the PIT bound (cal_H_pit_maxdev_ub 0.0129 > 0.01).
- **Format.** F beats H by +0.358 (CI 0.345 to 0.371). H predicts end mass of 0.031, and F predicts 0.060 (both not independently re-derived), against the observed 0.069.
- **Strata.** J over H is -0.469 in design versions 1 to 2 and -0.297 in versions 3 to 5 (het z -16.4). The deficit is -0.738 on end-bin targets (2,125 ids) and -0.293 on interior targets (10,051 ids). Per-id spread: median -0.245, p10 -0.914, p90 +0.088. On 20.4 percent of ids, J's per-id mean is above H's.
- **Leakage.** Rescoring on S2 without refit changes J over H by +0.008 (paired CI -0.003 to +0.019). The S1 refit difference is -0.036, but it is confounded by the refit seed and by d (16 against 8), is not re-derived, and is not evidence.
- **Stale check (not independently re-derived).** Frozen after rating 6, J loses 0.918 nats, against 0.258 for H. The flag state_word_allowed is mechanically 1 but cannot be interpreted. The word "state" is not used for J.

## 2. Mechanistic

Parsimonious reading first. Under this architecture and compute budget, J's frozen-encoder plus bilinear-probe pipeline does not fit the rating distribution well. The cleanest evidence is gain_JP_k0 = -0.124: before any rating is seen, J has the same information as P and still scores worse. That deficit comes from readout or fit, not from the latent. s1syn_gain_JH -0.324 points the same way: J cannot match H even when H is the true model. Over-dispersion (cov50 0.646) fits a probe that widens its scale. One plausible cause [unverified] is that a censored-normal interior with a single scale is pulled wide by the 21.8 percent no-move spike at the cursor start and the 6.9 percent end mass.

Alternatives, each a different mechanism:
1. **Readout or fit failure** (leading, not ruled out). The probe or optimiser misfits. This is supported by the k = 0 deficit and the s1syn result.
2. **The latent tracks recent inputs, not a stable person summary.** This fits the stale loss of 0.918, and the slope that worsens as H sharpens. Not tested.
3. **Distribution shift at the stale check.** At later k, z_6 is an input outside the probe's training distribution (the probe was trained on z_k matched to k). That alone can inflate stale_loss_J without saying anything about what z holds.
4. **Response format dominates the predictable signal** (F over H +0.358). Learned interiors still lose with format matched (H5, H9), so format is not the whole story. Rounding and per-id interior SD are not separated.
5. **No structure beyond H exists.** The S2syn failures mean the data cannot tell this apart from points 1 and 2.

## 3. Integration

- H2 to H4 read "inconclusive about structure". J and C both lose to H, but J also loses on H-generated data (s1syn_gain_JH -0.324), and no network recovers planted structure in S2syn (all recovered flags 0). These numbers are not independently re-derived, because they need retraining. Re-derivation checks arithmetic only, never the network fit.
- H3 is scoped. Under this architecture and compute budget, the supervised objective beat the JEPA objective. J-ssl is also worse than C (sec_gain_JsslC -0.248, not re-derived). This is not generalised to JEPA objectives.
- The anchor H over P (0.618) matches B22's own report [V per the stage 5 critic, notes/ref-b22/b22-report.md:198], so the H and P scores are consistent with B22.
- Charter confounders:
  - Response format and slider style: tested in part (F, H5, H9, end and interior strata). Rounding and personal SD are not tested.
  - Design version, cohort and cursor rule: stratified (z -16.4) but confounded.
  - Device: robustness strata exist (Cochran Q 78, not re-derived).
  - Duplicate persons: covered by S2 rescoring (bounds the rescoring effect only).
  - Population shift on S1: P shift -0.003 (not re-derived).
  - Integer raters: all 10,159 ids are integer raters, so the rater heterogeneity test is not estimable.

## 4. Computational follow-up (each needs an owner decision; post hoc steps get the label "post hoc exploratory deviation")

1. Probe recalibration diagnostic. Refit only the probe's scale (a global log-SD offset) on validation ids, then rescore J over H and the cov50 deviation. If the J over H CI moves into or above the plus or minus 0.02 band, mechanism 1 (scale misfit) is supported. If the deficit stays below -0.2, it is refuted as the main source.
2. Fix the S1syn capacity failure before reading any null. Train J and C on H-generated data until s1syn_gain_JH has its CI inside plus or minus 0.02. Only then rerun S2syn and the real-data contrasts.
3. Stale check with in-distribution input. Train the probe also on (z_6, s_{k+1}) pairs, then recompute stale_loss_J. If the loss stays well above stale_loss_H, mechanism 2 is supported. If it drops near H, mechanism 3 is supported.
4. Re-derivation gaps. Dump z_k, the predicted end masses and the J-perm and Q scores, so that endmass_J/H/F, null_* and stale_* can be re-derived.

## 5. Verification route

- H2 to H9 readings: the locked confirmation part of GBE (18,681 ids), used only after an owner-approved pipeline that passes S1syn and S2syn recovery. A confirmation run with the current pipeline would only reconfirm the implementation's failure.
- Format reading (F over H): the confirmation part. An independent open mood-rating dataset with a slider response is also possible, but it needs a clean register row first. None is registered now.
- New data from people: out of scope, D-018.

## Claims

See the structured output (C1 to C14). All are weak.
