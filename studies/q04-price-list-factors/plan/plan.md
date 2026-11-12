# Analysis plan, project labQ-q04, card Q04 (stage 3, revision 1)

Run r20261026151939-5d832a, 2026-10-26. Role: analyst (statistician). Exploratory. Revises plan r20261026145758-e8c23b after critic REVISE r20261026151606-82abfa and lab head r20261026151921-c45ebb. Section 23 lists every change.

**Status of everything in this plan: exploratory.** All data used here is the exploration part of split r20261026103746, and within it only the 200-person pilot. Nothing produced under this plan is a confirmatory result. The 380 confirmation units are never read under this plan.

Tags: [V] I read the source in this run and quote or cite it; [V-note] a verify or novelty note quotes the source; [V-ledger] the ledger record quoted by the critic or lab head; [S] snippet or summary; [unverified].

Later scripts map names to data columns only through `analysis/vocabulary.csv`. Every column name below is spelled as in `data/catalogue/econographics.columns.json`.

**Expected R2 outcome, stated before any data.** With 6 minus screens in 2 families, and with the WTA/WTP valuation correlation reported as slightly negative in w23954 (section 9.3), the expected R2 result is "orientation and construct not separable at n = 200" or "undetermined". A failed r_V condition is not evidence against content. It only means the WTA/WTP pair cannot separate content from construct at this n.

---

## 0. Order of work

1. Before any real outcome is read: timing run, then the simulated recovery checks for model L (both loading arms) and for L-noP and L-noWTP (section 9.4). Simulated data only.
2. Gate 1 (stage 5 task per carried condition, but the pilot id list must exist before stage 4): pilot list, row base, never-switch codes, D missing pattern, sentinel check. The outcome coding rules in section 3 are fixed now and only filled in with Gate 1 facts.
3. Category collapse table from pilot marginal counts (section 3.4). No model is fitted before this table is frozen.
4. Null model (section 6), then all real fits.

## 1. Data, sample and units

- Table: `econographics.tab` only. README.txt says "All data is in econographics.dta. Other data files are derrived from that" [V-note, data/plans/econographics-units.md line 14]. The three derived tables are never loaded.
- Unit: `caseid`, one row per person; units_explore = rows_explore = 620 in all four tables [V-ledger, split r20261026103746].
- Analysis sample: the 200-person pilot = the first 200 exploration `caseid` values sorted by sha256(str(caseid) + "labQ-q04-pilot") (hex digest, ascending). Source: lab head r20261026145739-e0a83a and the charter. The 420 other exploration persons and the 380 confirmation persons are not used.
- Independence: persons are independent units (one YouGov respondent per row, one wave). Screens within a person are dependent. Every CI therefore resamples whole persons.
- Licence: CC0 1.0, commercial use allowed. Register row is `data/catalogue/econographics.md` (F4: the paths `data/catalogue/Q01-d1.md` and `Q04-dvn-igvofo.md` do not exist; verify note `Q04-survey-document-gates.md` section 4 [V-note]). The claim that `notes/scout/` has no files stays correct. Dataverse terms tab: owner item. YouGov terms [unverified].

## 2. Columns used

- Outcomes (26): the `...FirstRHSRow` columns listed in vocabulary.csv with role "outcome".
- Withheld-derived: every `...Min`/`...Max` column and every derived measure. Only the stage-5 Gate 1 `data_units` task reads the `...Min`/`...Max` columns of `econographics.tab`, and only to fix the coding in section 3. No model, index or covariate uses them. Name mismatch: `ambAversionMPL1Min` belongs to `ambAversion1FirstRHSRow`, `WTACertaintyMPL1Min` to `WTA1FirstRHSRow`, `WTPCertaintyMPL1Min` to `WTP1FirstRHSRow` (same for 2).
- Baseline Z: `birthyr`, `gender`, `educ`, `faminc`, `IQ` ("Number of IQ Questions Correct" [V-note, codebook-ddi.xml]), `CRT` ("Cognitive reflection test score (out of 3)" [V-note, codebook-ddi.xml]). Ability columns are my default (card does not name them); owner may confirm.
- Sensitivity only: `pew_churatd_pdl`, `weight` ("Case weight" [V-note]).
- Response-style indices c1 to c5: built inside each split from part-A (training-family) screens only (section 5). No withheld column is used.

## 3. Outcome coding (rule fixed now, Gate 1 fills in facts)

### 3.1 Offered categories per screen

Rows per screen J, counted from the x lists in the Survey Document [V, this run, pages in section 4]: probWeight 1-4: 17; ambAversion1 20, ambAversion2 18; WTA1 20, WTA2 18; WTP1 20, WTP2 18; distPreference 1-4: 13; timeDiscountMPL1 14, timeDiscountMPL2 17; riskAversionMPL1 20, MPL2 18, MPL3 19, MPL4 16; lossAversionMPL1 20, MPL2 20, MPL3 18, MPL4 16; compoundUrnsMPL1 20, MPL2 18.

- Standard (oriented) screens: first right-hand row j in 2..J (row 1 forced left, row J forced right), so J - 1 categories.
- T screens: j in 2..J, plus "never" (always left), so J categories. ("only the upper-left hand box checked, but not the lower right-hand box" [V, p. 27].)
- D screens: j in 1..J, plus "never" (all left), so J + 1 categories. ("No box should be checked by default. It could be the case that there are no cross-overs" [V, p. 20].)
- The row base (0 or 1) and never codes come from Gate 1. A screen whose observed `FirstRHSRow` values do not map onto this set is dropped before any model is fitted (cards/Q04.md:124). If a family, the plus group or the minus group loses all its screens, the project returns to the critic.
- D: if skipped and never-switch cannot be told apart in Gate 1, run both codings (missing = never; missing = missing). The second is robustness item 8.

### 3.2 Normalised row position p (used only for c1 to c5, the screen-out and CRPS)

p = (j - j_min) / (j_max - j_min) over the uncollapsed offered set, where "never" counts as one step past row J on T and D.

### 3.3 Missing outcomes

A missing `FirstRHSRow` on a non-D screen (or a D value Gate 1 classes as skipped) is dropped from that person's likelihood (missing at random given the model). Count: `n_missing_outcome_cells`. Persons with all screens of a held-out family missing do not contribute to that family's gain.

### 3.4 Rare-category collapse (fixed now, applied once to pilot marginal counts, before any fit)

Per screen, using full-pilot counts of each offered category: (a) from each end inward, merge an end category with count below 5 into its inner neighbour until both end categories have at least 5; (b) then merge any interior category with count below 5 into the smaller-count adjacent category (tie: towards the screen median category); repeat until all merged categories have at least 5. The same collapse table is used by every model, fold and sensitivity. If a training fold of 160 still has an empty category, that category is merged with its inner neighbour for that fold only, for all models in that fold. Row-level probabilities: a collapsed category's probability is split equally over its offered rows.

**Known leak, stated now.** The table is built from full-pilot marginal counts, which include the persons later held out in each fold. This is a small leak of marginal outcome information (category counts only, no person link) into the absolute benchmarks `logscore_row_k0`, `logscore_row_k1`, `crps_k0`, `crps_k1` and the calibration numbers. It applies identically to every model, so the gains (R1, R2, R2b, k*) are barely affected. The absolute benchmarks are reported with the note "collapse table from full-pilot counts (small marginal leak)". I keep one table because per-fold tables would give different category sets per fold and make the paired contrasts harder to read.

## 4. Screen groups, families and section map

- Plus (14): ambAversion1-2, riskAversionMPL1-2, compoundUrnsMPL1-2, riskAversionMPL3-4, lossAversionMPL3-4, lossAversionMPL1-2, WTA1-2. Minus (6): probWeightMPL1-4, WTP1-2. Not oriented (6): timeDiscountMPL1-2, distPreferenceMPL1-4 [V-note, notes/verify/Q04-stage2-screenshots-round5.md].
- Families for hold-out: U (ambAversion1-2, riskAversionMPL1-2, compoundUrnsMPL1-2), P (probWeightMPL1-4), V (WTA1-2, WTP1-2), D (distPreferenceMPL1-4), M (riskAversionMPL3-4, lossAversionMPL3-4), T (timeDiscountMPL1-2), X (lossAversionMPL1-2).

Section-to-screen map. Page = where the section and its MPL ladders are printed in the Survey Document FINAL [V, read in this run]. Column link = how the deposit column is tied to that section.

| Section | Pages | Columns | Column link |
|---|---|---|---|
| III.B.1 Fixed Amounts | 10-11 | probWeightMPL1-2 | ladder 2200..7000 and 3600..10000 [V p. 10]; column name and do-file comments [V-note] |
| III.B.2 Different Lotteries | 11-12 | probWeightMPL3-4 | ladders [V pp. 11-12]; column name [V-note] |
| III.C Ambiguity Aversion | 12-14 | ambAversion1-2 | ladders -1000..12000, -1000..9000 [V p. 13-14]; same ladders as III.P and III.S, so the link rests on the column name only [unverified] |
| III.D WTA | 15-16 | WTA1-2 | ladders 0..10000, 1500..9000 [V pp. 15-16]; sentinel `WTACertaintyMPL2Min==1500` [V-note] |
| III.E WTP | 17-18 | WTP1-2 | ladders [V pp. 17-18]; column name [V-note] |
| III.H Distributional | 19-20 | distPreferenceMPL1-4 | ladders [V p. 20]; sentinel fallback 10600 [V-note] |
| III.N Risk and Time | 27-28 | timeDiscountMPL1-2 | ladders [V p. 28]; sentinel `timeDiscountMPL1Min==4100` [V-note] |
| III.P Risk Aversion 1 | 31-33 | riskAversionMPL1-2 | ladders [V p. 32]; do-file comment "Risk aversion (III.P)" [V-note]; same ladders as III.C and III.S |
| III.Q Risk Aversion 2 | 33-34 | riskAversionMPL3-4 | ladders -500..5500, 600..4600 [V pp. 33-34]; sentinels -500, 600 [V-note] |
| III.R Loss Aversion | 35-37 | lossAversionMPL1-4 | ladders [V pp. 35-36]; sentinels -6000, -600 [V-note] |
| III.S Compound Urns | 38-40 | compoundUrnsMPL1-2 | ladders [V p. 39]; do-file comment "Compound urns (III.S.)" [V-note] |
| III.T Strategic Sophistication | 40-41 | none (number guessing, no MPL) | [V p. 40] |

The urn screen-to-column link (U family: ambAversion, riskAversionMPL1-2, compoundUrns) cannot be checked from ladders because all three sections share them. The card (line 67) marks it [unverified]; this stays. All three are in family U, so a swap inside U changes no family or group assignment.

## 5. Covariates

- Z (all fixed before any outcome; cut points from pilot covariates only):
  - age band: tertiles of `birthyr` in the pilot (numpy.quantile at 1/3 and 2/3, method "linear"; a value equal to a cut goes to the lower band), 2 dummies;
  - sex: `gender` 1 = male, 2 = female; 8 or 9 = missing category; dummies for female and missing (missing dummy only if any);
  - education: `educ` 1-2, 3-4, 5-6; 8 or 9 = missing category; 3 dummies;
  - income: `faminc` 1 to 16 cut at pilot tertiles; any other code (97, 98, 99) = "not reported"; 3 dummies;
  - `IQ`, `CRT`: standardised with training-fold mean and SD; a missing value is set to the training mean with a missing dummy.
- C, computed per split from part-A screens of each person (training and test persons alike):
  - c1: share of part-A T and D screens with "never"; 0 with a missing dummy if none in part A.
  - c2: share of part-A oriented screens with p = 0 or p = 1.
  - c3: share of part-A screens with p in [1/3, 2/3].
  - c4: 1 - mean |p - median p| over part-A screens.
  - c5: mean of (mean p over part-A plus screens, mean p over part-A minus screens).
  - C- = C without c5. All C columns standardised with training-fold mean and SD.

## 6. Null model (runs first among real fits)

What the data look like if nothing interesting is going on: each person's switch rows depend on Z and on one family-specific person factor per family, with no person factor shared across families. Script:
1. Fit model 0 + Z with the full specific-factor structure on the full pilot.
2. Simulate 50 data sets from it on the pilot's own Z values (seed 4404), applying the same collapse table and recomputing C.
3. Run the R1 pipeline on each (K = 5, one repeat, fold rule of 8.1): gain of 1 + Z + C over 0 + Z + C.
4. Report `null_r1_gain_mean` and `null_r1_gain_q95` (95th percentile, numpy.quantile, method "linear").
5. Monte Carlo CI of q95 (new): distribution-free order-statistic interval. With n null sets and F the Binomial(n, 0.95) cdf (scipy.stats.binom), choose ranks 1 <= l < u <= n minimising u - l subject to F(u - 1) - F(l - 1) >= 0.90 (ties: larger l). The interval is [x_(l), x_(u)] of the sorted null gains. For n = 50 this gives l = 44, u = 50, coverage about 0.91 (my arithmetic; the script computes it). If no pair exists (n too small), the upper end is +infinity and l is the largest rank with 1 - F(l - 1) >= 0.90. Reported as `null_r1_gain_q95_ci_low` and `null_r1_gain_q95_ci_high`.
6. Null-gain rule for H1 (applied only when the real gain is clear of the q95 CI): `r1_gain_mean` <= `null_r1_gain_q95_ci_low` falsifies H1; `r1_gain_mean` > `null_r1_gain_q95_ci_high` passes the null check; in between, "null comparison inconclusive" (reported, no effect on the R1 label).

Expected null gains are slightly negative (extra parameters). For rho, the null is the rho = 0 arms of the recovery check (9.4): `recov_l08_rho0_est_q05`, `recov_l08_rho0_est_q95`, `recov_l04_rho0_est_q05`, `recov_l04_rho0_est_q95`.

## 7. Factor model and estimation (numpy, scipy, statsmodels only)

- Cumulative-logit graded response bifactor model. For person i, screen s in family f, category c:
  P(y_is <= c) = logistic(tau_sc - x_i'b_s - lambda_s'theta_i - a_s eta_if).
  x_i = Z (and C when in the model). theta standard normal (orthogonal unless stated), eta_if standard normal, one per family, independent of theta.
- Specific factors: U, P, V, D, M free-sign a_s; T and X a_s = 1 with free variance (log scale). S-VD removes the V and D specific factors.
- Penalty (the same for every model unless a robustness arm says otherwise): Gaussian penalty with SD 0.5 on each covariate coefficient in b_s (covariates standardised), SD 2.0 on every loading and specific loading, none on thresholds. Reason: 160 training persons against about 16 covariates x 26 screens. Without shrinkage the 0 + Z + C baseline overfits and inflates every factor gain. The SDs are fixed now, never tuned. Robustness item 9 uses SD 1.0 and item 12 uses SD 5.0 (weak shrinkage).
- Consequence for interpretation: the shrunk baseline leaves some Z-related variance unexplained, which a factor with SD-2 loadings can absorb. So "beyond demographics" means "beyond demographics as shrunk with SD 0.5". The R1 label text carries this (section 10), and robustness item 12 shows how far the gain moves when the baseline is barely shrunk.
- Marginal likelihood by Gauss-Hermite quadrature (numpy.polynomial.hermite_e.hermegauss) with bifactor dimension reduction: outer grid over theta, inner 1-D integral per family. Points: 1 general dimension 21; 2 dimensions 15 x 15; 3 dimensions 11 x 11 x 11; inner specific 15.
- Estimation: EM with fixed quadrature (Bock-Aitkin). M-step per screen by scipy.optimize.minimize (L-BFGS-B) on the expected penalised complete-data log-likelihood. Latent parameters (rho in model L, testlet variances) are updated in the M-step. Thresholds are parameterised as tau_1 plus cumulative exp(log gaps). Constrained-positive loadings are on the log scale; rho = tanh(z).
- Convergence: change in penalised log-likelihood below 1e-6 x n_obs for 3 consecutive iterations, max 1000 iterations. Starts: thresholds from marginal cumulative logits, loadings 0.5 in the allowed sign, rho 0. Full-pilot fits use 3 starts (seeds 7101-7103) and keep the best. Fold fits use 1 start, with one retry (seed 7104) if not converged. Non-converged fold fits are counted (`n_fold_fits_nonconverged`); the person-family cells they serve are dropped from both models of that contrast.
- Code check: for k = 0, no penalty, one screen, the log-likelihood must match statsmodels `OrderedModel(distr="logit")` within 1e-4.
- Rotation for free k >= 2 (reporting only; held-out gains are rotation-free): varimax with Kaiser normalisation (numpy, tol 1e-6, max 500 iterations), each factor signed so its loading sum is positive, ordered by sum of squared loadings.
- Sign alignment in fold fits (reporting only): sign of theta_1 and each eta_f set to correlate positively with the full-pilot fit.

### Models

As card (cards/Q04.md:157-172): 0 + Z + C; k + Z + C (k = 1, 2, 3); RP (loadings +1, free variance); RPf; E + R (R positive on all 26; E positive on plus, negative on minus, free on T and D; orthogonal); Ep + R (E = 0 on minus); E alone; R alone; layout model L; S-VD versions of the R2 set and of L; reported-only models 0, 0 + Z, 1 + Z, 0 + C, 1 + C, RP + Z, RP + Z + C, RPf + Z + C-, E + R correlated + Z.

**Model L (F1).** F+ on the 14 plus screens only, F- on the 6 minus screens only, both variance 1, free rho = corr(F+, F-), loadings positive on the row scale, T and D on neither, plus Z and the full specific-factor structure. Each screen loads on one cross-family factor, so rho has no rotation freedom. F- is separated from the P and V specific factors because it spans two families.

**Variants.**
- L-SVD: model L without the V and D specific factors.
- L-noP (descriptive only): F- on WTP1-2 only. P screens stay in the likelihood with Z and the P specific factor and load on no cross-family factor. Because F- now sits on the same two screens as the V specific factor, the V specific factor is restricted to WTA1-2 only, in testlet form (a_s = 1, free variance). WTP1-2 carry no specific factor. This removes the free specific factor that would compete with F- on WTP1-2.
- L-noWTP (descriptive only): F- on probWeightMPL1-4 only. The P specific factor is dropped (F- takes its place on exactly those four screens). WTP screens stay in the likelihood with Z and the full V specific factor and load on no cross-family factor.
- Both variants are identification-checked by simulation (9.4) and never enter a label. They show which minus family drives rho.

**Why this method fits.** The outcome is one ordered categorical choice per screen (the first right-hand row). Persons are crossed with 26 screens in 7 families, and the question asks for calibrated probabilities over offered rows. A cumulative-logit latent-variable model gives a full predictive distribution over offered rows. It handles within-person dependence with person factors and within-family dependence with specific factors. This is the "persons crossed with items" row of the method table with person random effects; the 26 items are fixed effects. The fallback form (per-person summaries, then a test across persons) is used for every test across persons (gains are per-person summaries) and for r_V (9.3).

## 8. Held-out design and scores

### 8.1 Folds

Sort the 200 pilot `caseid` values ascending. For repeat r = 0..4: rng = numpy.random.default_rng(20261026 + r). Within each education stratum (educ band 1-2, 3-4, 5-6, missing; in that order) take rng.permutation of the stratum's ids, concatenate the strata in that order, and assign fold = position mod 5. The same folds serve every model and every family split, so all contrasts are paired.

### 8.2 Scoring

- In family split f and fold: fit on the 160 training persons with all 26 screens. For each test person, the posterior over theta comes from part A (all screens outside f, their specific factors integrated out); the predictive for family f has eta_f integrated out.
- Per-person, per-family score: l_if = log P(y_i,f | y_i,A, x_i) / n_if (joint over the n_if non-missing screens of family f), in nats per held-out screen, averaged over the 5 repeats.
- Per-person gain of model M1 over M0: g_if = l_if(M1) - l_if(M0). Person gain g_i = mean over the families with data.
- Aggregate gain = mean over the 7 families of (mean over persons of g_if).
- Absolute benchmark (row level): log score over offered rows = log P(category) - log(rows in category), per screen, mean over persons and part-B screens. Uniform baseline = mean of -log(number of offered rows).
- CRPS (comparability with Aguiar 2026, who reports marginal CRPS [V-note, notes/verify/Q04-gates-stage1.md:20]): discrete CRPS on the p scale from the marginal per-screen predictive distribution, the sum over support points of (F(p_j) - 1[p_obs <= p_j])^2 x (p_{j+1} - p_j). No head-to-head claim with Aguiar. A discretised Aguiar baseline is not built (TabFM weights non-commercial [V-note]).

### 8.3 Primary CI for gains

B = 2,000 person bootstrap replicates (seed 4401), each person's 7-family vector resampled as one unit, over the fixed per-person gains; percentile 90 percent CI. Known limit: no refit variance. The repeat-to-repeat SD is reported beside (`r1_gain_repeat_sd`).

### 8.4 Refit check (F3, descriptive only)

Bf = 100 replicates (seed 4403): resample pilot persons, assign folds by unique `caseid` (all copies of a person in one fold), refit 0 + Z + C and 1 + Z + C, K = 5, one repeat, all 7 families. Statistic: width of the 5th-95th percentile interval of the 100 replicate aggregate gains divided by the primary CI width. Its own 5th and 95th percentiles come from resampling the 100 replicate values 1,000 times. No threshold and no flag. It never enters a label.

### 8.5 Calibration and spread across persons

- Calibration slope s: within each repeat, one exponent s maximising the sum over test persons, part-B screens and families of log [p_c^s / sum_c' p_c'^s] on the collapsed marginal per-screen predictive distributions (scipy.optimize.minimize_scalar, bounds 0.05 to 5). s = mean over the 5 repeats. CI: the 2,000 person bootstrap of 8.3, with s re-estimated per replicate. (Pooled within a repeat, not per fold; 40 test persons per fold make s unstable.) Label: CI inside [0.9, 1.1] "calibrated"; CI fully outside "miscalibrated" (s > 1 underconfident, s < 1 overconfident); else "undetermined".
- Cumulative ECE: for every test person, part-B screen and threshold c, pair the predicted P(y <= c) with 1[y <= c]; 10 equal-mass bins of the prediction; ECE = sum_b (n_b / N) |mean prediction - mean outcome|. Difference k = 1 minus k = 0 with the bootstrap CI: CI below 0 "improves", above 0 "worsens", else "undetermined".
- Spread across individuals: SD, 10th, 50th and 90th percentiles of the per-person mean log score and of g_i; share of persons with g_i > 0.
- Reliability diagrams per family: description only.

## 9. Content against layout (F1, F2, construct confound)

### 9.1 Model L rho, CI method (F2)

- Point: full-pilot fit, best of 3 starts.
- Primary CI: refit person bootstrap Bb = 200 (seed 4402), model L refit on each replicate (start at the full-pilot estimate, one retry from seed 7104 if not converged); percentile 90 percent CI of rho. Same for L-SVD, L-noP, L-noWTP and for the mean F+ and mean F- loadings.
- Boundary rule (revised): a replicate is "at boundary" if |rho| > 0.99, or any F- loading < 0.01, or any specific-factor variance contribution < 0.01 (for T and X: the testlet variance; for U, P, V, D, M: the sum of squared specific loadings in that family; for the V testlet in L-noP: its variance). Plus-screen (F+) loadings are not part of the rule, because some plus screens may truly have cross loadings near 0. The share of replicates with any F+ loading < 0.01 is reported as description only (`fplus_low_loading_share`).
- Boundary replicates stay in the CI with their values. Replicates still non-converged after the retry are dropped and counted. If boundary plus dropped exceeds 10 percent of 200, the rho condition is "undetermined (boundary)". The same rule, with its own share, applies to L-SVD (`rho_L_svd_boundary_share`), L-noP and L-noWTP.
- Profile-likelihood cross-check, for L and L-SVD: rho fixed at -0.95, -0.85, ..., 0.95 (20 points) plus the MLE; 90 percent CI where 2 x (pl_max - pl(rho)) <= 2.706, ends by linear interpolation. **The profile is taken on the penalised log-likelihood pl** (loading penalty SD 2, covariate penalty SD 0.5). The chi-square(1) cut of 2.706 is therefore approximate. The refit bootstrap stays the primary CI; the profile is only an agreement check. "Agree" means the profile CI excludes 0 on the same side as the bootstrap CI. If they disagree, the rho condition is "undetermined (CI method)".
- This replaces the least-favourable-rotation rule everywhere, including the card's unblocks text. The E + R admissible rotation interval is reported as description only (grid of 3,601 angles over [-90, 90] degrees; ends and width).

### 9.2 Interpretation on the row scale (row direction is the same on all 26 screens [V-note, screenshots p. 6-7])

Content predicts rho < 0. A general row habit or a left-side habit predicts rho > 0. A minus-layout habit shared by P and WTP sits in F- variance and does not make rho negative. Shared fatigue or block-level position drift pushes rho positive (section 11).

### 9.3 Same-construct contrast WTA against WTP (binding for the content label)

- r_V: in the pilot, residualise the per-person mean p on WTA1-2 and the per-person mean p on WTP1-2 on Z by OLS (statsmodels), then take the Pearson correlation of the residuals. Percentile 90 percent CI from 2,000 person bootstrap replicates (seed 4401). Persons with no WTA or no WTP screen are excluded (count reported).
- Content on the same lottery predicts r_V < 0 (higher valuation: later switch on WTA, earlier on WTP).
- Caveat fixed now: NBER w23954 reports on 3,000 US adults that "Across all respondents, the correlation is slightly negative" for WTA and WTP [V-note, notes/verify/Q04-gates-stage1.md:58]. A near-zero or slightly negative valuation correlation implies r_V near 0 or slightly positive even with pure content and no habit. So r_V > 0 cannot be read as habit, and a failed r_V condition is not evidence against content. Whether w30836 or w23954 includes the IGVOFO wave is unsettled [unverified]. Conservative default: the WTA/WTP result is labelled "replication of a possibly published in-sample relation", never a finding.
- r_V states: CI upper < 0 "same-construct content-consistent"; CI lower > 0 "co-move (habit-like or WTA/WTP disconnect, not separable)"; else "undetermined".
- r_V is a required condition for the content label (9.5). It is not part of any falsification rule.

### 9.4 Recovery checks (before any real fit, simulated data only)

Common settings: n = 200, no Z, the design's offered categories (thresholds equally spaced on the logit scale between -3 and 3), specific loadings 0.6, testlet variance 0.5. Each simulated set is fitted with the same model and estimator as the real data and gets its profile 90 percent CI (penalised, as 9.1). The bootstrap is too costly here.

- Model L, two loading arms (new: second arm):
  - arm l08: cross-family loadings 0.8 on all F+ and F- screens;
  - arm l04: cross-family loadings 0.4 (closer to the weak cross-measure links Frey et al. 2017 report).
  - True rho in {-0.3, 0, 0.3}, 100 sets per rho per arm (seed 4405 for l08, 4407 for l04).
  - Rule: "not identified at this n" if, in either arm, the |bias| of the mean rho estimate > 0.1 or the profile CI coverage < 0.80 at any of the three values. Identification must pass in both arms. If it fails, the rho condition cannot be met and neither the content label (H2) nor the habit label (H3) can be given. The same check covers L-SVD, which has fewer specific factors than L.
- L-noP and L-noWTP (new), each simulated from its own structure (7, Variants), arm l04 only, true rho in {-0.3, 0}, 100 sets each (seed 4408 for L-noP, 4409 for L-noWTP). Same rule. A variant that fails is reported as "not identified at this n"; its rho is still shown, with that note. Variants are descriptive only. I use only the l04 arm for them because it is the harder arm and they never enter a label.

### 9.5 R2 rule, content label (card R2 with the binding additions)

G_E, G_R, G_minus as in the card (fits with Z, no C, full specific structure), 90 percent CIs per 8.3. delta = 0.05 nats per held-out screen.

The content label "the cross-family signal follows option content (risky against sure or safer side)" needs **all** of:
1. `g_e_ci_low` > +0.05;
2. `g_r_ci_low` >= -0.05 and `g_r_ci_high` <= +0.05;
3. rho condition: `rho_L_ci_high` < 0, the model L recovery check passed in both arms (9.4), `rho_L_boundary_share` <= 0.10, and `rho_L_prof_ci_high` < 0 (bootstrap and profile agree);
4. `g_minus_ci_low` > 0;
5. `r_V_ci_high` < 0;
6. S-VD repeat: `g_e_svd_ci_low` > +0.05; `g_r_svd_ci_low` >= -0.05 and `g_r_svd_ci_high` <= +0.05; `rho_L_svd_ci_high` < 0 with `rho_L_svd_boundary_share` <= 0.10 and `rho_L_svd_prof_ci_high` < 0; `g_minus_svd_ci_low` > 0.

If 1 to 4 and 6 hold but 5 does not (r_V "undetermined" or "co-move"), the label is "orientation and construct not separable at n = 200". This is the expected outcome.

Other labels as in the card: "plus-format factor (content and layout not separable)" (G_E above +delta, rho condition not met; add "with a positive plus-minus row covariance (habit-like)" if `rho_L_ci_low` > 0 with recovery passed and boundary share <= 0.10); row position; both; neither; worsens; undetermined; "undetermined (specific-factor sensitive)" if S-VD gives a different label. If R1 is not "single-session cross-family factor", prefix "net of Z only:". Every R2 label carries the limitation text "deployed screen order unverified (design document dated 2020, fieldwork 2016)".

Reported beside: rho in L, L-SVD, L-noP and L-noWTP with CIs and boundary shares (which minus family drives rho); mean F+ and F- loadings with CIs; `fplus_low_loading_share`; mean R loading in the plus and minus groups at both rotation ends; R2-pairs (WTA against WTP; probWeightMPL1-2 against riskAversionMPL1-2, description only).

### 9.6 R2b, habit label, and R2c

Baseline 0 + Z + C-: A = gain of RP + Z + C- over 0 + Z + C-; B = gain of 1 + Z + C- over RP + Z + C-. Card labels (cards/Q04.md:217-219) are reported as written.

The habit label (H3) "the cross-family signal is a general tendency to switch early or late" needs **all** of:
1. `rho_L_ci_low` > 0, the model L recovery check passed in both arms, `rho_L_boundary_share` <= 0.10, and `rho_L_prof_ci_low` > 0;
2. `r2b_A_ci_low` > +0.05;
3. `r2b_B_ci_low` >= -0.05 and `r2b_B_ci_high` <= +0.05.

Why the rho condition stays: R2b alone cannot tell an equal-size row tendency from an equal-size content factor on screens of one orientation; a positive plus-minus covariance is what says the shared tendency ignores option content. The label always carries "a positive rho can also come from shared fatigue or block-level position drift (section 11); deployed screen order unverified".

R2c: correlations of theta_1 test scores with c1 to c5, description only.

## 10. Other decision rules

- delta = 0.05 nats per held-out screen (card, fixed; about a 5 percent geometric-mean lift in the probability of the chosen row).
- R1 (card): gain of 1 + Z + C over 0 + Z + C. CI above +delta "single-session cross-family factor beyond demographics, ability and style indices"; CI inside [-delta, +delta] "no cross-family signal beyond Z and C"; CI below -delta "factor 1 worsens held-out prediction"; else "undetermined". Every R1 label carries two limitation texts: "demographics and ability enter with ridge SD 0.5 (shrunk baseline; see the SD 5 arm)" and "deployed screen order unverified; T and D held out at fixed survey positions".
- k* (card stopping rule), steps 0 to 1, 1 to 2, 2 to 3, fixed sequence. Prior from Frey et al. 2017 ("only one specific factor that captured common variance across behavioral measures", as quoted in the carried condition from notes/novelty/labQ.md; I did not re-read it): k* = 0 or 1 is likely and informative. Known values reported beside k*: Aguiar 2026, 2 and 7 retained components [V-note]; the deposit's 6 components (avgEconComponent1-6 columns [V]). Agreement counts as replication of published structure, not a finding.
- Memorisation label (one label): high for factor structure, low for the held-out log score, calibration, family hold-out and rotation-free rho. Analyst numbers that match published values are checked against the actual output file.
- Wording: no second wave, so never "trait".

## 11. Survey position and order (three cases)

Survey Document p. 44, Section IV.D [V, read in this run]: "random1" is one of {{III.B.1, III.R}, {III.T, III.B.2, III.Q}}, "random2" one of {III.D, III.E}, "random3" one of {III.C, III.P, III.S}; "Then the ordering should be: III.N, random3, random2, random1, random3, random1, random2, random3, III.H, III.I, III.J, III.K, III.L, and III.M"; "Note that this leads to 24 different possible orderings." "YouGov will determine how the random ordering will be noted in the data file." The section-to-screen map with pages is in section 4. No order column exists in the deposit [V-note, econographics-units.md line 38]. The document title page says "May 24, 2020" [V-note, p. 1] against 2016 fieldwork, so the deployed order is [unverified]. The screenshot walk-through agrees for its one path (T "Section 1 of 16", D "Section 12 of 16") [V-note].

- Case 1, fixed position: T (III.N, always slot 1) and D (III.H, always slot 9). Unresolved confound: their per-family gains carry the sentence "T and D results cannot rule out survey position or fatigue". Robustness item 3 reports R1 over the five other families.
- Case 2, randomised independently of layout, not recorded: U (III.C, III.P, III.S) fills slots 2, 5, 8; V (III.D, III.E) fills 3 and 7, WTA and WTP in random order; the blocks {III.B.1 = P1-2, III.R = X and lossAversionMPL3-4} and {III.T (no MPL), III.B.2 = P3-4, III.Q = riskAversionMPL3-4} fill 4 and 6. Plus and minus screens have the same expected slot, and within V the WTA/WTP order is a coin flip. So position is not systematically tied to layout: bias is removed by design and only power is lost. Block-level drift would make P1-2 or P3-4 co-move with the plus screens in their block, which pushes rho positive, against the content label and towards the habit label. That is why the H3 label carries the drift caveat.
- Case 3, order recorded: does not apply. No person-level position covariate can be built. The expected slot is constant per screen and is absorbed by the screen thresholds.
- If the deployed order differed from the document, none of this holds. "Deployed screen order unverified" is therefore carried into the R1, R2 and R2b label texts (sections 9.5, 9.6, 10).
- This corrects notes/verify/Q04-screen-order.md:43 (a randomised but unrecorded order does not keep the confound; it adds noise).

## 12. Group mandate (R4)

- Grouping variables: education band, age band, sex, income band. Before R4, report eta (correlation ratio) between the full-pilot 1 + Z + C theta_1 EAP scores and each grouping. R4 runs for all four regardless of eta.
- Per band: mean g_i (R1 gain) with percentile 90 percent CI (2,000 bootstrap replicates within band, seed 4401), and band n. Missing, "not reported" and sex 8/9 are excluded from R4.
- Heterogeneity: Cochran Q = sum_g w_g (gbar_g - gbar_w)^2 with w_g = 1/SE_g^2 (SE_g = bootstrap SD), chi-square with G - 1 df (scipy.stats.chi2). Label "heterogeneous" if the Holm-adjusted p < 0.10 across the four grouping variables; "homogeneous within delta" if every pairwise band-difference 90 percent CI (independent bootstraps) lies inside [-delta, +delta]; else "no evidence of heterogeneity, not shown homogeneous". Groups are compared by CIs and Q only, never by significance in one band.

## 13. Assumption rule and fallback

1. Gain, rho, s, ECE and r_V CIs are bootstrap percentile CIs and need no normality. Pre-check: every per-person gain is finite; non-finite gains are counted and excluded from both models' cells.
2. Descriptive p-values for gains (against 0): one-sample t-test (scipy.stats.ttest_1samp) on per-person gains, only if sample skewness |g1| <= 1.0 and excess kurtosis <= 5.0 (scipy.stats.skew and kurtosis, bias=False). Fallback: sign-flip permutation test of the mean, 10,000 flips (seed 4406). No transform.
3. R4 Cochran Q: requires every band n >= 30 and per-band skewness |g1| <= 1.0. Fallback: permutation test of band labels (10,000 permutations, seed 4406), statistic = Q with the observed SEs.
4. r_V: Pearson of OLS residuals if both residual vectors have |skewness| <= 1.0; fallback Spearman correlation of the residuals with the same bootstrap.
5. The profile CI of rho relies on an approximate chi-square(1) cut on the penalised likelihood; its check is agreement with the bootstrap (9.1). If the MLE has |rho| > 0.99, the profile CI is reported with a boundary flag and the rho condition is "undetermined (boundary)".
6. Independence from design: one row per `caseid` (split record); all resampling is by person.
7. Identification of model L: the recovery rule of 9.4 in both arms. Fail: "not identified at this n".

## 14. Multiplicity

- Family A, R1: one primary contrast, 90 percent CI, no correction.
- Family B, the content label and the habit label: intersection-union rules (all conditions must hold), so each conjunction needs no correction (Berger 1982); 90 percent CIs unadjusted. For information, BH-adjusted p-values (FDR 0.05) for G_E, G_R, G_minus, rho (bootstrap) and r_V against 0.
- Family C, k*: fixed-sequence testing (a step is tested only if the previous one exceeded +delta), no correction.
- Family D, R4: Holm across the four grouping variables at alpha 0.10 (card).
- Family E, descriptive per-family gains (7) and per-band gains: BH FDR 0.05 on p-values against 0, reported only.
- Robustness checks and model L variants: no correction, descriptive.

## 15. Weights and response quality

- Primary: unweighted. Weighted sensitivity: `weight` normalised to mean 1 in the pilot, used in the penalised log-likelihood and in all means.
- Response-quality screen-out (fixed now): drop persons whose 20 oriented screens are all at p = 0 or p = 1, or all at one p (equal to two decimals). R1, R2 and k* with and without. It never changes a primary label; a label that changes is reported "sensitive to response quality".

## 16. Tolerances for key numbers (set before data)

Analyst and critic implement the same seeds and fold rule, so most numbers differ only by optimiser and quadrature details. Simulation-based numbers may differ by Monte Carlo error if the two implementations draw differently, so they get wider tolerances.
- Counts: 0.
- Gains and log scores (means over 200 persons, fold rule fixed): 0.01 nats. Gain CI ends: 0.015 (the bootstrap MC SE of a 5 percent quantile with B = 2,000 is below 0.001; the rest is optimiser variation).
- rho point: 0.03; rho bootstrap CI ends: 0.1 (with Bb = 200 and a rho SD near 0.3, the MC SE of a 5 percent quantile is about 0.045; about 2 SE); profile CI ends: 0.03; boundary shares and `fplus_low_loading_share`: 0.05.
- Recovery, arm l08: bias 0.05; coverage 0.08 (binomial SE 0.03 at 100 sets, difference of two independent runs about 0.042). Arm l04 and variants: bias 0.08 (rho estimates are more spread at loading 0.4; MC SE of a mean of 100 near 0.04), coverage 0.08. rho = 0 percentiles: 0.05 (l08), 0.08 (l04).
- Null gain mean: 0.01; null q95: 0.03; null q95 CI ends: 0.04. Two independent sets of 50 null runs give different order statistics; near the 95th percentile the spacing is of the order of the null gain SD, which I expect to be similar to the repeat SD scale (0.01 to 0.02 nats) [assumption].
- Calibration slope: 0.03; ECE and ECE difference: 0.005.
- r_V point: 0.01; r_V CI ends: 0.03.
- Refit width ratio and its percentiles: 0.25 (100 replicates; descriptive).
- Q statistics: 0.5; p-values: 0.02; eta: 0.02; loadings: 0.05 (point), 0.1 (CI ends); rotation width: 1 degree.

## 17. Cost (re-estimated)

Fits (7 families x 5 folds x 5 repeats = 175 per held-out model):
- Held-out primary and reported models: 24 x 175 = 4,200.
- Held-out sensitivities: weighted (6 models) 1,050; screen-out (6) 1,050; theta from part A 175; church 350; ridge SD 1.0 350; ridge SD 5.0 (new) 350; collapse threshold 10 350; D coding (if needed) 350. Total 4,025.
- Model L family on real data: full fits 4 variants x 3 starts = 12; bootstrap 4 x 200 = 800; profiles L and L-SVD 2 x 20 = 40.
- Recovery, model L: 2 arms x 3 rho x 100 sets x (1 fit + 20 profile points) = 12,600.
- Recovery, L-noP and L-noWTP (new): 2 variants x 2 rho x 100 sets x 21 = 8,400.
- Null model: 50 x 70 = 3,500. Refit check: 100 x 70 = 7,000. Full-pilot reporting fits about 30.
- Total about 40,600 fits. Under the 5 CPU-minute cap [unverified assumption] this is up to about 3,380 CPU hours, about 106 wall hours on 32 cores. Profile and recovery fits are warm-started and on 200 persons; each should take far less than the cap [unverified].
- Timing rule (not result-dependent): time 10 fits of 1 + Z + C and of model L on simulated n = 160 data. If the projected total exceeds 700 CPU hours, cut in this fixed order until under: (a) recovery profile grids 20 to 10 points (saves about 10,000 fits); (b) refit check with K = 3 (saves 2,800); (c) drop robustness items 9 and 10 (saves 700); (d) last: null sets 50 to 25 (saves 1,750; the q95 CI upper end then becomes +infinity, section 6). Cuts are reported.

## 18. Closure of carried conditions

From earlier stages (closed in the first plan, unchanged): F1 (9.1 to 9.5), F2 (9.1, 17), F3 (8.4), F4 (1), F5 (screenshot level, walk-through caveat), construct confound (9.3, 9.5), screen order (11), weights (15), response-quality screen-out (15), memorisation and k* framing (10), vocabulary split (vocabulary.csv), response-style leak (5), Frey 2017 (10), CRPS (8.2), R4 sex and income (12), cost (17).

From critic r20261026151606-82abfa and lab head r20261026151921-c45ebb (this revision):
- Major 1: r_V removed from the H2 falsification; H2 is falsified only by `rho_L_ci_low` > 0 with recovery passed and boundary share <= 0.10 (section 20). The expected R2 outcome is stated at the top and in 9.5; a failed r_V is not evidence against content (9.3).
- Major 2: L-noWTP drops the P specific factor; L-noP restricts the V specific factor to WTA1-2 as a testlet (section 7). Recovery checks for both (9.4), cost line (17), descriptive only.
- Major 3: structured H2 and H3 repeat the label rules of 9.5 and 9.6 condition by condition (section 19), including the G_R equivalence condition, the boundary rule and the S-VD repeat.
- Boundary rule restricted to |rho|, F- loadings and specific or testlet variances; F+ low-loading share is description (9.1).
- Recovery arm at cross loadings 0.4; identification must pass in both arms (9.4).
- Monte Carlo CI for null q95 and the "clear of the CI" rule (6); null-set cut moved last (17).
- Collapse-table leak stated (3.4).
- Weak-shrinkage arm SD 5 added and the "shrunk baseline" limitation put in the R1 label text (7, 10, 21).
- Section-to-screen map with Survey Document pages; urn column link [unverified]; "deployed screen order unverified" in R1, R2 and R2b label texts (4, 11).
- Profile on the penalised likelihood, cut approximate, bootstrap primary (9.1, 13).
- Cost updated (17).

Later stages: Gate 1 value checks (stage 5; split and data_units before any stage-4 read; the pilot list does not exist yet); memorisation labelling of k* and the WTA/WTP result (stage 6); terms tab (owner, before any external output).

## 19. Hypotheses (labels repeated word for word from 9.5, 9.6, 10)

- H1 (effect, positive): one cross-family person factor improves held-out prediction: gain of 1 + Z + C over 0 + Z + C > 0. Positive label needs `r1_gain_ci_low` > +0.05.
- H1n (null): no cross-family signal beyond Z and C: `r1_gain_ci_low` >= -0.05 and `r1_gain_ci_high` <= +0.05.
- H2 (effect, rho < 0, r_V < 0): content label needs all of (1) `g_e_ci_low` > +0.05; (2) `g_r_ci_low` >= -0.05 and `g_r_ci_high` <= +0.05; (3) `rho_L_ci_high` < 0, model L recovery passed in both arms, `rho_L_boundary_share` <= 0.10, `rho_L_prof_ci_high` < 0; (4) `g_minus_ci_low` > 0; (5) `r_V_ci_high` < 0; (6) S-VD repeat: `g_e_svd_ci_low` > +0.05, `g_r_svd` CI inside [-0.05, +0.05], `rho_L_svd_ci_high` < 0 with `rho_L_svd_boundary_share` <= 0.10 and `rho_L_svd_prof_ci_high` < 0, `g_minus_svd_ci_low` > 0. If (1)-(4) and (6) hold but (5) fails: "orientation and construct not separable at n = 200" (expected).
- H3 (effect, rho > 0, A > 0): habit label needs all of (1) `rho_L_ci_low` > 0, model L recovery passed in both arms, `rho_L_boundary_share` <= 0.10, `rho_L_prof_ci_low` > 0; (2) `r2b_A_ci_low` > +0.05; (3) `r2b_B_ci_low` >= -0.05 and `r2b_B_ci_high` <= +0.05.
- H4 (null): calibration slope s 90 percent CI inside [0.9, 1.1].
- H5 (null): at the k* stopping step, the gain of factor k* + 1 has its 90 percent CI inside [-0.05, +0.05] nats; expected k* of 0 or 1.
- H6 (null): every pairwise R4 band difference 90 percent CI inside [-0.05, +0.05] nats.

## 20. Falsification test

- H1 is shown wrong if `r1_gain_ci_high` < 0.05 nats, or if `r1_gain_mean` <= `null_r1_gain_q95_ci_low` (section 6, step 6).
- H2 (content) is shown wrong only if `rho_L_ci_low` > 0 with the model L recovery check passed in both arms and `rho_L_boundary_share` <= 0.10. r_V is not part of this rule.
- H3 (habit) is shown wrong if `rho_L_ci_high` < 0 under the same recovery and boundary conditions, or if `r2b_A_ci_high` < 0.05.
- Every outcome is reported as is.

## 21. Robustness list (reported beside the main result, never replacing it)

1. Survey-weighted fits and means (`weight`).
2. Response-quality screen-out (section 15).
3. R1 over the five position-randomised families (U, P, V, M, X), without T and D.
4. S-VD for the R2 set and model L (also a required part of the content label).
5. L-noP and L-noWTP, with their own recovery checks, descriptive.
6. theta estimated from part-A screens of training persons only, then mapped to part B.
7. `pew_churatd_pdl` added to Z.
8. Alternative D coding (only if Gate 1 cannot separate skipped from never-switch).
9. Covariate ridge SD 1.0 instead of 0.5 (R1 only).
10. Collapse threshold 10 instead of 5 (R1 only).
11. Refit check Bf = 100 (descriptive, F3).
12. Covariate ridge SD 5.0, weak shrinkage (R1 only).

## 22. Key numbers

The structured output lists every key number with its meaning and tolerance. Groups: sample counts; null model (`null_r1_gain_*` including the q95 CI); R1 (`r1_gain_*`, per family, `r1_gain_noTD*`, refit ratio); benchmark and calibration; k*; R2 (`g_e*`, `g_r*`, `g_minus*` and `_svd` versions, `rho_L*` including `rho_L_svd_boundary_share`, `rho_L_svd_prof_ci_*`, variant boundary shares, `fplus_low_loading_share`, loadings, `recov_l08_*`, `recov_l04_*`, `recov_noP_l04_*`, `recov_noWTP_l04_*`, `r_V*`, rotation width, `r2_p_bh_*`); R2b; R4; sensitivities (including `r1_gain_ridge5*`).

## 23. Changes from the previous plan

Sections 0, 3.4, 4, 6, 7, 9.1, 9.3, 9.4, 9.5, 9.6, 10, 11, 13, 14, 16, 17, 18, 19, 20, 21. Renamed numbers: `recov_bias_*`, `recov_cover_*`, `recov_rho0_est_*` are now `recov_l08_*` (same meaning, arm l08). New numbers listed in section 22. No data were read for this revision.
