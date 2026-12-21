# B33 stage 6 claims, revision 3

Project labB-b33. Result run r20261116141002-5f22eb (analysis/main.py). Re-derivation r20261116225419-10f75d (reviews/1351/rederive.py). Exploratory phase: nothing here is a confirmatory result. Data: GBE risk and happiness task, Dryad doi:10.5061/dryad.prr4xgxkk, CC0 1.0, commercial use allowed, not NC.

This revision answers critic r20261118092504-1ffdb7 (REVISE, 1 major, 7 minor) and lab head r20261118092658-ba64de. Every earlier stage 6 item from lab head r20261118082404-c3be8b is kept.

## 0. Evidence standard (one standard throughout)

- **Rule used.** A number counts as matched if (a) a comparison record I can see shows match:true for it, or (b) the ledger's stage 5 carried record names it as matched by run id. Rule (b) is used for every number that record names, and for nothing else.
- **What rule (b) covers.** The stage 5 carried condition names R2, R3, R4, clim_minus_p_pooled, null_perm_minus_c_pooled and the I-type shares as matched in r20261116180229 and r20261116191346. Revision 2 accepted that record for the first five but refused it for the shares. That was uneven. In this revision share_I_pooled and share_IT_pooled are accepted on the same basis, as the lab head ruled. They appear only as labelled context in C1, not as C1's key number. Label: "matched in r20261116180229 and r20261116191346 per the stage 5 carried record; not in the latest comparison; CI refit-dependent". I could not see those two comparison records in this worktree. That limit applies equally to every rule (b) number. share_ITR_pooled is not cited. I read the lab head's ruling as covering share_I and share_IT only, which is the more cautious reading.
- **Still held back (no record says they matched).** h7_hit_gain_pooled, h8_itr_gain_pooled (H7, H8) and h4_hn_gain_k1to5 (H4) stay unconfirmed descriptives with no claim. h4_hn_gain_k1to5 is labelled "mismatched in an earlier re-derivation (6.90 vs 8.02), floor-sensitive".
- **H4 floor share: waived by the lab head** (r20261118082404-c3be8b). It was never registered, and computing it now would add a post hoc number after the outcome data is known. It is follow-up 2.
- **Tag record conflict (for the owner and runner).** The comparison in r20261116225419-10f75d shows match:true for many numbers that `carried_tags` lists as "mismatch". These include h1_gain_pooled, h1_gain_k1 to k11, ft_h_gain_k1 to k10, ft_h_gain_pooled, ft_h_slope, h2_gain_slope, h1_gain_dv12, h1_gain_dv35, gain_dev_*, h3_np0_gain, n3_k0_cov90/cov50/pit_bin1/pit_bin10, h5_H_cov90_maxdev, h_dev_cov90_low_share, null_perm_gain_pooled, null_perm_minus_ppos_pooled, rob_tp1_gain_pooled, the rob_r9 gains, CIs and shrinks, rob_share_* and s_reward. The fixed-prior numbers (h1_gain_ci_low/high, falsification_stat, h1_p, ft_h_slope_ci_low/high) also show match:true but are tagged "not re-derived". The tag list looks built from an older record. D-250 stays binding until the owner or runner lifts it, so no claim cites h1_gain_pooled.

## 1. Descriptive

Test sample: 14,171 held-out exploration devices (4,994 in design versions 1-2, 9,177 in 3-5), one first play each, 12 ratings per play. Rating timing: rating 1 comes before any outcome; ratings 2 to 12 follow their trial's outcome (PDF p.4).

- **H1.** H scored the next rating better than P. Widened 95% CI of the pooled gain 0.617 to 0.640 nats per rating; h1_p at the 0.0005 floor. Per-k gains run from 0.44 (k = 1) to 0.74 (k = 11). The EM start changes the gain by at most 3.2e-5 nats.
- **Against climatology.** Climatology C beats P by 0.064 nats; P+pos beats P by only 0.0009. By subtraction from the H1 CI, H minus C is about 0.553 to 0.576 nats (unregistered).
- **Decomposition (context).** The intercept-and-noise-only model I carries 0.835 of the summed H minus P gain (CI 0.829 to 0.842), and I+T carries 0.876 (CI 0.871 to 0.882). Rule (b) numbers; CIs refit-dependent.
- **H2.** The gain grows with ratings seen: next-rating slope 0.026 (CI 0.024 to 0.028); fixed-target slope 0.049 (CI 0.047 to 0.051). P's absolute score is flat near -4.2 nats (-4.221, -4.199, -4.199 at k = 1, 5, 6).
- **Design-version groups.** Gain 0.745 (CI 0.723 to 0.765) in dv1-2 and 0.566 (CI 0.553 to 0.579) in dv3-5, Q = 193. Post hoc format split: integer-only plays 0.865, non-integer plays 0.435. Within each format a dv gap of about 0.09 nats remains (0.917 vs 0.821; 0.500 vs 0.411).
- **R9 (against expectation).** Removing devices with more than one rating at the cursor start raised the gain: 0.992 (CI 0.959 to 1.025) in dv1-2, 0.778 (CI 0.752 to 0.804) in dv3-5. Relative shrink -0.33 and -0.38. The pre-set anchoring label was not triggered (code 0).
- **H3.** At k = 0 the plug-in N(3) scores 1.85 nats worse than P (CI -1.92 to -1.77). Its 90% interval covers 0.547 of first ratings, with a U-shaped PIT (0.228 and 0.324 in the outer tenths). The k = 0 verdict is "fails".
- **H5, H6.** Both fail, approximation-sensitive (h5_approx_flag = 1). H holds at 1 k, fails at 1 and is inconclusive at 9 (refit-dependent). 23.1% (dv1-2) and 21.2% (dv3-5) of ratings sit at the cursor start, and 7.6% at 0 or 100. H's pooled 90% coverage is 0.887; the largest per-k deviation is 0.023; 18 conditional cells fail. Calibration is neither shown nor refuted.
- **Across devices.** 86% of devices gain; median 0.463, 10th to 90th percentiles -0.063 to 1.556. 5.9% of devices have 7 or fewer of 11 ratings inside H's 90% interval, against 1.85% under a data-free binomial reference.
- **Permutation null.** -1.130 (CI -1.166 to -1.096) against P, -1.131 against P+pos, -1.194 against C.
- **Robustness.** First-play-only devices 0.628 (pooled gain context); dv3-5-only refit 0.563 against the main-fit dv3-5 gain of 0.566; cursor-start mean term 0.644; logit-normal likelihood 0.913. EM log-likelihood spread across starts 1.5e-4 nats.
- **Unconfirmed descriptives, no claim (D-037).** H7, H8, H4 and share_ITR are not cited.

## 2. Mechanistic

Most parsimonious reading: a device's own ratings carry stable information about where and how tightly that device rates. H learns a device-specific level and a narrow noise SD, which beats a broad population distribution by a large margin in log score. The rise with k fits better estimation of these device parameters.

Alternatives, each a different mechanism:

1. **Per-device response style.** An intercept-and-noise-only model already carries about 0.84 of the gain (share_I_pooled 0.835, rule (b) context, CI refit-dependent). Scale use, cursor-start heaping, bound responding and the integer vs non-integer format all make a device's ratings predictable without saying anything about mood, and H's narrow per-device sigma absorbs them. The integer-only gain (0.865) being about twice the non-integer gain (0.435) fits this reading [post hoc, not re-derived]. A stable mood level would produce the same level-and-spread signature. The within-play order shuffle (follow-up 3) is the test that would separate them from order-dependent mood dynamics.
2. **P misspecification.** P is a normal-based model fitted to a heaped, bounded rating distribution. Climatology beats P, so part of "H minus P" is P's shape misfit. H minus C (about 0.553 to 0.576) is the more conservative size.
3. **Real mood dynamics.** Within-play mood may track the outcome sequence, and H's update terms may capture it. The share left after I+T is about 0.12 of the gain (1 minus share_IT_pooled, by subtraction, unregistered). The numbers that would size the update part directly (H7, H8) are unconfirmed, so no claim supports this reading.
4. **Engagement selection under R9.** R9 ran against the expected anchoring signature: dropping cursor-heavy devices raised the gain. The excluded devices may be less engaged raters whose ratings are noisy near the cursor and hard to predict for any model. R9 removes about half of each group, so it selects on engagement and possibly format.

All readings are predictive. No updating mechanism is shown.

## 3. Integration

- The confirmed numbers agree with each other: P's flat absolute score (k = 1, 5, 6) shows the gain curve is not driven by P getting worse at later ratings. P+pos adds almost nothing, so P's positional structure is not the issue; its shape is.
- The permutation null is strongly negative and similar against P and P+pos, so the gain needs the device's own ratings. No sign of gross leakage.
- The dv1-2 vs dv3-5 difference keeps its direction under R9 (dv1-2 lower bound 0.959 above the dv3-5 upper bound 0.804), and about half of it remains within format.
- The I share (0.835) and the R9 rise point the same way: most of the gain is level and spread, and devices that rate more freely are still well predicted by their own level and spread.
- Charter confounders, per group comparison:
  - Rating format and response style: partly tested (format split, R9). Not separable from mood level.
  - Cursor-start heaping: probed by R9 and R4. Neither shrinks the gain, but R9 selects on engagement and R4 is uninformative in dv1-2, where the cursor start is constant.
  - Design-version differences beyond the cursor (trial design, calendar time, app population): not tested. Caveat.
  - Population differences (age, device type): not tested. Follow-up 6.
  - Choice-linked traits in CR and EV terms: relevant to H7 only, which is held back.
- Study 1 is not duplicated: B33 scores next-rating prediction, not mood-to-choice coupling. The Study 1 v5 soft gate stays an open owner item.

## 4. Computational follow-up

1. Re-derive the I shares in the latest blind script and h7_hit_gain_pooled, h8_itr_gain_pooled and share_ITR_pooled point values (fixed prior, no refit), so H7 and H8 can carry claims. Confirms if within tolerance.
2. Floor share for N(3) (waived at stage 6): share of N(3) log scores at the 1e-12 floor at k = 1..5 and in the fixed-target curve. A high share confirms the H4 magnitude is a floor artefact.
3. Within-play order shuffle: give H each device's ratings in shuffled order within play (events kept in place) and score again. A gain that barely changes means a level-and-spread effect (response style or stable mood); a sharp drop means order (mood dynamics) matters.
4. Gain from special ratings: share of the summed H minus P gain from ratings at 0/100 and at the cursor start, per format.
5. R9 composition: format and bound-rating shares of R9-kept vs excluded devices.
6. Population confounders: H minus P by age band and device type within design-version group.
7. PIT with randomisation of interior point masses, to test whether H5 still fails once heaps are treated as discrete.

## 5. Verification route

- First route for every hypothesis: the locked confirmation part of the same dataset (18,681 units, split gbe-risk-happiness). Rerun the frozen main.py on it.
- Second route: an independent open dataset with repeated momentary mood ratings during a task, after a clean data register row. None is named yet.
- No forecast event applies.
- No route needs new data from people. Any such route would be out of scope (D-018).

## 6. Labels carried from stage 5

- h1_gain_ci_low/high, falsification_stat, h1_p, ft_h_slope_ci_low/high: re-derived from fixed-prior replicates under the plan.md:188 note. Valid given the claimed width ratios < 1, which are not independently re-derived (refit-dependent). Both scripts use the same planned rng stream, so the match checks the arithmetic only.
- About 120 refit-dependent numbers (width ratios, widened CIs, verdict codes, H5/H6 verdicts and counts, h1_het_Q = 193): not independently re-derived (refit-dependent).
- clim_minus_p_pooled, null_perm_minus_c_pooled, R2, R3, R4, share_I_pooled, share_IT_pooled: matched in r20261116180229 and r20261116191346 per the stage 5 carried record (rule (b)). null_perm and clim rest on reader choices the plan does not fix (derangement algorithm, climatology binning for continuous ratings).
- R4: reproduced at the planned start variance 1; about 0.002 nats sensitive to the start variance.
- R3: the dated note at plan.md:213 governs over line 212.
- s_reward: 38.16151865 vs 38.16156340, gap 4.5e-5 against tolerance 1e-4. Passes.
- rob_fmt_*, rob_intpmf_*, rob_pitx_*: post hoc, exploratory, not re-derived. Not primary support.

## 7. Claims

- **C1 (H1, effect, DATA, weak).** H scored the next rating better than P on held-out devices: widened CI 0.617 to 0.640 nats, p at the floor, per-k 0.44 to 0.74, EM-start insensitive. Predictive only; I and I+T carry 0.835 and 0.876 of it (context).
- **C2 (effect, INFERENCE, weak).** Part of the gain reflects P's shape misfit: C beats P by 0.064, P+pos adds 0.0009. H minus C about 0.553 to 0.576 (unregistered).
- **C3 (H2, effect, DATA, weak).** The gain grows with ratings seen (slopes 0.026 and 0.049) while P's absolute score stays flat. Count and recency are mixed.
- **C4 (effect, INFERENCE, weak).** dv1-2 gains more than dv3-5, also in the R9 subset; partly consistent with format composition, with about 0.09 nats remaining within each format (post hoc).
- **C5 (R9, effect, DATA, weak).** Against the anchoring expectation, the R9 subset gained more; the anchoring label was not triggered (code 0).
- **C6 (H3, effect, DATA, weak).** At k = 0 N(3) scores 1.85 nats worse than P with a U-shaped PIT and 0.547 coverage.
- **C7 (H5, H6, null, INFERENCE, weak).** Both fail, approximation-sensitive; holds 1, fails 1, inconclusive 9; calibration neither shown nor refuted.
- **C8 (effect, DATA, weak).** The gain varies across devices; 5.9% low-coverage devices against a 1.85% data-free binomial reference.
- **C9 (effect, DATA, weak).** The permutation null is clearly negative: no sign of gross leakage.
- **C10 (effect, DATA, weak).** The gain is stable across sample, covariate and start variants (dv3-5 refit 0.563 vs main dv3-5 0.566) and larger under the logit-normal likelihood.

Full number references and caveats are in the structured output.
