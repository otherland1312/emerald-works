# B33 stage 6: interpretation into claims

Project labB-b33. Result run r20261116141002-5f22eb (analysis/main.py). Latest re-derivation r20261116225419-10f75d (reviews/1351/rederive.py), with earlier matches in r20261116180229 and r20261116191346. Exploratory phase: nothing here is a confirmatory result.

Data: GBE risk and happiness task, Dryad doi:10.5061/dryad.prr4xgxkk / Zenodo 4421847, CC0 1.0, commercial use allowed, not NC [as recorded in the card, verify file notes/verify/b33-gbe-gates.md]. Exploration part only (28,386 units). Test set: n_test = 14,171 devices (4,994 dv1-2, 9,177 dv3-5).

## Labels used throughout

- **Re-derived (point value).** Matched within plan tolerance by an independent script in r20261116225419-10f75d.
- **Re-derived from fixed-prior replicates.** h1_gain_ci_low, h1_gain_ci_high, falsification_stat, h1_p, ft_h_slope_ci_low, ft_h_slope_ci_high: re-derived under the plan.md:188 note; valid given the claimed width ratios < 1, which are not independently re-derived (refit-dependent). Both scripts use the same planned rng stream, so the match checks arithmetic, not an independent resampling choice.
- **Not independently re-derived (refit-dependent).** About 120 numbers: all width_ratio_*, all widened per-k and group CIs, all *_p_adj, verdict codes (H3 calibration, H5, H6, conditional strata), crossover k, h1_het_Q = 193 and its p.
- **Not re-derived (other).** I, I+T, I+T+RPE shares and H7/H8 gains; N(3) for k >= 1 (H4); R2, R3, R4, clim_minus_p_pooled and null_perm_minus_c_pooled were matched in r20261116180229 and r20261116191346 (union of matched sets is the re-derivation record), but not in the latest run. null_perm and climatology rest on reader choices the plan does not fix (derangement algorithm; climatology binning for continuous ratings).
- **Post hoc, exploratory, not re-derived.** rob_fmt_*, rob_intpmf_*, rob_pitx_*. Added after a stage 5 critic request, after the outcome data was known. Never primary support.
- The ledger's `carried_tags` list marks most key numbers, including the primary h1_gain_pooled. Per D-037 no claim cites h1_gain_pooled. The re-derivation `all_pass` is false (because of not-derived names, not mismatches), so the runner caps every claim at weak. All claims below are proposed weak.
- s_reward: 38.16151865 vs 38.16156340, gap 4.5e-5 against tolerance 1e-4. Passes; recorded.

## Method facts the reading depends on

- Rating timing: ratings 2 to 12 follow their trial's outcome, and rating 1 comes before any outcome [V, PDF p.4, as carried by the stage 5 critic and plan.md:52]. Event sums run to trial t; for rating 1 all sums are 0.
- Rating scale: the plan assumed integers 0..100, but 55% of plays contain non-integer ratings (chk_rating_share_nonint_plays = 0.550; 8.6% of ratings). The stage 5 continuous contingency scores a normal censored at 0 and 100 (density inside, point masses at the bounds).
- R3: plan.md line 212 still says "mapped back to integer bins"; the dated note at plan.md:213 governs (one constant n, no mapping back under the continuous contingency).
- Cursor start: always 50 in dv1-2, random 25 to 75 in dv3-5 [V, PDF p.4]. 23.1% (dv1-2) and 21.2% (dv3-5) of test ratings sit exactly at the cursor start; heaping ratios 73.0 and 73.4; 7.6% of ratings sit at 0 or 100.

## 1. Descriptive

**H1 (predicted direction, supported).** For new test devices, the individual hierarchical posterior predictive H scores the next rating better than the population predictive P. The 95% device-cluster bootstrap CI of the pooled gain is 0.617 to 0.640 nats per rating (falsification statistic 0.640 > 0; h1_p = 0.0005, the floor). The pooled estimate itself is the primary number and is tagged; it lies inside this CI. Every per-k gain is positive, from 0.444 at k = 1 to 0.739 at k = 11 (n_k_hp_excl0 = 11, refit-dependent). P's absolute log score is flat across positions, about -4.19 to -4.24 nats per rating. The EM start check moves the gain by only 3.2e-5 nats.

**Population model misfit.** Climatology C, which ignores all task events, beats P by 0.064 nats per rating (clim_minus_p_pooled). Adding per-position offsets to P barely helps (ppos_minus_p_pooled = 0.0009). So H minus C is about 0.565 nats, computed from the reported numbers, against about 0.63 for H minus P.

**H2 (predicted, supported in both forms).** The next-rating gain grows by 0.0257 nats per extra rating seen (CI 0.0238 to 0.0275, refit-dependent, p_adj 0.0005). With the target fixed at y_12, the gain grows from 0.160 at k = 1 to 0.626 at k = 10, slope 0.049 (CI 0.0465 to 0.0514, fixed-prior route). All 10 fixed-target k agree with the next-rating curve (n_k_ft_agree = 10, refit-dependent). The fixed-target growth covers both more ratings and a more recent last rating.

**Decomposition (H7, H8 and shares; not re-derived).** An intercept-and-noise-only individual model I already carries 0.835 of the H minus P gain (CI 0.829 to 0.842). Adding a time slope (I+T) brings 0.876, and adding an individual RPE weight (I+T+RPE) brings 0.942. H beats I+T by 0.078 nats (CI 0.075 to 0.081; H7). I+T+RPE beats I+T by 0.041 nats (CI 0.039 to 0.044; H8).

**Design version groups.** The gain is 0.745 (CI 0.723 to 0.765) in dv1-2 and 0.566 (0.553 to 0.579) in dv3-5, Cochran's Q = 193 (refit-dependent). The I share does not differ by group (0.842 vs 0.831, shareI_het_p = 0.105). Post hoc format split: 0.865 in plays with only integer ratings and 0.435 in plays with non-integer ratings. Within format the dv gap is about 0.096 (0.917 vs 0.821) and 0.089 (0.500 vs 0.411). Non-integer plays are 41% of dv1-2 and 63% of dv3-5 test plays.

**R9 cursor anchoring (unexpected direction).** Dropping devices with more than one rating at the cursor start (2,460 of 4,994 in dv1-2; 5,564 of 9,177 in dv3-5) does not shrink the gain; it raises it to 0.992 (CI 0.959 to 1.025) in dv1-2 and 0.778 (0.752 to 0.804) in dv3-5. Relative shrinks are -0.33 and -0.38, and the pre-set label is code 0 (not "consistent with cursor anchoring").

**H3 (predicted, supported in direction).** At k = 0 the MAP plug-in N(3) scores 1.85 nats worse than P (CI -1.92 to -1.77). Its 90% interval covers only 54.7% of first ratings and its 50% interval 17.8%, with 22.8% and 32.4% of PIT values in the lowest and highest tenth: a U-shaped PIT, the sign of an interval that is too narrow. Verdict code: fails (refit-dependent).

**H4 (direction only).** H beats N(3) at k = 1..5 by 8.02 nats per rating (CI 7.90 to 8.13, not re-derived). N(3) never crosses above P at any k, for c = 1, 3 or 10 (crossover 99). The magnitude is far beyond any plausible per-rating difference and is likely set by log-probability floor hits (1e-12, -27.6 nats). The share of N(3) scores at the floor was not registered, so I cannot report it.

**H5 and H6: fails, approximation-sensitive (cursor heaping).** H's pooled 90% coverage is 0.887 and the worst per-k deviation from 0.90 is 0.023. Still, the verdict is "fails" overall and in both groups (holds at 1 k, fails at 1 k), P fails at every k, and 18 conditional cells fail (all refit-dependent). The approximation flag is set (h5_approx_flag = 1). Post hoc, after removing ratings at the cursor start, H's PIT bins sit between 0.090 and 0.114.

**Individual spread.** 86% of devices gain (median 0.463, 10th percentile -0.063, 90th percentile 1.556 nats). 5.9% of devices have 7 or fewer of 11 ratings inside H's 90% interval, against 1.85% expected under correct calibration.

**Nulls and robustness.** The device-permutation null is strongly negative (-1.130, CI -1.166 to -1.096), also against P+pos and C, so there is no sign of leakage. R1 (timesPlayed = 1) gives 0.628, R2 (dv3-5 refit) 0.563, R3 (logit-normal) 0.913, R4 (cursor-start term) 0.644, reproduced at the planned start variance 1 and about 0.002 nats sensitive to the start variance.

## 2. Mechanistic

Most parsimonious first, then alternatives. All mechanisms are HYPOTHESIS.

1. **Stable per-device level and spread.** The individual model gains mainly because each device has its own mean rating and its own rating spread. I alone carries 0.835 of the gain, and the gain grows with more ratings as the device's level and spread become better estimated. This fits a slow mood level (trait-like or session-stable) on top of small trial-to-trial movement.
2. **Per-device response style (the strongest alternative, carried from stage 5).** The same pattern follows if devices differ in how they use the slider: scale range, bound responding, leaving the cursor at its start, integer vs fine positioning. A device-level intercept and narrow sigma absorb this just as well as a stable mood. Nothing here separates the two. The format split (integer plays 0.865 vs non-integer 0.435) and the much higher share of bound ratings in integer plays (0.127 vs 0.076, from the stage 5 critic, not a registered number) point toward response style as at least part of the gain size.
3. **Population model shape misfit.** P is a normal model for a rating distribution with heaps and bounds. C beats P by 0.064, so part of "H minus P" is H's narrow per-device sigma fitting a heaped, bounded distribution better. This explains roughly a tenth of the gain, not most of it.
4. **Outcome-linked updating (small part).** Only the RPE term is driven by random gamble outcomes. Its individual weight adds 0.041 nats over I+T. That is consistent with person-specific sensitivity to outcomes, but it is a predictive gain only. CR and EV terms depend on the person's own choices, so the H7 gap can also come from choice-linked traits. No updating mechanism is shown.
5. **R9 runs against the anchoring artefact.** If the gain were mostly devices that leave the cursor at 50, removing them should shrink the gain. It grew in both groups. Possible readings: (a) under the continuous scoring, heaped interior values get a density score that a narrow per-device sigma cannot exploit as well as devices with a consistent, spread-out but stable own level; (b) the remaining devices differ in format (more integer plays), so R9 partly selects on format; (c) devices that leave the cursor are less engaged, and their ratings are noisier around their own mean. I cannot pick among these.
6. **Cold-start plug-in under-dispersion (H3, H4).** N(3) at k = 0 uses a point estimate of person parameters with no parameter uncertainty, so its interval is too narrow, giving a U-shaped PIT and floor-hit log scores. This is the textbook reason a plug-in fails at small k [unverified as a citation; reasoning only].

## 3. Integration

- The numbers agree with each other: per-k gains all positive, the fixed-target curve agrees at every k, R1, R2 and R4 sit within about 0.07 nats of the main CI, and the permutation null is clearly negative.
- The fixed-target curve rises more steeply (0.049 per rating) than the next-rating curve (0.026). Part of the fixed-target rise is recency: at larger k the last seen rating is closer to y_12.
- R3 (0.913) is much larger than the main gain. The logit-normal likelihood scores bound ratings differently, so the size of the gain depends on how the bounds are scored. This supports reading the magnitude as likelihood-dependent.
- The design-version heterogeneity is partly consistent with rating-format composition; a dv difference of about 0.09 nats remains within each format (post hoc numbers).
- Charter confounders, checked for every group comparison (dv1-2 vs dv3-5; integer vs non-integer):
  - Cursor rule (fixed 50 vs random start): tested by R4 and R9. Neither removes the gap; R9 widens both group gains.
  - Rating format: tested post hoc. It explains about half of the dv gap.
  - Bound responding: not tested as a share of gain. Follow-up below.
  - Trial design differences between versions [V, PDF p.4 via plan.md:154]: not tested; could explain the remaining gap.
  - Population differences (age, device type, time period of the version): not tested. Version rollout is confounded with calendar time and possibly app population. Limitation.
  - First play with timesPlayed > 1 (2,782 devices): tested by R1, no change.
- Charter link: this tests the state-update link at the individual level. The result says an individual state model predicts much better than a population model, but most of that is a device-level offset and spread, not the update rule. For the person core, the practical lesson is: estimate a per-person level and spread first, add RPE sensitivity second, and never use a plug-in at small k.
- Study 1 (mood kernel to choice) is a different link (mood to choice). No overlap in the target. The Study 1 v5 soft gate stays an owner item.

## 4. Computational follow-up

1. **Where the gain comes from, by rating type.** Exploration part, no refit. Sum H minus P over ratings at 0/100, at the cursor start, and the rest, and report each share of the total. If most of the gain comes from bound and cursor-start ratings, the response-style reading gains weight; if the interior ratings carry most of it, the stable-level reading gains weight.
2. **Floor share of N(3).** Report the share of N(3) log scores at the 1e-12 floor at k = 0 and k = 1..5, and H4 recomputed with floored scores excluded. If H still beats N(3) without floor hits, the direction holds at a plausible size.
3. **Heap-aware population model.** Fit P and H with a mixture: point mass at the cursor start, point masses at 0 and 100, and a censored normal for the rest. If H minus P drops toward the I+T+RPE increment, the main gain was distribution shape; if it stays near 0.6, it is a device-level level/spread effect.
4. **Level vs style through an external anchor.** Correlate the posterior device intercept with lifeSatisfaction (a column in subjData.tsv). A clear positive link is consistent with a mood level; none is consistent with pure scale style. It still cannot rule out a shared response style across the two scales.
5. **Same device, later play.** For devices with a second play, test whether the play-1 posterior improves play-2 prediction over P. Both a stable mood and a stable style would carry over, but the gain for format-switching devices (integer in one play, non-integer in the other) would separate format from the rest.
6. **R9 selection check.** Report the format composition of the R9 sample to see whether the gain increase is a format selection.

## 5. Verification route

- **Primary route for H1, H2, H3, H7, H8:** the locked confirmation part of the same dataset (18,681 units in the split record) under the frozen plan with the stage 5 contingency fixed in advance. H1 is confirmed if the CI stays above 0; the per-k curve and fixed-target slope must stay positive.
- **H4, H5, H6:** the same confirmation part, but only after the heap-aware likelihood (follow-up 3) is written into a dated plan note before unlocking. Without it the verdicts would repeat the approximation failure.
- **Response-style alternative:** an independent open dataset with a different rating interface (for example a non-slider scale) would help, but needs a clean data register row. Study 1b candidates (Schaaf et al. 2024 OSF pe23t, Neuser et al. 2023) are named in the charter; their licence and format are not checked here [unverified].
- A new study varying the slider start or rating format would separate style from mood directly: out of scope, D-018. Not planned.
- A second implementation of the pipeline checks reproducibility only and is not a verification route.
