# B22 interpretation, v3 (stage 6, back from paper review point 1934)

Exploratory. Exploration part of the GBE deposit only (gbe-dryad-prr4xgxkk, Zenodo 4421847 v4, CC0 1.0, commercial use allowed). Result run r20261112155102-ed03d0. Blind re-derivation r20261114092420-81fd6d matched 447 of 512 numbers; all 65 misses are known and carried. None of the new `rev_*` numbers and none of the `posthoc_*`, `sens_*`, `cap500_*` or code-based age numbers were re-derived. Any claim that cites them is weak.

Changes from v2, each tied to a paper-review finding:

1. H over the pooled last-rating baseline R1 is now a claim of its own (C2, matched mean and CI) with the per-k values and band in C3 (not re-derived). Major finding 1.
2. The gain-slope claim (C4) now applies the registered one-tenth criterion on P's per-position log score from matched numbers. The interval part and the ratio are in C5 (not re-derived). The share of the rising gain that P's own decline could explain is stated. Major finding 2.
3. The duplicate-profile share is registered as an upper bound on leakage (C17). Minor finding 3.
4. The H5 band lower bound over k 6 to 11 is registered next to code 1 (C9). Minor finding 4.
5. The 8 mismatched `sim_*` keys are removed from the H2 claim (C7). S1d_half is not cited anywhere. Minor finding 5.
6. The k = 0 values and the EM diagnostics are registered (C18 and C7). Minor finding 6.
7. The H1 p value is given as a bound, p < 1e-300, with t and df (C17). Minor finding 7.

Open gates: the stage 5 docs condition is closed by owner waiver (decisions 180 and 182). The [unverified] tags on the id unit (device, install or person), the first-play label and the rating-1 convention stay. convergence.md:51 still calls record 180 unconfirmed; that line is stale. The Study 1 v5 soft gate stays with the owner.

## 1. Descriptive

On 10,159 held-out ids (111,749 scored ratings), the hierarchical model H, updated on an id's own first-play ratings, scored the next rating better than its own prior predictive P by 0.618 nats per rating (CI 0.604 to 0.631). The simultaneous band stayed above 0 at every k = 1 to 11 (minimum 0.412). The falsification test did not fire.

The gain over P is a gain over a baseline with no within-play information. Against R1, the pooled last-rating baseline, H still gained 0.405 nats per rating (CI 0.395 to 0.417). Per k (not re-derived), this was 0.157 at k = 1, 0.422 at k = 5 and 0.519 at k = 11. The band lower bound was above 0 at all 11 k (minimum 0.136). R1 is undefined at k = 0, so k = 0 is excluded from this comparison by definition. The intercept-only model H0 beat R1 by just 0.060 (CI 0.053 to 0.067), and its band crossed 0 (minimum -0.026; at k = 1 H0 was below R1, -0.021).

The H over P gain rose with ratings seen: per-id slope 0.0274 (CI 0.0252 to 0.0296). P's own per-position log score fell slightly: slope -0.00124 (matched), CI -0.00227 to -0.00024 (not re-derived). The registered criterion holds. |P slope| 0.00124 is below one tenth of the gain slope (0.00274). The largest |CI end| of P's slope, 0.00227, is below one tenth of the gain-slope lower bound (0.00252), but only by 0.00026. P's decline could account for about 4.5% of the gain slope (point) and up to about 8% (P slope CI end over the gain slope point).

Ladder: individual intercept updating helped (U_H0 0.305), individual SD updating added more (H0s over H0m 0.082). The H2 dynamics contrast was 0.089 (CI 0.085 to 0.093), above the 0.02 bound at k 6 to 11, but the permutation null was also positive (0.063). The E band low (-0.001) did not clear +0.02, so the code is 2, inconclusive. The H5 drift contrast was 0.090 (CI 0.087 to 0.093). Its band lower bound over k 6 to 11 was 0.058 (not re-derived), 0.038 above delta, so the rule gives code 1. The result is opposite to the predicted null.

Calibration: coverage bounds were met (cov90 0.892, cov50 0.521), but the PIT upper bound was 0.0123 against 0.01, so code 0. H under-predicts end mass (0.028 vs 0.069 observed).

k = 0: every identity check is within 2.3e-14 of 0 (pass at 1e-9). The non-identity k = 0 offsets were H0 -0.0088, H0s 0.0064, H0sd 0.0058, H0sda 0.0128, Hg 0.0021 and N -0.409 (N's wide prior).

EM: 0 of 6 fits converged. All stopped at 4,999 iterations, with the largest last change 9.9e-5 against tolerance 1e-6. The plan says cap 500 (plan.md:57) and main.py uses 5,000. That is a deviation. The 500-cap run is the plan-literal comparison, and all rule codes match at both caps.

## 2. Mechanistic

Most parsimonious reading of the H over P and H over R1 gains: with a bin width of 0.01 on a 0 to 1 scale, the log score is very sensitive to predictive width. Learning an id's own level and spread narrows the predictive density a lot for ids who use the slider consistently. H0s over H0 (0.199) is larger than H0 over P at the mean, and the rise with k fits posterior concentration as ratings accumulate. [HYPOTHESIS]

Why H beats R1 while H0 barely does: R1 carries the last rating forward with a pooled spread. H adds an individual spread, a drift slope and outcome-kernel weights. Arithmetic on matched numbers fits: H over P minus H over R1 gives R1 over P of about 0.213, and H0 over P minus H0 over R1 gives about 0.213 too. So the extra gain of H over carry-forward comes from components beyond the individual level. [INFERENCE]

Alternatives, each a different mechanism:
- Response style or slider-use habits (start value mode 50 at 36% of plays, 12.7% identical consecutive ratings, 6.9% end ratings). The individual parameters may track how a person moves the slider, not mood. [HYPOTHESIS]
- Within-play autocorrelation. A learned slope or level tracks the recent level. The S0ar scenario (no drift spread) gives H5 code 1 too. [HYPOTHESIS, post hoc]
- Position effects on P. Small by the registered criterion (at most about 8%), but not zero.
- Leakage through duplicate profiles. Up to 56.7% of held-out ids share a profile with a training id. This is an upper bound, not an estimate. Only hyperparameters come from training ids, and P and H share them, so the direction of any bias on H over P is unclear. [HYPOTHESIS]

## 3. Integration

- C1, C2, C4 and C6 share the same ids, code and confounders. They give one consistent picture, not independent convergence.
- The H over R1 gain (0.405) is smaller than H over P (0.618) but still large and positive at every k. It answers the card's "unblocks" question in part: for a new id, the full individual model beats both the population prior and a carry-forward rule from k = 1. An intercept-only estimator does not beat carry-forward at k = 1.
- U_H0 falls after k5 (0.320 to 0.300) while H over P keeps rising. The late gain therefore comes from SD, drift or kernel components. H5 code 1 points to drift, but that cannot be attributed to mood (C10).
- Known confounders, checked for every group comparison:
  - Design family is confounded with period, app version, cohort, location coding and survey overwrites (README line 20). The data cannot separate these. Limitation on C13.
  - Device: a Q test exists (het_p_HP_device_adj), and device is a covariate in P. No device-difference claim is made.
  - Age: the code-to-year mapping is undocumented. There is no within-design Q, and the design families may measure age differently. Limitation on C14.
  - Location: loc1 is almost all design 1-2. No location claim is made, and the n = 2 cell is not quoted.
  - id unit, first-play label and rating-1 convention: [unverified] under waiver. sens_incl and sens_r1after leave the codes and sizes close (C16).
- Cap sensitivity: H_wg shifts with the EM cap (HHwg 0.0886 at 5,000 vs 0.0895 at 500, at most 0.0021 at k = 11). H_wgm and pi_gs_mi are cap dependent and unconverged at both caps (HHwgm minus HHwg 0.028 vs 0.015; MI 1.034 vs 0.594, S1g gives 0.711 with independent sigma). No claim rests on them.
- rb4 (logit-normal): sizes are larger (1.021, HHwg 0.320). The rb4 H2 code is not reproduced and is unstable, so it is not used as evidence for dynamics. The floor test covers only real-rating scoring on the main set.
- Re-derivation misses: 30 year-band age numbers (main.py correctly gives not estimable; only code-based groups are reported), 10 float k = 0 checks (all below 3e-14 in both scripts, so a plan wording defect at tolerance 0), 8 sim numbers (sim_D_raw_mean_S0, sim_D_raw_mean_S1, sim_HHwg_mean_S1, sim_HHw_mean_S1, sim_HHwg_mean_S1g, sim_HHw_mean_S1g, sim_HwHwg_mean_S1g, sim_h5_decision_code_S1d_half; the rule-bearing codes S0, S1, S1g, S0d and S1d match, and the 0.002 sim tolerance has no fixed data seeds behind it), 6 HHwgm, pi_gs_mi, the rb4 code, the rb6/7/9 band highs (cap most likely, not tested), h2_HHwg_k11 and gamma_HwHwg_k11 (cap sensitivity, closes by arithmetic), the donor swap (descriptive, noisy repeats), compute_level and falsification_k_first (not derived).

## 4. Computational follow-up

- Drop-duplicates sensitivity on the exploration split: remove the 5,756 held-out ids whose profile matches a training id, with the rule fixed in advance, and rerun H over P and H over R1. Confirms the "new id" reading if both stay within about 0.02 of the full values. Refutes it if the gains shrink materially. Lab head decision.
- Cross-play stability on the 9,243 multi-play ids: fit per-id drift slope, SD and kernel weights on play 1 and score play 2 with those individual values against refitted population values. A stable individual trait predicts a positive cross-play gain. Pure within-play autocorrelation predicts about 0.
- Re-derive the P slope CI and the ratio independently, so the C4 interval criterion rests on matched numbers. The margin is 0.00026.
- EM to convergence (or a stop rule met) for H, H_wg and H_wgm before any H_wgm or MI reading.
- Within-design Q tests for age codes and location.

## 5. Verification route

- C1, C2, C3, C4, C5: locked confirmation part (18,681 ids), frozen plan, EM cap fixed in advance, drop-duplicates rule fixed before data. The registered criterion needs P's slope interval reported there.
- C6, C8, C9, C11, C12: the same confirmation part.
- C7 (inconclusive H2) and C10: confirmation part plus the cross-play test on multi-play ids in the confirmation part. Independent route: another open happiness-rating task dataset with a clean register row. The Schaaf et al. 2024 OSF pe23t candidate from the charter needs a register row and licence check [unverified].
- C13, C14: confirmation part with within-design heterogeneity tests. Age needs a documented code map.
- New data from people: out of scope, D-018. Not planned.
