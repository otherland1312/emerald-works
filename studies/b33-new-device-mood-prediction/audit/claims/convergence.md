# B33 convergence (stage 7)

Exploratory. Nothing here is a confirmatory result. Claims are taken as settled in `analysis/claims/interpretation-rev3.md` (C1 to C10); none is re-interpreted here.

## Step 1: shared conclusion

**Shared conclusion:** On held-out GBE test devices, the hierarchical predictive H scores the next happiness rating better than the population predictive P. The gain is positive at every k, in both design-version groups, under the robustness variants tried, against climatology as well as P, and it does not appear under a device-permutation null. This is a predictive gain only, and most of it is carried by an intercept-and-noise model.

Contributing claims: C1, C2, C3, C4, C5, C8, C9, C10.

- C1: pooled widened CI 0.617 to 0.640 nats; per-k 0.44 to 0.74; share_I 0.835 (context).
- C2: H minus climatology about 0.553 to 0.576 (unregistered, by subtraction). Still positive after P's shape misfit (clim_minus_p 0.064) is removed.
- C3: the gain rises with k (next-rating slope 0.026, fixed-target slope 0.049).
- C4: positive in dv1-2 (0.745) and dv3-5 (0.566).
- C5: still positive after cursor-heavy devices are removed (0.992 and 0.778).
- C8: 86% of devices have a positive per-device gain; median 0.463.
- C9: the permutation null is clearly negative (-1.130), so there is no sign of gross leakage.
- C10: stays positive for first-play-only (0.628), the cursor term (0.644), the dv3-5 refit (0.563) and the logit-normal likelihood (0.913).

Not contributing: C6 (N(3) against P at k = 0) and C7 (H5/H6 calibration). They answer different sub-questions and support neither side of the H-over-P statement. C7 is listed below as a signal against any calibration reading.

## Step 2: independence

- **shared_subjects: true.** Every claim is computed on the same inner test devices: n_test = 14,171 of the exploration part of `gbe-risk-happiness` (split key zenodo-4421847-v4, unit column `id`). C4, C5 and C10 are subsets or re-scorings of those same devices. C8 is the per-device distribution of the same scores. C2 and C9 use the same devices with a different comparator.
- **shared_code: true.** All numbers come from one script, `analysis/main.py` (result run r20261116141002-5f22eb). They share the same EM fit of P and H on the n_train_fit = 6,000 train devices, the same interval-censored or continuous scoring function, and the same device-cluster bootstrap (rng 33). The re-derivation (`reviews/1351/rederive.py`) is one second script, and it shares the planned rng stream (carried condition), so it does not give independent code paths for any claim.
- **shared_confounding: true.** Every claim runs through the same rating-format structure: cursor heaping at 21 to 23%, bound ratings at 7.6%, 55% of plays with non-integer ratings, and P's shape misfit. They also share the same per-device response-style alternative (share_I 0.835). Several claims are direct products of one another. C3's slope and C8's spread are functions of the same per-k and per-device H minus P scores as C1. C2's H minus C range is C1's CI minus clim_minus_p. C10 and C5 are re-scorings of C1's statistic. Several were also chosen to explain or stress-test C1 (R9 for anchoring, C2 for P misfit, C9 for leakage). By rule 1 they confirm C1; they do not converge with it.

## Step 3: upgrade rule

Shared subjects and shared code are both true, so no upgrade is possible. All contributing claims have the ledger strength weak. Proposed strength: **weak**. Upgrade justified: **false**.

## Step 4: dissenting signals

- **C8:** gain_dev_q10 = -0.063 and gain_dev_pos_share = 0.860. About 14% of devices score worse under H than under P, so the gain is not universal at the individual level.
- **C8:** h_dev_cov90_low_share 0.059 against the binomial reference 0.0185. Per-device calibration of H is worse than the pooled figure suggests.
- **C2:** clim_minus_p_pooled = +0.064. A model that ignores all task events beats P, so part of "gain over the population model" is P's shape misfit. The range left over (0.553 to 0.576) is unregistered, has no CI, and ignores covariance.
- **C1:** share_I_pooled 0.835 and share_IT_pooled 0.876 (context). Most of the gain is reproduced without any update terms. This fits the predictive conclusion but goes against any reading of mood updating. It is the strongest alternative: per-device response style.
- **C4:** h1_het_Q = 193 (refit-dependent). The format split is 0.865 for integer plays against 0.435 for non-integer plays (post hoc, not re-derived). The gain size depends strongly on group and format, and about 0.09 nats of the dv gap remains within each format.
- **C5:** rob_r9_rel_shrink_dv12 -0.33 and dv35 -0.38. The gain rose rather than shrank, against the pre-set anchoring expectation. R9 removes about half of each group (2,460 and 5,564 devices) and selects on engagement.
- **C10:** rob_logitnormal_gain_pooled 0.913 against about 0.63 in the main fit. The magnitude depends on the likelihood. R4 (0.644) is about 0.002 nats sensitive to the EM start variance.
- **C3:** h1_gain_k9 0.687 is below h1_gain_k8 0.707. The per-k curve is not strictly monotone, although the slope CI is above 0. The fixed-target slope mixes the count of ratings with their recency.
- **C7:** H5 and H6 fail, approximation-sensitive (H holds at 1 k, fails at 1, inconclusive at 9). Post hoc, rob_pitx_H_lt05 is 0.0668, above the 0.065 bound even without cursor-start ratings. Calibration of H is neither shown nor refuted, so the card's "does calibration hold" part does not converge.
- **C1 (re-derivation record):** all_pass is false, because many numbers were not derived (CIs, width ratios, verdicts, shares). No number mismatched. The CI match rests on width_ratio_h1 = 0.96, which was not re-derived. carried_tags is stale: h1_gain_pooled is tagged mismatch but matched in r20261116225419-10f75d, so the primary number is not cited (D-250).
- **C9:** null_perm_minus_c_pooled and the derangement rest on reader choices that the plan does not fix. A negative null rules out gross leakage only.

all_agreed: false.

## Reasoning

All contributing claims point in the same direction (H above P). But they are one analysis seen from several sides: the same 14,171 test devices, one script, one fit, and one shared measurement-format confound. Several are arithmetic products of C1 or were chosen to test it. That is confirmation, not convergence, so the upgrade rule does not apply and the strength stays weak. Exploratory work stays capped by the runner anyway. The verification route is the locked confirmation part (18,681 units). Using it would give different subjects, but not different code or a different confounding structure.

HYPOTHESIS for a later question (not a claim): the size of the gain may track how a device uses the scale (integer-only responding, bound responding) more than its mood dynamics. The within-play order shuffle (follow-up 3) and a format-stratified share_I with CIs would test this.

No injected instructions were found in the context or the files read.
