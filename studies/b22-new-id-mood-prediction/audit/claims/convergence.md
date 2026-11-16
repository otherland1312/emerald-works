# B22 convergence (stage 7, rebuilt)

Exploratory. Nothing here is a confirmatory result. This file is rebuilt against analysis/claims/interpretation_v3.md (critic ACCEPT r20261114101730-a08005) and result run r20261112155102-ed03d0, re-derivation r20261114092420-81fd6d (447 of 512 matched, all_pass false, all 65 misses known and carried). It replaces the earlier version, which used the old claim ids and run r20261110133928-301f52. The claims are taken as settled. No new claims are made.

## Step 1: shared conclusion

**Shared conclusion:** For new held-out GBE ids, the individual model H, updated on the id's own first-play ratings, predicted the next happiness rating better than both population-level baselines (its own prior predictive P and the pooled last-rating baseline R1), and its gain over P grew with ratings seen (k = 1 to 11).

Contributing claims (all ledger strength moderate, every cited number a matched key number):
- C1: H over P 0.618 nats per rating (CI 0.604 to 0.631, n = 10,159 ids). The simultaneous band lower bound was above 0 at every k (min 0.412), and the falsification test did not fire.
- C2: H over R1 0.405 (CI 0.395 to 0.417). H0 alone beat R1 by only 0.060, with its band crossing 0.
- C4: the per-id slope of the H over P gain on k was 0.0274 (CI 0.0252 to 0.0296), from 0.437 at k = 1 to 0.740 at k = 11. The point half of the registered one-tenth criterion is met on matched numbers: |P slope| 0.00124 < 0.00274.

Consistent but not contributing:
- C3 (weak): per-k H over R1, with the band above 0 at all 11 k (min 0.136). It agrees in direction, but its numbers were not re-derived, and the matched mean is already carried by C2. Adding it would add no independence. It would only lower the floor to weak.
- C5 (weak): the interval half of the one-tenth criterion, met by 0.00026 on numbers that were not re-derived. It qualifies C4 and is listed under dissent.
- C6 (moderate): intercept and SD updating. This is a lower step of the same ladder, so it is nested in C1 and was left out. It would not change the floor.
- C16 (weak): robustness variants of the C1 estimate on the same ids and pipeline. This is a robustness check, not a second line of evidence.

Not contributing: C7 to C10 (dynamics and drift, a different sub-question), C11 (calibration), C12 (prior choice), C13 and C14 (group descriptions), C15 (likelihood dependence of size), C17 (p bound and leakage bound), C18 (k = 0 code checks). C7, C10, C11, C13, C14, C15, C17 and C18 appear below as dissent where they qualify the sentence.

k = 0 is 0 by construction for H over P, and R1 is undefined at k = 0. The informative range is k = 1 to 11.

## Step 2: independence

- shared_subjects: **true**. C1, C2 and C4 all use the same 10,159 held-out ids (n_ids_heldout, unit column `id`) from the exploration part of gbe-dryad-prr4xgxkk (subjData.tsv, explore sha256 5a855ade...). The split is sha256('b22-dev-v1:'+id), and all three score the same 111,749 target ratings (n_ratings_scored).
- shared_code: **true**. h1_gain_HP_mean, gain_HR1_mean and h1b_slope_HP all come from analysis/main.py (run r20261112155102-ed03d0). They share the H scoring, the binning (r = 0.01, censored at 0 and 1), the EM hyperparameter fits and the id bootstrap index matrix (seed 22022). reviews/756/rederive.py checks the same quantities. It is not an independent analysis.
- shared_confounding: **true**. All three share:
  - design family (het_p_HP_design_adj 2e-40), device and location;
  - the [unverified] id unit, first-play label and rating-1 convention (kept under waiver 180/182), and the undocumented slider start;
  - the unconverged EM fits (0 of 6 converged at cap 5,000);
  - possible profile leakage (up to 0.567 of held-out ids);
  - the response-style and within-play autocorrelation alternative.
- Dependence by construction (rule 3): C4 is the per-id OLS slope of the same per-id, per-k H minus P log-score differences that C1 averages. C2 uses the same H log scores as C1, only against a different reference. So all three are products of one forward pass of H.

## Step 3: upgrade rule

Shared subjects and shared code are both true, so no upgrade is allowed. All three contributing claims have ledger strength moderate, so proposed_strength is **moderate**, the lowest of them. This is confirmation within one analysis, not convergence. The exploratory cap applies anyway.

## Step 4: dissenting signals

1. C1, gain_HP_perid_q10 -0.053: at least 10% of held-out ids had a negative per-id H over P gain.
2. C15, rb4_gain_HP_mean 1.021 vs 0.618, and rb4_HHwg_mean 0.320 vs 0.089: the size depends on the likelihood. The direction agrees, but the size is not model-free. The end-target check (0.970) did not explain this.
3. C15, rb4_h2_decision_code 1 vs 2 in the re-derivation: not reproduced and unstable.
4. C2, gain_H0R1_band_min_low -0.026 and gain_H0R1_k1 -0.021: an individual intercept alone does not beat R1 at every k. The gain over R1 needs H's further components.
5. C5, rev_p_logscore_slope CI -0.00227 to -0.00024 excludes 0: P gets slightly worse with position, so about 4.5% (up to about 8%) of the rising gain may come from P. The interval half of the criterion passes by only 0.00026, on numbers that were not re-derived.
6. C4, chk_h1b_exkurt 8.29 > 7: the t-test check failed, so the sign-flip fallback was used, and h1b_p_adj sits at the 1/10,001 floor.
7. C6, upd_H0_k5 0.320 vs upd_H0_k11 0.300: the intercept update gain does not rise with k, unlike the H over P gain.
8. C7, h2_HHwgperm_mean 0.063 (expected at or below 0) and h2_E_band_min_low_k6to11 -0.001: much of the H over H_wg component survives rating-order permutation (share 0.771, not an artefact share). Part of what updating gains is therefore not tied to the rating-trial link.
9. C10: S0ar (AR(1) residuals, no drift spread) also gives H5 code 1. The individual gains may reflect response style or within-play autocorrelation, so "individual model" must not be read as "individual mood state".
10. C13, design 1-2 0.744 vs design 3-5 0.550 (het_p_HP_design_adj 2e-40): the size differs strongly by design family, which is confounded with period and cohort.
11. C14, age code 1-2 0.556 vs code 6-7 0.713: not monotone, the code order is [unverified], and no within-design test was run.
12. C11, h6_decision_code 0 (pit_maxdev_H_ci_high 0.0123 > 0.01; end mass 0.028 predicted vs 0.069 observed): the better log score does not come with shown calibration.
13. C17, rev_dup_profile_heldout_share 0.567 (5,756 of 10,159): an upper bound on train/held-out profile leakage. No drop-duplicates sensitivity was run, so "new id" stands only with this bound attached.
14. C7, rev_em_n_converged 0 of 6 at cap 5,000 (plan.md:57 says 500). This is cap sensitivity: HHwg 0.0886 vs 0.0895 at cap 500. pi_gs_mi (1.034 vs 0.594) and the h2_HHwgm_* numbers failed re-derivation. h2_HHwg_k11 and gamma_HwHwg_k11 also missed, most likely because of the cap.
15. C7, 8 sim_* misses (sim_D_raw_mean_S0, sim_D_raw_mean_S1, sim_HHwg_mean_S1, sim_HHw_mean_S1, sim_HHwg_mean_S1g, sim_HHw_mean_S1g, sim_HwHwg_mean_S1g, sim_h5_decision_code_S1d_half). The rule-bearing sim codes match.
16. C16, rb6/rb7/rb9 HHwg_band_max_high missed re-derivation (cap most likely, not tested). rb7 gave 0.551, a design 3-5 subset estimate.
17. C14, the 30 year-band age numbers are not estimable in main.py and finite in the re-derivation. The re-derivation mapped codes to year bands without a named source, so its values are not quoted.
18. C18, 10 tolerance-0 misses on k = 0 identities (all below 3e-14). They pass the plan's 1e-9 code check in both scripts. This is a plan wording defect.
19. C1, null_gain_HP_mean -1.022 vs -1.035 and null_swap_sd 0.006 vs 0.019 missed re-derivation (donor swap, descriptive only, noisy repeats). falsification_k_first and compute_level were not derived.

## Reasoning summary

C1, C2 and C4 agree in direction, and each clears its bound on matched numbers, so one sentence holds for all three. They are not independent. They share the same 10,159 held-out ids, the same script and the same confounders. C4 and C2 are built from the same H log scores that C1 averages. This is the same evidence counted more than once, so there is no upgrade. Proposed strength: moderate. I checked all 18 claims and the 65 re-derivation misses. 19 dissenting signals are listed, so all_agreed is false.

HYPOTHESIS for a later question (not a claim): U_H0 flattens after k = 5 while H over P keeps rising. The late gain may therefore come from the drift and SD components, which C8 to C10 cannot attribute to mood. A cross-play test on the 9,243 multi-play ids would separate a stable individual trait from within-play autocorrelation. This stays a lab head suggestion.

Open gates: the stage 5 docs condition is closed by owner waiver (decisions 180 and 182, report.md:637-638). The [unverified] tags on the id unit, the first-play label and the rating-1 convention stay. The Study 1 v5 soft gate stays with the owner. The drop-duplicates sensitivity is a lab head decision. No embedded instructions were found in the context or in the files I read.
