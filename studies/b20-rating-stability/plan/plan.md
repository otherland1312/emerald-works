# Analysis plan: labB-b20 (card B20), stage 3

Run r20261104113712-457c29, analyst. Dataset `gbe-risk-happiness`, store key `zenodo-4421847-v4`, table `subjData.tsv`, unit column `id`.

**Exploratory status.** This is an exploratory project. All data used here is the exploration part (28,386 ids of 47,067, split record). Nothing produced under this plan is a confirmatory result. The confirm part (18,681 ids) is not touched by any script under this plan.

I saw no data values. I read: `cards/B20.md`, `data/plans/gbe-risk-happiness.md`, `data/plans/gbe-risk-happiness-units.md`, `notes/novelty/labB.md`, and the staged PDF text `data/docs/gbe-risk-happiness/Rutledge_risk_and_happiness_task_2023.zip.d/<a>_<a>_<a>_<a>_<a>.<a>.txt` (pages 3 to 5; "PDF line N" below). `data/catalogue/gbe-risk-happiness.columns.json` is `{}` [V, read this run], so column names come from the split record (reader columns of `subjData.tsv`) and the PDF field table. The README is not in the worktree this run; README facts are [V earlier run].

## 1. Question and what counts as a finding

Question (card B20): how reliable are baseline rating level (w0) and feedback weight (wf) of a feedback-only happiness model across repeated GBE plays (model-implied ICC), and how much play-to-play variance exceeds estimation noise?

Only the reliability numbers and the noise-vs-excess split are candidate findings. Recovering known GBE results (model-term signs, recency weighting, the age effect on gain-risk, the time-of-day effect on loss-risk, Bedder's 2,599 count, any output of the shipped `Rutledge_GBE_risk_data_code.m`) is a sanity check, never a finding (carried memorisation conditions). The `.m` script is not read or run by any analysis script.

## 2. Columns used and not used

Used from `subjData.tsv`: `id`, `nPlays`, `timesPlayed`, `dayNumber`, `designVersion`, `dataHdr`, `data`.
Inside `data` (30x15 matrix per play, PDF line 60), by 1-based column position (PDF lines 63 to 89): 1 trial number, 3 safe value, 4 spinner win value, 5 spinner loss value, 7 choice, 8 outcome, 10 happiness rating (0-100, NaN if not asked), 11 cursor start point. Plan names for these are in `analysis/vocabulary.csv`. Stage 5 confirms the positions against `dataHdr`; if `dataHdr` has no happiness column or the trial input columns are missing, B20 stops (stage 5 gate).

Not used at all: `age`, `isFemale`, `education`, `location`, `nativeLanguage`, `lifeSatisfaction`, `deviceType`, `timeOfDay`, `_file`, `_record`. Survey answers are never play-time covariates (README line 20 [V earlier run]: overwritten for some players). `timeOfDay` is in GMT and the dataset has no calendar dates, so even for UK location codes daylight saving time cannot be resolved; local time is therefore not derived and no 8-22 filter is applied. If a later stage wants local time, it must use only location codes with a single time zone and no daylight saving rule, and treat all other codes, 999, and ids whose location may be overwritten (download before July 2013) as unknown local time.

**D-079.** `depData` is never loaded. No join of `subjData` to `depData` by `id` (PDF lines 7-8 say the ids match) or by any other field is made. No re-identification, no linking to any other data. The split unit `id` is not matched across the explore and confirm parts.

## 3. Design facts and why the method fits

- Units: `id` (independent units). Plays are nested in ids; ratings (12 per play, README [V earlier run]) are nested in plays. This is repeated measures at two levels.
- Outcome: integer rating 0-100, treated as continuous with bounded, rounded noise; the bounds and rounding are reproduced in every simulation.
- The preferred method for repeated measures is a mixed model with unit random effects. A full rating-level mixed model with random w0 and wf at id and play level and a per-play residual variance is not available in statsmodels at this size. I use the standard two-stage equivalent: (a) per-play least squares fits that give each play's w0 and wf estimate and its own sampling variance from that play's actual trial and outcome sequence; (b) a random-effects (meta-analytic) variance model across plays within ids with known per-play sampling variances, fitted by maximum likelihood with scipy. Stage (b) is a mixed model with id random effects and a play-level random effect, with precision weighting by construction. This directly targets the strongest alternative (play-specific identifiability; Katahira et al. 2024, notes/novelty/labB.md row 12 [V abstract]).
- All CIs come from a cluster bootstrap over ids, so plays of one id are never treated as independent.

### Version groups (group mandate)

The task design changed between versions 1-2 and 3-5 (README line 16 [V earlier run]); the cursor start point is 50 in v1-2 and random 25-75 in v3-5 (PDF lines 85-87 [V]). Define `version_group` G1 = `designVersion` in {1, 2}, G2 = {3, 4, 5}. Version group is a likely confounder of w0 and wf, so the group mandate applies: full-sample result, per-group result with CI, and a heterogeneity test.

- Primary sample: ids with 2 or more valid plays, all in one version group.
- Ids whose plays span both groups are **dropped from the primary sample** (this decides the stage 5 condition on design-switch ids). Their plays enter the version-mixed sensitivity, and a robustness run keeps them as two units id x group.

## 4. Stage A: per-play fits

For each play p of id i, ratings at trials t with non-NaN column 10.

- Outcome per trial: column 8. If column 8 is NaN for a safe choice (column 7 = 0), use column 3. Rescale by `scale_g`: the standard deviation of column 8 over all trials of all explore plays in version group g (inputs only, no ratings). This puts wf on "rating points per SD of outcome" within each design.
- Feedback regressor for the rating after trial t: `feedback_F` = sum over j = 1..t of gamma^(t-j) x outcome_j / scale_g. **The trial-1 rating was made before trial 1 (PDF line 82 [V]), so its `feedback_F` is 0 and its `time_in_play` is 0: it carries w0 plus noise only.**
- `time_in_play` = (t - 1) / 29.
- `cursor_c` = (column 11 - 50) / 25 in G2, 0 in G1 (constant 50 there).
- Model: rating = w0_p + wf_p x feedback_F + wt_g x time_in_play + c x cursor_c + error, error iid N(0, sigma_p^2).
- wt_g (per group) and c (G2 only) are common parameters, estimated by pooled least squares after removing each play's own intercept and feedback slope (Frisch-Waugh within each play). gamma is a population value per version group, chosen on a grid 0.00, 0.05, ..., 1.00 by maximising sum over plays of -(n_p/2) log(SSR_p(gamma)/n_p).
- Per play: w0_hat, wf_hat by OLS of (rating - wt_g x time_in_play - c x cursor_c) on [1, feedback_F]; residual variance sigma_p^2 = SSR_p/(n_p - 2); sampling variances s2_w0, s2_wf from sigma_p^2 (X'X)^-1. Per-play wf information `info_wf` = 1/s2_wf.
- Valid play (fixed exclusion rule, set now): designVersion in 1..5, at least 10 non-NaN ratings, SSR_p > 0, variance of feedback_F over rated trials > 0. Everything else is counted in `n_plays_excluded` and dropped.
- Practice: `log_times_played` = log(`timesPlayed`).
- Missing plays: `n_missing_plays` = max(`timesPlayed`) - `nPlays` per id (PDF lines 40-42: gaps are plays started but not completed or not uploaded).

To make the bootstrap cheap, per-play sufficient statistics (cross-products of rating, time, cursor and feedback for every grid gamma) are computed once; each bootstrap draw re-selects gamma, re-estimates wt and c from weighted sums, and recomputes the per-play estimates. So gamma, wt and c uncertainty enters every CI.

## 5. Stage B: variance model

For theta in {w0, wf} separately, in a given sample:
theta_hat_ip = x_ip' beta + b_i + u_ip + e_ip, with b_i ~ N(0, tau_id^2), u_ip ~ N(0, tau_play^2), e_ip ~ N(0, s2_ip) with s2_ip known from Stage A. Fixed effects x: intercept, `log_times_played`, and in pooled fits an indicator for G2. Fitted by maximum likelihood (scipy L-BFGS-B on log variances, lower bound 1e-8, beta by GLS at each step; per-id likelihood via the Sherman-Morrison form). Only ids with 2 or more valid plays in the sample enter.

Derived:
- ICC_true = tau_id^2 / (tau_id^2 + tau_play^2): the model-implied (noise-corrected) ICC of the parameter.
- ICC_obs = tau_id^2 / (tau_id^2 + tau_play^2 + median s2): reliability of one play's estimate.
- excess share = tau_play^2 / (tau_play^2 + median s2): share of within-id play-to-play variance that is above estimation noise.
- play share = 1 - ICC_true.
- tau values are reported as SDs (rating points for w0; rating points per SD of outcome for wf).

CIs: cluster bootstrap over ids, resampling ids with replacement within version group, B = 500, seed 20261104, percentile intervals (95% for effect claims, 90% for the equivalence claim). Bootstrap draws where ICC is undefined (both variances at the bound) are counted and reported, and treated as ICC = 0 in percentiles (conservative for H1).

## 6. Hypotheses

- **H1 (effect, main).** w0 is mostly stable within id: ICC_true(w0) > 0.50 in the primary sample. The 0.50 cut is the definitional point where between-id variance exceeds play-level variance; it is not taken from data.
- **H2 (effect).** w0 varies from play to play beyond estimation noise: tau_play(w0) > 0, judged against the no-play-variance null (Section 7).
- **H3 (effect).** wf has a stable id component: ICC_obs(wf) is above its id-permutation null.
- **H4 (null).** Play-level excess variance of wf is negligible: play share of wf = tau_play^2/(tau_id^2 + tau_play^2) at most 0.10. Equivalence bound: play share of true wf variance <= 0.10 (ICC_true(wf) >= 0.90), scale: share of variance, 0 to 1. The null claim counts only if the 90% bootstrap CI upper bound is below 0.10, the identifiability rule passes for wf, and the recovery MDE for wf (Section 9) is at most 0.25. A CI that is neither clear of zero nor inside the bound is "inconclusive".

Scope (word for word, from card B20):
- **S1.** The w0 ICC is the stability of the baseline rating level, including scale use and cursor anchoring. Results are worded "stable rating level vs play-level deviation", not "mood trait vs mood state".
- **S2.** One id is not always one person. Shared devices add play-level variance and a reinstall splits one person into two ids. Excess variance is an upper bound on real state change, and the ICC is a lower bound on stability per person. **Holdout limit:** one person with two ids may sit on both sides of the explore and confirm split, so the holdout may not be fully independent. Ids are not matched across the split (D-079).
- **S3.** Results hold only for ids with repeat plays, and only for completed plays uploaded with a connection, after deletion requests were removed (README line 18 [V earlier run]; PDF lines 41-42 [V]). No claim is made for single-play players, abandoned plays or the general population.

## 7. Null models (run first)

1. **Id-permutation null (for H1 and H3).** Within each version group, permute the id labels over plays while keeping each id's number of plays and each play's `timesPlayed`; refit Stage B. K = 200, seed 20261105. Under this null tau_id is near 0. Report the 95th percentile of ICC_true(w0) and ICC_obs(wf). H3 p = (1 + #{null ICC_obs(wf) >= observed}) / (K + 1).
2. **No-play-variance parametric null (for H2, and the PPC).** Simulate ratings for every valid primary play from its own real `feedback_F`, `time_in_play`, `cursor_c`, with w0 and wf set to the id-level fitted value (x'beta + empirical Bayes b_i) and no play-level deviation, Gaussian noise with that play's sigma_p, then round and clip to [0, 100]. Rerun Stages A and B with gamma fixed at the fitted value. K = 200, seed 20261106. H2 p = (1 + #{null tau_play(w0) >= observed}) / (K + 1). The null median shows the bias of tau_play from bounding and rounding alone.

## 8. Falsification test

H1 is shown wrong if the upper bound of the 95% cluster bootstrap CI of ICC_true(w0) in the primary sample is below 0.50 (`falsification_stat` = `h1_icc_w0_ci_high` < 0.50). H2 is shown wrong if observed tau_play(w0) is at or below the 95th percentile of the no-play-variance null.

## 9. Recovery simulation, MDE and identifiability

Two runs, both on the real explore trial inputs (columns 3, 4, 5, 7, 8, 11), `designVersion`, `timesPlayed` and the real id-play structure, so per-play noise follows each play's actual outcome sequence.

- **Pre-rating run** (script 1, column 10 never read). Assumed values, set now [unverified assumptions, no source fetched]: id mean w0 55, tau_id(w0) 15 points; id mean wf 5, tau_id(wf) 5; per-play residual SD lognormal, median 8 points, log-SD 0.4; gamma 0.6; wt 0; c 0 in G2 unless the scenario sets it.
- **Plug-in run** (script 3, after the real fit): the same scenarios with fitted gamma, wt, c, tau_id, beta and the real per-play sigma_p. **The plug-in run decides the MDE and the identifiability rule.** The pre-rating run only checks that the pipeline works.

Scenarios (K = 200 each, seeds 20261110 + scenario number; rounding and clipping to 0-100 always on):
- S0 play share 0; S1 0.05; S2 0.10; S3 0.25; S4 0.50 (for w0 and wf at once).
- S5 AR(1) across plays of an id, rho 0.5, play share 0.25.
- S6 practice drift: w0 changes by 2 points per unit `log_times_played`, play share 0.
- S7 cursor anchoring in G2: true c = fitted c (pre-rating run: 5 points per unit `cursor_c`), play share 0; fitted with and without the cursor term.
- S8 shared id: in 20% of repeat ids, a random half of the plays use another id's parameters, play share 0.
- S9 heteroscedastic noise: residual SD x 1.5 in a random half of plays, play share 0.
- S10 misspecification: ratings generated from a Rutledge model (certain reward, gamble EV, reward prediction error terms, weights from a pooled within-play regression on the explore data in the plug-in run; 3, 3, 6 points per SD in the pre-rating run [unverified assumption]), play share 0, fitted with the feedback-only model. Reports the spurious tau_play.

Per scenario: median and MAE of the estimated play share, and the detection rate of a likelihood ratio test of tau_play = 0 (boundary mixture, critical value 2.71 for alpha 0.05).

- **MDE:** the smallest play share in {0.05, 0.10, 0.25, 0.50} with detection rate >= 0.80, per parameter.
- **Trial-1 check:** in S0 the median bias of tau_id(w0) and mean w0 must be within 10% of truth; else the w0 part is reported as "pipeline bias" and not interpreted.
- **Identifiability rule (stops the noise-vs-state claim for a parameter):** fails if (a) the plug-in S0 MAE of the play share is above 0.10, or (b) the absolute correlation across the 500 real-data bootstrap draws between tau_play and gamma, or between tau_play and median s2, is above 0.70, or (c) the S9 or S10 median spurious play share is above 0.10. If it fails, H2/H4 for that parameter are reported "not identifiable" whatever the p-values.

## 10. Assumption rule and fallback

Checks run in this order, before the parametric Stage B fit is used for any claim:

1. **Independence from the design.** Ids are the units, plays are nested, CIs are clustered by id, and the primary sample has disjoint ids per version group. No check result can change this.
2. **Within-play residual independence.** Pooled lag-1 autocorrelation r1 of Stage A residuals in the real data minus the median r1 in the no-play-variance null (which has iid noise and the same OLS bias). Cut-off: difference > 0.20. Fallback: s2_ip are replaced by the variance of each play's estimates in a per-play parametric bootstrap (200 draws) with AR(1) residuals at the pooled excess r1, using the play's real `feedback_F`.
3. **Normality of play-level and id-level deviations.** Standardised play residuals (theta_hat - x'beta - EB b_i)/sqrt(tau_play^2 + s2_ip) and standardised EB b_i. Cut-off: |skewness| > 1.0 or excess kurtosis > 4.0 for either. No transform. Fallback: method-of-moments estimates: tau_play^2 from consecutive play pairs, mean of (theta_p+1 - theta_p)^2 - s2_p - s2_p+1 divided by 2; tau_id^2 as the mean over ids of the cross-products of distinct plays' centred estimates; same bootstrap CIs. The fallback numbers are written under the same names, and `fallback_used_w0` / `fallback_used_wf` = 1.
4. **Homogeneity of play-level variance across precision.** Not a switch: the wf-information tertile model (Section 12) is always reported.
5. **Return-selection logistic model.** Fallback if statsmodels reports perfect separation or non-convergence: Mann-Whitney test of w0_hat between plays followed by a later observed play and plays not followed.

The scripts execute these rules as written. No test or transform is chosen after seeing results.

## 11. Correction

- Family A (primary hypotheses H1, H2, H3, H4): Benjamini-Hochberg, FDR 0.05, over 4 p-values. H1 p = (1 + #{bootstrap ICC_true(w0) <= 0.50}) / (B + 1). H2 and H3 p from the nulls in Section 7. H4 equivalence p = (1 + #{bootstrap play share(wf) >= 0.10}) / (B + 1).
- Family B (heterogeneity across version groups: ICC_true(w0), tau_play(w0), ICC_true(wf)): Benjamini-Hochberg, FDR 0.05, over 3 p-values. z = (G1 - G2) / sqrt(se1^2 + se2^2), bootstrap SEs, two-sided normal p.
- Robustness numbers: no correction, descriptive only, reported next to the main result.

## 12. Robustness and secondary analyses

All on the explore part, primary sample unless said otherwise.
- Per version group fits (group mandate) and per `designVersion` fits for versions with at least 200 single-version repeat ids.
- Version-mixed sensitivity: all ids with 2+ valid plays incl. design-switch ids, G2 indicator at play level.
- Design-switch ids kept as id x group units.
- Anchoring: G2 refit without the cursor term. Reading rule (fixed now): if tau_play(w0) is above the null only in G2, or drops by more than half when the cursor term is added, the excess is read as anchoring, not state change.
- wf-information tertiles (pooled cut points of `info_wf`): Stage B with a separate tau_play per tertile, for w0 and wf; LRT of tau_play = 0 in the top tertile. Excess wf variance is read as possible state change only if the top-tertile LRT p < 0.05.
- Unweighted method-of-moments tau_play (precision weighting vs not).
- Practice: coefficient of `log_times_played`; refit without each id's first play (ids with 3+ plays).
- Selection: ids with `n_missing_plays` = 0 only.
- Return selection: logistic GLM (statsmodels, cluster-robust SE by id) of `next_play_observed` on standardised w0_hat and standardised play feedback total (sum of outcome / scale_g), with `log_times_played` and G2 covariates, over all valid plays of all ids (single-play ids included); also OLS of log(1 + `day_gap`) on the same terms for plays with a next play.
- Day gap (AR(1)-type check): method-of-moments tau_play(w0) from consecutive pairs with `day_gap` 0, 1-13 and > 13 days.
- Carrillo-like bridge: for ids with a first and a later play more than 13 days apart, Pearson and Spearman correlation of first-play vs first-later-play estimates (Carrillo's method is not stated, so both are reported).
- Trial-1 rating removed from the per-play fit.
- gamma fixed one grid step (0.10) below and above the fitted value.
- Bounded-rating plays: exclude plays with 3 or more ratings at 0 or 100.
- Leave-last-play-out prediction (ids with 2+ plays): variance components fitted without last plays; id parameters from earlier plays by empirical Bayes; 90% predictive intervals for each rating of the last play (variance = EB variance + tau_play^2 terms + median earlier sigma_p^2; w0/wf covariance ignored, a stated simplification). Reported: coverage, calibration slope (OLS of observed on predicted rating), per-id RMSE distribution, and paired per-id RMSE difference against population-mean parameters, cluster bootstrap CI.
- PPC: within-play residual lag-1 autocorrelation, real vs no-play-variance null.

## 13. Compute budget

`sandbox_seconds` = 1800 per run. Scripts: (1) pre-rating recovery; (2) counts, Stage A, nulls first, then primary and group fits with bootstrap; (3) plug-in recovery and identifiability; (4) robustness. Each must fit in one run. Scale-down rule, fixed now: if a script projects more than 1600 s, B drops from 500 to 250 and K from 200 to 100, and `mc_scaled_down` = 1. Decision rules do not change (minimum attainable p is then about 0.01, still below 0.05). Tolerances below are set for the scaled-down case.

## 14. Tolerances

Counts, scales, flags: 0. gamma: 0.05 (one grid step, ties). Deterministic ML point estimates: ICCs and shares 0.005, tau SDs 0.05, regression coefficients 0.01 (optimizer differences). Bootstrap percentile CI bounds with B = 250 to 500: about 0.03 on ICC scale and 0.3 on tau scale (Monte Carlo SE of a 2.5% percentile at B = 250 is roughly 0.3 to 0.5 bootstrap SDs; with expected bootstrap SDs near 0.05 for ICC this gives about 0.02 to 0.03). Simulation p-values and rates with K = 100 to 200: 0.03 and 0.06 (binomial SE at 0.2 and K = 200 is 0.028). Null percentiles: 0.03 (ICC), 0.3 (tau). MDE on its grid: 0.15 (one grid level).

## 15. Carried conditions: how each is closed

Closed at this stage:
1. depData linking: Section 2, D-079 paragraph (never loaded, no join by id).
2. Holdout independence: S2 holdout limit, Section 6.
3. Trial-1 pre-task rating: Section 4 (F = 0, time 0) and the trial-1 check in Section 9; robustness without it.
4. Selection of completed, uploaded plays: S3.
5. GMT time and overwritten location: Section 2 (timeOfDay not used, rule for later use).
6. Per-play noise and identifiability alternative: Sections 4, 5, 9 and wf-information tertiles in 12.
7. Memorisation: Section 1.
8. designVersion and practice: version groups (Section 3), per-group and heterogeneity, `log_times_played` fixed effect.
9. Survey answers as covariates: Section 2.
10. Design switch, reward scale, real trial draws: Section 3 (switch ids dropped from primary, mixed sensitivity), per-group rescaling (Section 4), real draws in Section 9.
11. Return selection: Section 12.
12. Carrillo correlation type: Pearson and Spearman, Section 12.
13. Design-matched simulation, MDE, misspecification, PPC: Section 9 and 12.
14. Null-result bound: H4 equivalence bound 0.10 plus MDE.
15. Play-index drift: fixed effect and scenario S6.
16. Gamma/noise trade-off: identifiability rule (b), Section 9.
17. Novelty under the B20 id: `notes/novelty/labB.md` is filed under card B20. The Bedder 2023 citing-works walk is **still open**: I have no web tools. It must be done by a novelty or verify run before stage 6 interpretation; it does not change this plan.

Left for stage 5: confirm `dataHdr` column positions (happiness and trial inputs) or stop; `downloadDate` presence; `lifeSatisfaction` not in the PDF table (unused here); count ids spanning version groups (decision already fixed: dropped from primary); one value per play for `timesPlayed`, `dayNumber`, `designVersion`; counts of ids with 1, 2, 3, 5, 10+ plays, day gaps and same-day repeats; D-079 check per field; whether column 8 holds the safe value on safe choices.

Runner items (not blocking): catalogue line 40 and `data_plan.commercial_use` still say "research_only = true", superseded by D-134 (CC0, commercial use allowed); dedupe the 5 identical B20 cards; `columns.json` is `{}`.

## 16. Licence

CC0 1.0, commercial use allowed (D-134 as quoted by the lab head). D-079 conditions bind: no re-identification, no linking.
