# B33 stage 6 claims, revision 2

Project labB-b33. Result run r20261116141002-5f22eb (analysis/main.py). Re-derivation r20261116225419-10f75d (reviews/1351/rederive.py). Exploratory phase: nothing here is a confirmatory result. Data: GBE risk and happiness task, Dryad doi:10.5061/dryad.prr4xgxkk, CC0 1.0, commercial use allowed, not NC.

This revision answers critic r20261118082158-238fd7 (REVISE, 3 major, 7 minor), lab head r20261118082404-c3be8b, and the runner check failure of r20261118083038-e1acd1 (three claims cited no confirmed key number).

## 0. What changed and why

- **Claims held back under D-037 (no confirmed key number).** No comparison record for the earlier blind runs (r20261116180229, r20261116191346, reviews/1242, 1247, 1251) is in this worktree. A search for h7_hit_gain_pooled and share_I_pooled in json and md files finds only analysis/plan.md. So I cannot show that the I shares (share_I/IT/ITR), H7 (h7_hit_gain_pooled) or H8 (h8_itr_gain_pooled) matched in any run, and no number in `carried_tags.confirmed` supports them. Following the lab head's rule, the former C4 (I shares) and C5 (H7, H8) are held back as **unconfirmed descriptives, no claim**. The former C9 (H4) is held back too: once 8.02, its CI and the p_logscore support refs are removed, no confirmed key number supports it.
- **Consequence.** The report may cite only numbers a claim lists, so it cannot cite the I shares, H7, H8 or H4. This removes the "intercept and noise carry about 0.84 of the gain" reading from the claims. That reading was the main support for the response-style caution. The caution stays as an alternative (section 2), but its strongest number is unconfirmed.
- **H4 floor share: waived by the lab head** (r20261118082404-c3be8b). The share of N(3) scores at the 1e-12 floor was never registered. Computing it now would add a post hoc number after the outcome data is known. It is a named follow-up. h4_hn_gain_k1to5 is labelled "mismatched in an earlier re-derivation (6.90 vs 8.02), floor-sensitive".
- **Tag record conflict (for the owner and runner).** The comparison in r20261116225419-10f75d shows match:true for many numbers that `carried_tags` lists as "mismatch". Examples: h1_gain_pooled, h1_gain_k1 to k11, ft_h_gain_k1 to k10, ft_h_gain_pooled, ft_h_slope, h2_gain_slope, h1_gain_dv12, h1_gain_dv35, gain_dev_q10/median/q90/pos_share, h3_np0_gain, n3_k0_cov90/cov50/pit_bin1/pit_bin10, h5_H_cov90_maxdev, h_dev_cov90_low_share, null_perm_gain_pooled, null_perm_minus_ppos_pooled, rob_tp1_gain_pooled, rob_r9_* (except the share_I values), rob_share_* and s_reward. The six fixed-prior numbers (h1_gain_ci_low/high, falsification_stat, h1_p, ft_h_slope_ci_low/high) also show match:true but are tagged "not re-derived". The tag list looks built from an older record. D-250 stays binding until the owner or runner lifts it, so no claim cites h1_gain_pooled. Lifting the tag is the owner's choice.

## 1. Descriptive

Test sample: 14,171 held-out exploration devices (4,994 in design versions 1-2, 9,177 in 3-5), one first play each, 12 ratings per play. Rating timing: rating 1 comes before any outcome; ratings 2 to 12 follow their trial's outcome (PDF p.4).

- **H1.** The hierarchical predictive H scored the next rating better than the population predictive P. The widened 95% CI of the pooled gain is 0.617 to 0.640 nats per rating; h1_p is at the 0.0005 floor. Per-k gains run from 0.44 (k = 1) to 0.74 (k = 11). The EM start changes the gain by at most 3.2e-5 nats.
- **Against climatology.** Climatology C, which ignores all task events, beats P by 0.064 nats; P with per-position offsets beats P by only 0.0009. By subtraction from the H1 CI, H minus C is about 0.553 to 0.576 nats (unregistered).
- **H2.** The gain grows with ratings seen: next-rating slope 0.026 (CI 0.024 to 0.028); fixed-target slope 0.049 (CI 0.047 to 0.051). P's absolute score is flat near -4.2 nats (-4.221, -4.199, -4.199 at k = 1, 5, 6).
- **Design-version groups.** Gain 0.745 (CI 0.723 to 0.765) in dv1-2 and 0.566 (CI 0.553 to 0.579) in dv3-5, Q = 193. Post hoc format split: integer-only plays 0.865, non-integer plays 0.435. Within each format a dv gap of about 0.09 nats remains (0.917 vs 0.821; 0.500 vs 0.411).
- **R9 (against expectation).** Removing devices with more than one rating at the cursor start raised the gain: 0.992 (CI 0.959 to 1.025) in dv1-2, 0.778 (CI 0.752 to 0.804) in dv3-5. Relative shrink was -0.33 and -0.38. The pre-set anchoring label was not triggered (code 0).
- **H3.** At k = 0 the plug-in N(3) scores 1.85 nats worse than P (CI -1.92 to -1.77). Its 90% interval covers 0.547 of first ratings, with a U-shaped PIT (0.228 and 0.324 in the outer tenths). The k = 0 verdict is "fails".
- **H5, H6.** Both fail, approximation-sensitive (h5_approx_flag = 1): 23.1% (dv1-2) and 21.2% (dv3-5) of ratings sit at the cursor start, and 7.6% sit at 0 or 100. H's pooled 90% coverage is 0.887; the largest per-k deviation is 0.023; 18 conditional cells fail. Calibration is neither shown nor refuted.
- **Across devices.** 86% of devices gain; median 0.463, 10th to 90th percentiles -0.063 to 1.556. 5.9% of devices have 7 or fewer of 11 ratings inside H's 90% interval, against 1.85% under a binomial reference.
- **Permutation null.** Pairing each device with a deranged partner's ratings gives -1.130 (CI -1.166 to -1.096) against P, -1.131 against P+pos and -1.194 against C.
- **Robustness.** First-play-only devices 0.628; dv3-5-only refit 0.563; cursor-start mean term 0.644; logit-normal likelihood 0.913. The EM fit is start-insensitive (log-likelihood spread 1.5e-4 nats).
- **Unconfirmed descriptives, no claim (D-037).** The I shares, H7, H8 and H4 numbers exist in the result but have no confirmed key number. They are not cited here.

## 2. Mechanistic

Most parsimonious reading: a device's own ratings carry stable information about where and how tightly that device rates. H learns a device-specific level and a narrow noise SD, and that is enough to beat a broad population distribution by a large margin in log score. The rise with k fits better estimation of these device parameters.

Alternatives, each a different mechanism:

1. **Per-device response style.** Scale use, cursor-start heaping, bound responding and the integer vs non-integer format all make a device's ratings predictable without saying anything about mood. H's narrow per-device sigma absorbs these too. The integer-only gain (0.865) being twice the non-integer gain (0.435) fits this reading [post hoc, not re-derived]. No test here separates response style from a stable mood level. This limits how the result is read, not whether it is valid.
2. **P misspecification.** P is a normal-based model fitted to a heaped, bounded rating distribution. Climatology beats P, so part of "H minus P" is P's shape misfit. H minus C (about 0.553 to 0.576) is the more conservative size.
3. **Real mood dynamics.** Within-play mood may track the outcome sequence, and H's update terms may capture it. Only the RPE part is tied to random gamble outcomes. The numbers that would size this (H7, H8) are unconfirmed, so this reading is not supported by any claim here.
4. **Anchoring.** R9 runs against the expected cursor-anchoring signature: dropping cursor-heavy devices raised the gain. The excluded devices may be less engaged raters whose ratings are noisy around the cursor and harder to predict for anyone. R9 removes about half of each group, so it also selects on engagement and possibly format.

All readings are predictive. No updating mechanism is shown.

## 3. Integration

- The confirmed numbers agree with each other: P's flat absolute score (k = 1, 5, 6) shows the gain curve is not driven by P getting worse at later ratings. P+pos adds almost nothing, so the positional structure of P is not the issue; its shape is.
- The permutation null is strongly negative and similar against P and P+pos, so the gain needs the device's own ratings. There is no sign of gross leakage.
- The dv1-2 vs dv3-5 difference keeps its direction under R9 (dv1-2 lower bound 0.959 above the dv3-5 upper bound 0.804), and about half of it survives within format.
- Charter confounders, per group comparison:
  - Rating format and response style: partly tested (format split, R9). Not separable from mood level.
  - Cursor-start heaping: tested by R9 and R4. Neither shrinks the gain.
  - Design-version differences beyond the cursor (trial design, calendar time, app population): not tested. Listed as a caveat.
  - Population differences (age, device type): not tested here. Listed as a follow-up.
  - Choice-linked traits in CR and EV terms: relevant to H7 only, which is held back.
- Study 1 is not duplicated: B33 scores next-rating prediction, not mood-to-choice coupling. The Study 1 v5 soft gate stays an open owner item.

## 4. Computational follow-up

1. Re-derive the I shares, h7_hit_gain_pooled and h8_itr_gain_pooled point values (fixed prior, no refit) in a blind stage 5 run, so these can carry claims.
2. Floor share for N(3) (waived at stage 6): share of N(3) log scores at the 1e-12 floor at k = 1..5 and in the fixed-target curve. Confirms the H4 magnitude is a floor artefact if the share is high.
3. Response style vs mood: give H a per-device mean and SD but shuffle the order of the device's ratings within play. If the gain stays almost the same, it is mostly a level-and-spread effect; if it drops sharply, order (mood dynamics) matters.
4. Gain from special ratings: share of the summed H minus P gain from ratings at 0/100 and at the cursor start, per format.
5. R9 composition: format and bound-rating shares of R9-kept vs excluded devices.
6. Population confounders: H minus P by age band and device type within design-version group.

## 5. Verification route

- First route for every hypothesis: the locked confirmation part of the same dataset (18,681 units, split gbe-risk-happiness). Rerun the frozen main.py on it.
- Second route: an independent open dataset with repeated momentary mood ratings during a task, after a clean data register row. None is named yet.
- No forecast event applies.
- No route needs new data from people. Any such route would be out of scope (D-018).

## 6. Labels carried from stage 5

- h1_gain_ci_low/high, falsification_stat, h1_p, ft_h_slope_ci_low/high: re-derived from fixed-prior replicates under the plan.md:188 note. Valid given the claimed width ratios < 1, which are not independently re-derived (refit-dependent). Both scripts use the same planned rng stream, so the match checks the arithmetic only.
- About 120 refit-dependent numbers (width ratios, widened CIs, verdict codes, H5/H6 verdicts, h1_het_Q = 193): not independently re-derived (refit-dependent).
- clim_minus_p_pooled, null_perm_minus_c_pooled, R2, R3, R4: matched in r20261116180229 and r20261116191346, as the stage 5 critic and lab head record. I could not see those comparison records in this worktree. null_perm and clim rest on reader choices the plan does not fix (derangement algorithm, climatology binning for continuous ratings).
- R4: reproduced at the planned start variance 1; about 0.002 nats sensitive to the start variance.
- R3: the dated note at plan.md:213 governs over line 212.
- s_reward: 38.16151865 vs 38.16156340, gap 4.5e-5 against tolerance 1e-4. Passes.
- rob_fmt_*, rob_intpmf_*, rob_pitx_*: post hoc, exploratory, not re-derived. Not primary support.

## 7. Claims

- **C1 (H1, effect, DATA, weak).** On held-out test devices, H scored the next happiness rating better than P: widened 95% CI 0.617 to 0.640 nats per rating, p at the 0.0005 floor, per-k gains from 0.44 at k = 1 to 0.74 at k = 11, and insensitive to the EM start. Predictive gain only.
- **C2 (effect, INFERENCE, weak).** Part of the gain over P reflects P's shape misfit: climatology beats P by 0.064 nats while per-position offsets add 0.0009. By subtraction from the H1 CI, H minus climatology is about 0.553 to 0.576 nats (unregistered).
- **C3 (H2, effect, DATA, weak).** The gain grows with ratings seen (next-rating slope 0.026, CI 0.024 to 0.028; fixed-target slope 0.049, CI 0.047 to 0.051) while P's absolute score stays flat near -4.2 nats. The fixed-target growth mixes count and recency.
- **C4 (effect, INFERENCE, weak).** The gain is larger in dv1-2 (0.745) than in dv3-5 (0.566), and the order holds in the R9 subset. This is partly consistent with rating-format composition; a dv difference of about 0.09 nats remains within each format (post hoc).
- **C5 (R9, effect, DATA, weak).** Against the anchoring expectation, removing cursor-heavy devices raised the gain in both groups. The pre-set anchoring label was not triggered (code 0).
- **C6 (H3, effect, DATA, weak).** At k = 0 the plug-in N(3) scores 1.85 nats worse than P and has a U-shaped PIT with 0.547 90% coverage, as predicted for an under-dispersed plug-in. The calibration part is approximation-sensitive.
- **C7 (H5, H6, null, INFERENCE, weak).** H5 and H6 fail, approximation-sensitive (h5_approx_flag = 1); calibration is neither shown nor refuted.
- **C8 (effect, DATA, weak).** The gain varies across devices (86% gain; median 0.463), and 5.9% of devices have 7 or fewer of 11 ratings in H's 90% interval against a 1.85% binomial reference.
- **C9 (effect, DATA, weak).** The device-permutation null is clearly negative against P, P+pos and C: no sign of gross leakage.
- **C10 (effect, DATA, weak).** The gain stays positive and of similar size under first-play-only, dv3-5-only and cursor-term variants and the EM start check, and is larger under a logit-normal likelihood. Its size depends more on the likelihood than on these sample or covariate choices.

Full number references and caveats are in the structured output.
