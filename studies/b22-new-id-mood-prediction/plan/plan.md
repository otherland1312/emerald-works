# B22 analysis plan (stage 3, revision 5.1): individual vs population happiness prediction for a new GBE id

Run: r20261104155347-65f963 (analyst). Revision 5 (run r20261104154412-ae1305) was accepted by critic r20261104155158-0a14c5 (ACCEPT, 4 minor) and frozen by lab head r20261104155325-bad6eb. Revision 5.1 changes no analytic choice, test, threshold, decision rule or existing number. It only adds section 19, which fixes now, before data, the names and estimators of the two descriptive stage 5 numbers the accepted critic asked for, and records the stage 5 and stage 6 wording conditions. Project labB-b22, dataset `gbe-dryad-prr4xgxkk` (Zenodo 4421847 v4, CC0 1.0, research_only false per D-134, commercial use allowed; D-79 limits bind). Section 18 is the change log of revision 5 against revision 4.

**Status of everything here: exploratory.** All data in this project is the exploration part (28,386 ids). Nothing computed under this plan is a confirmatory result. The confirmation part (18,681 ids) is not read by any script in this project.

This plan fixes every analytic choice before any outcome data are seen. Later runs execute it as written. Where a choice depends on a fact only stage 5 can establish (rating column, scale, resolution, play order), the plan gives a fixed rule that turns that fact into the choice, so nobody chooses after seeing results.

## 0. Sources used for definitions

- README `data/docs/gbe-dryad-prr4xgxkk/README_Rutledge_GBE_risk_data.md` [V, read in revision 3, not changed since per the dataset record sha256]: 30 trials (11 Gain, 8 Mixed, 11 Loss) and 12 ratings per completed play (line 7); a rating before trial 1 and after every 2-3 trials, the play ends with a rating (line 12); designVersion 1-2 "ratio" design, 3-5 "uncorrelated" design for all new downloads from July 17, 2013 (lines 14, 16); only completed plays are in the deposit (line 18); "Days are counted from the day that the task was first played" and early users' survey fields may be overwritten (line 20); field tables are in the PDF (line 22).
- Column names: `data/catalogue/gbe-dryad-prr4xgxkk.columns.json` was `{}` at revision 3 [V then; per critic r20261104122617-266210 still so]. Names below come from the split reader record: `id, age, isFemale, education, location, nativeLanguage, lifeSatisfaction, deviceType, nPlays, timesPlayed, dayNumber, timeOfDay, designVersion, dataHdr, data`. The sub-columns of `data` are named in `dataHdr` and are not yet known [unverified]. Stage 5 maps them to the derived names in `analysis/vocabulary.csv`.
- The PDF field tables and the .m script are still not extracted. Definitions of `timesPlayed`, `dayNumber` and the `dataHdr` columns remain [unverified] until stage 5. README line 20 says days are counted from the first play [V], but that this is the field `dayNumber` is [unverified].
- Model form: Rutledge et al. 2014 (CR, EV, RPE with exponential forgetting) [S, scout notes] and the Jangraw et al. 2023 time term [S, scout notes]. No published parameter values are used anywhere (no informative priors). All hyperparameters come from training ids.

## 1. Estimand and claims scope

- Unit: one GBE `id`, read as "new id (install)". No claim about a new person or a new device. A person with two installs may sit in both training and held-out ids (known leakage limit). Stage 5 counts duplicate profiles as a leakage count only, with no linking (D-79).
- Frame: first completed play of GBE app users aged 18+, March 2013 to October 2015 [V, README line 7]. Only completed plays exist, so incomplete plays cannot be counted; plays failing the inclusion rule are counted.
- k = number of the id's own ratings already seen; target at k is rating k+1 of the first play (k = 0 to 11). k is fully tied to position in the play (time on task, drift, fatigue, trial order), so the k curve mixes "ratings seen" with "position". P's own log score per position is reported next to every gain curve (`p_logscore_k1`, `p_logscore_k11`, `p_logscore_slope`). The prior-matched contrasts of section 6 also remove position effects that are already in each model's prior predictive.
- Labels fixed now: H0 update gain = "individual baseline or response style". The H2 dynamics contrast H over H_wg (section 6) = "dynamics or response inertia", where dynamics means individual outcome weights and/or individual forgetting. The rules for dropping either label are in section 6 and do not wait for the stage 5 slider finding.
- All "update" wording is predictive. No causal claim.
- Known results that do not count as findings if re-found: positive mean CR, EV and RPE weights with fast forgetting; happiness not tracking cumulative earnings; negative mean population drift. Jangraw 2023 used this deposit (deposit use [V, scout quote of their data statement, as recorded on card B22; not re-fetched in this run]; their test numbers [S]). Candidate findings are only: the new-id k curves, coverage, PIT, the ladder outcomes under the decision rules, and the between-id drift spread.
- H7 claim scope: "a hierarchical full-covariance prior beats an independent wide prior at small k, with sigma and gamma held equal" (H_fix over N). H over N is reported, but it also differs in sigma and gamma treatment and is not the H7 decision.

## 2. Data preparation (fixed rules)

1. Table `subjData.tsv`, exploration part only, unit column `id`.
2. First play per id: the play with `timesPlayed` == 1. If `timesPlayed` is not a per-play counter, the first play element in `data`, but only after stage 5 has confirmed the play order (for example from `dayNumber`, used only to order plays). If neither is possible, stop and report.
3. Inclusion: first play has 30 trials, 12 non-missing in-scale ratings, non-missing `designVersion` and `deviceType`. No other exclusion. Flat raters stay in. Counts `n_ids_explore`, `n_ids_valid`, `n_ids_excluded`.
4. `rating` = happiness rating column of `data` named in `dataHdr` (stage 5). `rating_scaled = (rating - scale_min) / (scale_max - scale_min)`, ends from the documentation; if undocumented, min and max rating over all exploration plays (instrument property, not a model result).
5. Resolution r: r = the documented slider resolution on the `rating_scaled` scale if the PDF or .m gives one; otherwise the most common positive step between consecutive sorted distinct `rating_scaled` values over all exploration plays, after rounding values to 6 decimals; at least 1e-4. Never the smallest float difference.
6. Trial variables (dataHdr fields for safe amount, gamble amounts, choice, outcome; stage 5 maps them): `CR` = certain amount if safe chosen, else 0; `EV` = mean of the two gamble outcomes if gamble chosen, else 0; `RPE` = gamble outcome minus `EV` if gamble chosen, else 0. Amounts divided by 100. If dataHdr lacks any, stop and report.
7. Kernels for rating j at forgetting gamma: `kernel_X_j = sum over trials t completed before rating j of gamma^(t_j - t) * X_t`, t_j the last trial before rating j. Rating 1: all kernels 0.
8. `T_trial_j` = trials completed before rating j, divided by 30. No time-stamp column is used.
9. Lag terms (H0sda, Ha, R1 only): `L_prev_j` = `rating_scaled` of rating j-1 for j >= 2, else 0; `first_rating_j` = 1 for j = 1, else 0.
10. Covariates: first-play `designVersion` (5 levels, dummies, level 3 reference) and `deviceType` (levels with at least 1% of training ids, rest "other"; counts from training ids only).
11. Development split: training if `sha256("b22-dev-v1:" + str(id))` read as a fraction is below 0.6, else held-out (about 17,000 / 11,300 before exclusions). Counts `n_ids_train`, `n_ids_heldout`, `n_ratings_scored`.
12. End-heavy ids: `end_heavy` = 1 if more than 6 of the id's 12 first-play ratings have `rating_scaled` exactly 0 or 1. Count `n_ids_endheavy`. Descriptive only.

`depData`, `lifeSatisfaction`, `education`, `nativeLanguage`, `isFemale`, `dayNumber` (except to order plays if stage 5 needs it), `timeOfDay`, `nPlays` are not predictors. `location` and `age` only form report groups. No re-identification, no linking, no local time from location (D-79).

## 3. Model family (written out in full)

Linear-Gaussian in individual parameters given sigma and gamma, so every posterior predictive is closed form. Individual sigma and gamma are discrete mixtures over fixed grids.

For id i, rating j (1 to 12), covariates c_i:

y_ij = b0_i + c_i' alpha + wCR_i kernel_CR_ij(gamma_i) + wEV_i kernel_EV_ij(gamma_i) + wRPE_i kernel_RPE_ij(gamma_i) + wT_i T_trial_ij + e_ij, e_ij ~ N(0, sigma_i^2).

Population quantities, training ids only:

- Gamma grid G = {0.05, 0.10, ..., 0.95} (19 points). For every g, m_g = pooled OLS coefficients of y on [1, kernels(g), T_trial, covariate dummies] over all 12 ratings of all training ids. gamma_star = the g with the smallest pooled RSS.
- Between-id covariance (method of moments), per model and per g: per training id, OLS of y minus the fixed part (at m_g) on the random columns R; Sigma_R(g) = sample covariance of per-id estimates minus mean of sigma_hat_i^2 (X_iR' X_iR)^-1; eigenvalues below 1e-8 set to 1e-8. Rank-deficient ids skipped for this step only (`n_ids_rankdef`).
- H uses Sigma_R(g) per grid value: component (g, s) of H has prior N(m_g on R, Sigma_R(g)) and residual SD s. Models with gamma fixed use Sigma_R(gamma_star) for their own R.
- Sigma grid S: 20 values log-spaced between the 2.5th and 97.5th percentile of the per-id OLS residual SD of H's columns at gamma_star, lower end at least r/2.
- EM order: for H, the prior weights pi(g, s) are estimated jointly over all 19 x 20 = 380 components (not a product of marginals). E step: per training id, responsibilities over the 380 components from each component's marginal likelihood of its 12 ratings; M step: pi = mean responsibility. Uniform start; m_g, Sigma_R(g), S fixed; stop at a total log-likelihood change below 1e-6 or 500 iterations. Gamma-fixed models with a sigma mixture (H0s, H0sd, H0sda, Hg) run the same EM over the 20 S components with their own R. Ha runs the joint 380-component EM with its own R. H_w, H_wg and H0sd_w have no EM of their own: they reuse H's and H0sd's hyperparameters exactly (below).

| Model | R (individual, Gaussian) | sigma | gamma | role |
|---|---|---|---|---|
| P | none updated; equals H_prior (H's prior predictive at every target) | H's joint (g, s) prior | H's joint prior | main reference |
| P0 | as P, all hyperparameters refitted without covariates | mixture prior | mixture prior | robustness reference |
| H0 | b0 | single sigma_P (training marginal-likelihood maximiser, scipy minimize_scalar) | gamma_star | main |
| H0s | b0 | mixture over S, weights updated | gamma_star | main |
| H0m | b0, prior and fixed part as H0s | mixture over S with weights frozen at H0s's prior pi | gamma_star | H4 reference |
| H0sd | b0, wT | mixture over S | gamma_star | main |
| H0sd_w | b0 updated; wT frozen at its prior given b0 (below) | mixture over S, weights updated | gamma_star | H5 reference |
| H0sda | b0, wT, wL (weight on `L_prev`) | mixture over S | gamma_star | main (inertia step) |
| Hg | b0, wT, one multiplier on the population outcome part (prior mean 1) | mixture over S | gamma_star | main (descriptive) |
| H | b0, wCR, wEV, wRPE, wT | joint mixture over (G, S) | joint mixture, weights updated | main |
| H_w | b0, wT updated; wCR, wEV, wRPE frozen at their prior given (b0, wT) (below) | H's joint mixture, (g, s) weights updated | individual (g weights updated) | descriptive (outcome weights given individual gamma) |
| H_wg | as H_w | s weights updated (marginal over g) | g weights frozen at pi(g given s) | H2 reference |
| H_wgm | as H_w | s weights updated within each g | g marginal frozen at pi(g) (section 19) | descriptive (stage 5 condition) |
| Ha | b0, wCR, wEV, wRPE, wT, wL; fixed part with the H0sda columns per g | joint mixture over (G, S) | joint mixture | robustness (nested over H0sda) |
| H_fix | b0, wCR, wEV, wRPE, wT; prior N(m_gamma_star, Sigma_R_H(gamma_star)), full covariance | fixed sigma_P | gamma_star | H7 main |
| N | b0, wCR, wEV, wRPE, wT, independent normal priors | fixed sigma_P | gamma_star | H7 reference |
| N_map | as N, plug-in at the posterior mode | fixed sigma_P | gamma_star | robustness |
| R1 | none: pooled OLS on training ids of y on [1, L_prev, T_trial, kernels(gamma_star), covariates], ratings 2 to 12, normal residual with pooled SD | pooled | gamma_star | H0 label rule |

H0sda fixed part: pooled OLS on training ids of y on [1, kernels(gamma_star), T_trial, covariates, L_prev, first_rating] over all 12 ratings. Its likelihood is conditional on the observed previous rating (the id's own ratings 1..k as lags at k), so it stays linear-Gaussian. Sigma_R for (b0, wT, wL) by the same method of moments. Ha uses the same columns, refitted per g.

**H0m (frozen sigma weights).** For each S component s, the posterior of b0 given ratings 1..k is updated as in H0s; the predictive is the mixture of the per-component predictives with the prior weights pi(s), not the posterior weights. So H0m_prior = H0s_prior exactly, and H0s minus H0m isolates the gain from updating which noise level the id has.

**H_w (frozen outcome weights, individual gamma still learned).** Split H's random vector into the updated block u = (b0, wT) and the outcome-weight block w = (wCR, wEV, wRPE), with design rows x_u and x_w(g) (kernels at g). In component (g, s), with H's prior N(m, Sigma(g)) partitioned into blocks uu, uw, ww:
- A(g) = Sigma_wu(g) Sigma_uu(g)^-1 and Sigma_w|u(g) = Sigma_ww(g) - A(g) Sigma_uw(g).
- For every rating j (training likelihood and target alike): y_ij = fixed part + x_u' u_i + x_w' (m_w + A(g) (u_i - m_u)) + x_w' eta_ij + e_ij, with eta_ij ~ N(0, Sigma_w|u(g)) drawn fresh for each rating and u_i ~ N(m_u, Sigma_uu(g)).
- So each component is linear-Gaussian in u with design row x_u + A(g)' x_w and per-rating variance s^2 + x_w' Sigma_w|u(g) x_w. The posterior of u given ratings 1..k is weighted least squares in closed form. Call the component predictive of the target p_gs,k(y) and the component marginal likelihood of ratings 1..k L_gs,k (L_gs,0 = 1).
- H_w mixture: weights proportional to pi(g, s) L_gs,k, with pi H's pi. Predictive = sum over (g, s) of those weights times p_gs,k(y).
- Prior identity: at k = 0 the component predictive has mean fixed part + x_u' m_u + x_w' m_w and variance s^2 + x' Sigma(g) x (the cross term 2 x_u' Sigma_uw x_w is kept by the conditional form), which is H's component prior predictive. So H_w_prior = P exactly; check `hw_prior_maxabs` < 1e-9.
- H_w learns the id's gamma through its g weights. So H over H_w measures the gain from learning outcome weights given individual gamma; it cannot see individual forgetting (critic r20261104122617-266210). It is descriptive in this revision.

**H_wg (frozen outcome weights and frozen forgetting; closes the major).** H_wg uses H_w's components unchanged (same u posteriors, same p_gs,k and L_gs,k). Only the mixture weights differ:
- pi(s) = sum over g of pi(g, s); pi(g | s) = pi(g, s) / pi(s). Sigma components with pi(s) = 0 are dropped (they carry no weight in P either).
- s weights updated through the marginal likelihood summed over g under the prior: w_k(s) proportional to pi(s) sum over g of pi(g | s) L_gs,k.
- g weights frozen: predictive = sum over s of w_k(s) sum over g of pi(g | s) p_gs,k(y).
- Prior identity: w_0(s) = pi(s), so the k = 0 predictive is sum over (g, s) of pi(g, s) p_gs,0(y) = P. Check `hwg_prior_maxabs` (max over held-out targets of |logscore H_wg_prior - logscore P|) < 1e-9. Also check `h2_HHwg_k0` and `gamma_HwHwg_k0` |value| < 1e-9.
- What H_wg learns: the id's baseline and drift (u, inside each g component) and its noise level (s, averaged over the prior on g). What it does not learn: the id's outcome weights beyond what the population covariance ties to (b0, wT), and which forgetting rate fits the id. An id whose gamma is far from the population may get a larger s in H_wg; that widens H_wg but keeps it a valid frozen reference with the same prior.
- Decomposition, exact per target: H over H_wg = (H over H_w) + (H_w over H_wg). H over H_wg is the H2 decision. H over H_w ("outcome weights given individual gamma") and H_w over H_wg (stage 6 wording: "forgetting-indexed population profile, including its g-specific mean outcome weights", section 19) are descriptive (`h2_HHw_*`, `gamma_HwHwg_*`).
- Feasibility: H_wg is closed form and reuses H_w's per-component quantities, so it costs one extra mixture sum per target. The fallback named by the lab head (keep H_w and relabel code 0 "forgetting not tested") is therefore not needed and not used. This is decided on whether the construction exists, not on any answer.

**H5 and the inertia rule do not need the same change.** H0sd and H0sd_w both use gamma_star for every id, so neither learns forgetting; H0sd over H0sd_w differs only in the drift slope. H0sda also uses gamma_star; in the inertia label rule the individual forgetting sits on H's side of H over H0sda, which is the side the label credits to dynamics, so no frozen-gamma variant is needed there.

**H0sd_w (frozen drift weight).** The same conditional construction inside H0sd at gamma_star: u = b0, w = wT, a = Sigma_T0 / Sigma_00, conditional variance Sigma_T|0 = Sigma_TT - a Sigma_0T, from H0sd's own Sigma_R(gamma_star). Per rating: y_ij = fixed part + b0_i + T_trial_ij (m_T + a (b0_i - m_0)) + T_trial_ij eta_ij + e_ij, eta_ij ~ N(0, Sigma_T|0). Mixture over S with H0sd's pi, weights updated. H0sd_w_prior = H0sd_prior exactly; check `h0sdw_prior_maxabs` < 1e-9. H0sd over H0sd_w isolates the gain from learning the id's own drift slope.

**N.** Independent normal prior on (b0, wCR, wEV, wRPE, wT), mean m_gamma_star (covariate part fixed), covariance diag(9 x diag Sigma_R_H(gamma_star)), i.e. SD 3 times the between-id SD of H. sigma = sigma_P, gamma = gamma_star. Scored by its closed-form conjugate posterior predictive: normal, mean x' mu_k, variance sigma_P^2 + x' V_k x, with (mu_k, V_k) the posterior after ratings 1..k. N_map: same mean, variance sigma_P^2 only. Prior SD robustness: 1 and 10 times, for N and N_map.

**H_fix.** Same as N in every part (sigma_P, gamma_star, prior mean, conjugate predictive) except the prior covariance, which is the full Sigma_R_H(gamma_star). H_fix over N therefore isolates "hierarchical full-covariance prior vs independent wide prior".

Updating at k: posterior of R given ratings 1..k and their trial histories; mixture weights updated by each component's marginal likelihood of those k ratings (except H0m, the g weights of H_wg and the g marginal of H_wgm).
Prediction for rating k+1 uses the id's own trial history up to that rating.

**Own prior predictive M_prior.** For each model M in {H0, H0s, H0sd, H0sd_w, H0sda, Hg, H, H_w, H_wg, Ha, H_fix, N}, M_prior is M with no update: the k = 0 predictive of M (prior over R, prior mixture weights), applied to the target at every k with that target's own trial history, kernels, T_trial and, for H0sda and Ha, the observed lag regressor. H_prior = H_w_prior = H_wg_prior = P; H0sd_w_prior = H0sd_prior. The update gain of M at k is U_M(i, k) = logscore_M(y_i,k+1) - logscore_M_prior(y_i,k+1). U_M at k = 0 is 0 by construction for every M; the script checks `upd_k0_maxabs` < 1e-9.

**k = 0 identity (lab condition).** H at k = 0 equals P exactly; `gain_HP_k0` is 0 by construction (check |value| < 1e-9). The H2 and H5 decision contrasts and both H2 descriptive pieces are 0 at k = 0 by construction (`h2_HHwg_k0`, `h2_HHw_k0`, `gamma_HwHwg_k0`, `h5_H0sdH0sdw_k0`, checks |value| < 1e-9). Raw contrasts of other models over P at k = 0 are not 0 and are reported (`gain_H0P_k0`, `gain_H0sP_k0`, `gain_H0sdP_k0`, `gain_H0sdaP_k0`, `gain_HgP_k0`, `gain_NP_k0`), as is the raw D at k = 0 (`h2_D_k0`). R1 is undefined at k = 0. Informative range k = 1 to 11.

## 4. Scores

- Predictive: normal or normal mixture, censored at 0 and 1 (mass beyond an end placed on the end). Fit is Gaussian; censoring enters at scoring (declared approximation).
- Log score of y: log predictive probability of [y - r/2, y + r/2] intersected with [0, 1], end bins including censored mass.
- Raw contrast at k for A over B: d_ik = logscore_A(y_i,k+1) - logscore_B(y_i,k+1), nats per rating.
- Prior-matched contrast (difference of update gains) at k for A over B: dm_ik = U_A(i, k) - U_B(i, k). Used for descriptive "m_" numbers and for the inertia label. Not used for the H2 or H5 decision (section 6).
- Gain at k: mean over held-out ids. Mean gain: mean over held-out ids of the per-id average of d_ik (or dm_ik) over the stated k range.
- Randomised PIT: u = F(y - r/2) + V (F(y + r/2) - F(y - r/2)), V ~ Uniform(0, 1), censored CDF F, numpy seed 22024.
- Coverage: central 50% (90%) if 0.25 <= u <= 0.75 (0.05 <= u <= 0.95).
- PIT max deviation: 10 equal bins over held-out ratings k = 1 to 11; max |bin share - 0.1|.
- End mass: `end_mass_obs` = share of held-out ratings k = 1 to 11 with rating_scaled exactly 0 or 1; `end_mass_pred_H` = mean of H's predictive mass at 0 plus at 1 over the same ratings.
- No-ends values: `*_noends` use only targets k = 1 to 11 with rating_scaled strictly between 0 and 1; per-id averages over those targets; ids without such targets left out. `gain_HP_endheavy_share` = (sum over end-heavy held-out ids of the per-id average H-P gain, k = 1 to 11) divided by (sum over all held-out ids of the same). All descriptive.
- Spread across individuals: per-id average H over P gain (quantiles 10, 50, 90); per-id 90% coverage over 11 ratings, its SD over ids, and that SD divided by sqrt(0.9 x 0.1 / 11) = 0.0905.

## 5. Intervals, tests and multiplicity

- Id bootstrap (one first play per id). B = 2000 resamples of held-out ids, numpy seed 22022, percentile 95% CI. All contrasts share one resample index matrix, so paired quantities are paired.
- Simultaneous band: max-t over k = 1 to 11. Per resample, max over k of |gain*_k - gain_k| / se_k (se_k = bootstrap SD); c = its 95th percentile; band gain_k plus or minus c se_k. Statements about k = 6 to 11 use this k = 1 to 11 band restricted to those k (conservative). Half-width at k = c se_k.
- Effect test: one-sample t-test on per-id averaged differences, two-sided, n = held-out ids. alpha 0.05 (exploratory), BH within families (section 8).

## 6. Hypotheses and decision rules

delta = 0.02 nats per rating, fixed now without GBE data. Reason: for a calibrated Gaussian predictive, 0.02 nats is a 2% cut in predictive SD (about 4% of variance), a likelihood ratio of exp(0.24) = 1.27 per 12-rating play; a 2% SD cut is taken as the smallest change that justifies several extra per-id state parameters in the person core. As the stated consequence, the dry run (section 11) reports the decision contrast and the coverage of H0sd and H under scenario S1; these cannot change delta.

**Which reference each decision uses, and why (fixed before data).** A raw contrast between two ladder models mixes the effect of updating with the difference in their prior shapes. A difference of update gains overcorrects, because the prior offset fades as each posterior moves away from its prior (critic r20261104121606-0bafcc). Every ladder decision therefore uses a pair of models with the same prior predictive on every target, where one side stops updating exactly the component in question:

| Decision | Contrast | Why this reference |
|---|---|---|
| H1 | H over P | P = H_prior: H with nothing updated |
| H2 | H over H_wg | H_wg_prior = P = H_prior; H_wg updates everything H does except the outcome weights and the forgetting (g) weights |
| H3 | U_H0 = H0 over H0_prior | H0_prior is exactly "P with a single sigma_P and gamma_star" |
| H4 | H0s over H0m | H0m_prior = H0s_prior; H0m freezes only the sigma weights |
| H5 | H0sd over H0sd_w | H0sd_w_prior = H0sd_prior; H0sd_w freezes only the drift slope |
| Inertia label | U_H - U_H0sda, and the raw H over H0sda | no frozen pair exists across different column sets; both must clear delta (conservative; a label rule, not a null decision) |
| H7 | H_fix over N | equal sigma, gamma and prior mean; only the prior covariance differs |

Raw contrasts and differences of update gains (Dm = U_H - U_H0sd; U_H0sd - U_H0s), H over H_w, H_w over H_wg and H over H_wgm stay as descriptive numbers.

**Raw-band safeguard (optional item from revision 4 routing): not adopted.** Requiring the raw D band inside plus or minus 0.02 at k = 6 to 11 for code 0 would put the prior offset of P over H0sd_prior back into a decision whose contrast has none. Decided on construction grounds before data. The raw D band at k = 6 to 11 is reported (`h2_D_band_min_low_k6to11`, `h2_D_band_max_high_k6to11`).

- **H1** (effect, positive): H beats P, mean gain k = 1 to 11 above 0. Primary `h1_gain_HP_mean`.
- **H1b** (effect, positive): mean over ids of the per-id OLS slope of d_ik (H over P) on k, k = 1 to 11, above 0.
- **H2** (null): HHwg(k) = H over H_wg within plus or minus delta at every k = 1 to 11. `h2_decision_code`:
  - 0 "baseline only: no individual outcome weights and no individual forgetting beyond baseline, noise and drift": HHwg band inside (-0.02, +0.02) at every k = 1 to 11;
  - 1 "needs dynamics (individual outcome weights and/or forgetting)": HHwg band lower bound above +0.02 at every k = 6 to 11 **and** the band of E(k) = HHwg(k) - HHwg_perm(k) (section 7) has lower bound above +0.02 at every k = 6 to 11;
  - -1 "dynamics hurt": HHwg band upper bound below -0.02 at every k = 6 to 11;
  - 2 "inconclusive": anything else.
  Reachability rules, fixed now and applied in this order: (i) if `sim_band_halfwidth_HHwg_max` or the real `h2_HHwg_band_halfwidth_max` is above 0.02, code 0 is unreachable and H2 can end only as 1, -1 or 2; (ii) a real code 0 counts only if both `sim_h2_decision_code_S1` = 1 and `sim_h2_decision_code_S1g` = 1 (the contrast detects an outcome-weight spread and a forgetting spread); otherwise a real code 0 is reported as code 2 "inconclusive"; (iii) if `sim_h2_decision_code_S0` = 1 (the rule fires under the synthetic null), a real code 1 is reported as code 2. Rule (iii) only makes code 1 stricter.
  Which component drives a code 1 is read descriptively from `h2_HHw_*` and `gamma_HwHwg_*`; neither changes the code. The H_wgm numbers of section 19 do not change the code either.
- **Inertia label rule.** The label becomes "individual outcome dynamics" (`h2_label_code` = 1) only if `h2_decision_code` = 1 **and** (raw) `gain_HH0sda_band_min_low_k6to11` > 0.02 or `gain_HH0sda_k6to11_ci_low` > 0.02, **and** (matched) `m_HH0sda_band_min_low_k6to11` > 0.02 or `m_HH0sda_k6to11_ci_low` > 0.02. Otherwise `h2_label_code` = 0 and "dynamics or response inertia" stays. Fixed now, independent of the stage 5 slider finding. Ha (robustness 11) does not change this rule.
- **H3** (effect, positive): `upd_H0_mean` (U_H0, k = 1 to 11) above 0 ("individual baseline or response style").
- **H4** (effect, positive): H0s beats H0m, mean gain k = 1 to 11 above 0 (`h4_gain_H0sH0m_mean`).
- **H5** (null): H0sd over H0sd_w within plus or minus delta at every k = 1 to 11, same three-way rule as H2 without the E condition (`h5_decision_code`). Reachability: if `sim_band_halfwidth_H5_max` or the real `h5_H0sdH0sdw_band_halfwidth_max` is above 0.02, code 0 is unreachable; if `sim_h5_decision_code_S1d` is not 1, a real code 0 is reported as code 2; if `sim_h5_decision_code_S0d` = 1, a real code 1 is reported as code 2. `sim_h5_decision_code_S1d_half` is descriptive and does not enter the rule.
- **H6** (null): H calibrated on held-out ratings k = 1 to 11: 95% CI of 90% coverage inside [0.88, 0.92], of 50% coverage inside [0.47, 0.53], and the 95% bootstrap upper bound of the PIT max deviation at most 0.01 (`h6_decision_code` 1 if all three hold, else 0). Reason for the bounds: under a normal predictive both correspond to a predictive SD wrong by at most about 5 to 7% (z for 88%/92% coverage 1.555/1.751 vs 1.645; for 47%/53% 0.628/0.723 vs 0.674). Same CIs reported for P and N; H0sd and N_map as point values.
- **H7** (effect, positive): H_fix over N mean gain over k = 1 to 3 above 0. H over N and the N_map variants are descriptive or robustness.

A null claim (H2, H5, H6) counts only if its interval lies inside its bound; otherwise, unless clear of the null, it is "inconclusive".

**H0 label rule (R1 only).** If stage 5 finds the slider starts at the previous rating, H0 and H0s gains are read as response-style signal unless `gain_H0R1_ci_low` > 0. R1 has no prior to match, so this contrast is raw. Per-k R1 gains are reported regardless.

## 7. Null models and falsification

Both nulls run first, before real-id scoring of the main contrasts.

**Within-id rating-order permutation null (dynamics reading).** For each held-out id, its 12 `rating_scaled` values are permuted at random (numpy seed 22027, 5 repeats); trial history, positions, kernels and T_trial stay fixed (for H0sda the lag regressor follows the permuted ratings). This keeps the id's level and spread and breaks the link between ratings and the trials before them. H and H_wg are updated on and scored against the permuted ratings, with hyperparameters from the real training ids (H_w comes free from the same pass and is kept for the descriptive pieces). HHwg_perm(k) = mean over ids and repeats of the permuted H over H_wg contrast at k. Per id, E_ik = HHwg_ik(real) - mean over repeats of HHwg_ik(permuted); band of E(k) from the shared id bootstrap. Expected sign of HHwg_perm: at or below 0. "Needs dynamics" requires E's band to clear delta (section 6).

**Donor swap (descriptive only).** For each held-out id, H is updated on a random donor's ratings and trial histories (numpy seed 22023; donor from other held-out ids in the same design family by deviceType cell), then predicts the id's own ratings from its own trial history; 5 repeats. Expected sign negative: E_donor[log p(y | donor)] <= log E_donor[p(y | donor)] = log p_P(y) (concavity of log). So it cannot falsify anything; it shows the cost of a wrong individual.

**Falsification.** `falsification_stat` = min(`h1_gain_HP_ci_low`, `gain_HP_band_min_low`). The test fires if falsification_stat <= 0 nats per rating. `falsification_trigger`: 0 none, 1 mean CI only, 2 band only, 3 both. Reading, fixed now:
- Trigger 1 or 3: H1 is falsified (the mean gain is not shown above 0).
- Trigger 2: the H1 mean claim holds, but the gain is not positive at every k; the stronger "positive at every k" reading is falsified. `falsification_k_first` (smallest k in 1 to 11 with band lower bound at or below 0) and `falsification_n_k` (number of such k) are reported.
- Trigger 0: H1 holds at the mean and at every k.

## 8. Correction families

- Family A (effect claims, t or fallback p): H1, H1b, H3 (U_H0), H4 (H0s over H0m), H7 (H_fix over N). BH FDR 0.05. `*_p_adj`.
- Family B (equivalence and decision rules: H2 on H over H_wg, H5 on H0sd over H0sd_w, H6, inertia label, falsification): simultaneous 95% bands or 95% CIs, no p-values; the max-t band handles k multiplicity.
- Family C (heterogeneity): Cochran Q for design family, deviceType group, age band, location group, each for H over P and HHwg (mean k = 1 to 11), 8 tests, BH FDR 0.05. `het_p_*_adj`.
- Robustness and descriptive numbers (including section 19): not corrected.

## 9. Assumption rule and fallback

- Before each t-test: held-out n at least 500; skewness |g1| at most 2; excess kurtosis at most 7 (conventional heavy-tail cut-offs, West, Finch and Curran 1995 [unverified, from memory]). Independence by design (one first play per id, hash split; stage 5 counts duplicate profiles). No transform is ever applied.
- Fallback if any check fails: sign-flip permutation test on per-id averaged differences, 10,000 flips, numpy seed 22025, two-sided, same BH family.
- Cochran Q: each group needs at least 200 held-out ids (merge rule, section 10); fewer than 2 groups left, test not run (NaN).

## 10. Groups and heterogeneity (group mandate)

designVersion family and deviceType are likely cohort confounders of the H0 gain. For the H over P mean gain and the HHwg mean (k = 1 to 11): full sample (main), each group with a 95% CI, and Cochran Q with I^2. Group slots, fixed now:

- `design12` (first-play designVersion 1 or 2), `design35` (3 to 5).
- `dev1`, `dev2`, `dev3`: the three deviceType levels with the most training ids (ties by sorted level string); `devother`: the rest.
- `age18to29`, `age30to39`, `age40to49`, `age50to59`, `age60plus` from `age` (missing age left out of this grouping only).
- `loc1`, `loc2`, `loc3`: the three `location` codes with the most training ids; `locother`: the rest and missing. Codes not decoded.
- Merge: a ranked slot (dev1 to dev3, loc1 to loc3) with fewer than 200 held-out ids is merged into its "other" slot before estimation; its numbers are NaN. The level-to-slot map is written to a file (no outcome used).

Per-group CI: id bootstrap within group, B = 2000, numpy seed 22026, groups in the listed order. Q = sum w_g (m_g - m_w)^2, w_g = 1 / se_g^2 (bootstrap SE), m_w the weighted mean, chi-square with G - 1 df; I^2 = max(0, (Q - df) / Q). Group differences are judged by per-group CIs and Q, never by "significant in one group, not in another". Age and location groups are marked "possibly overwritten" for design12 ids (README line 20).

Time-block split (no download-month field): hyperparameters from training ids with first-play designVersion 3-5, scored on held-out designVersion 1-2 ids (`tb_gain_HP_mean`, `tb_HHwg_mean`, each with a 95% id-bootstrap CI, seed 22022); reverse only if at least 2,000 training ids have designVersion 1-2. A design-and-cohort shift, not a pure time shift.

## 11. Synthetic dry run (step 0, before real data)

Same structure (17,000 training, 11,300 held-out ids, 12 ratings, trial sequences from the README trial lists, 50% gamble choice), arbitrary synthetic values not from any publication or GBE data: intercept 0.6 (between-id SD 0.15), drift mean -0.05, outcome weights 0.3, 0.3, 0.3, sigma log-normal with median 0.08 and log-SD 0.4. Gamma is 0.6 for every id unless stated. Scenarios:
- S0: outcome-weight SDs 0, drift SD 0.05, gamma 0.6 for all (H2 null).
- S1: outcome-weight SDs 0.2, drift SD 0.05, gamma 0.6 for all (outcome-weight signal).
- S1g: outcome-weight SDs 0, drift SD 0.05, gamma per id drawn uniform on [0.3, 0.9] (numpy seed 22028) (forgetting signal).
- S0d: outcome-weight SDs 0, drift SD 0 (H5 null).
- S1d: outcome-weight SDs 0, drift SD 0.2 (H5 signal).
- S1d_half: outcome-weight SDs 0, drift SD 0.1 (H5, descriptive only).

**Step 0 has two parts.** Step 0a fixes `compute_level` from full-size S0 timing (section 12). Step 0b then runs the whole pipeline at that fixed `compute_level` for every scenario: fitting, scoring of every model and M_prior, **the within-id permutation null (section 7) with the level's number of repeats**, the id bootstrap and the max-t bands. This holds for every scenario that reports a decision code (S0, S1, S1g, S0d, S1d, and S1d_half). So the E band that code 1 needs is computed on the synthetic data exactly as on the real data. Each scenario runs as its own sandbox run.

Reported: code checks (H at k = 0 equals P; every U_M at k = 0 is 0; H0m_prior equals H0s_prior; H_w_prior, H_wg_prior and H_wgm_prior equal P; H0sd_w_prior equals H0sd_prior; parameters recovered); `sim_mde_HHwg` (2.8 x bootstrap SE of the HHwg mean, S0); `sim_band_halfwidth_HHwg_max` (max over k = 1 to 11 of c x se_k for HHwg, S0) next to delta; `sim_h2_decision_code_S0`, `sim_h2_decision_code_S1`, `sim_h2_decision_code_S1g`; `sim_HHwg_mean_S1`, `sim_HHw_mean_S1`; `sim_HHwg_mean_S1g`, `sim_HHw_mean_S1g`, `sim_HwHwg_mean_S1g` (expected: under S1g the gain sits mainly in H_w over H_wg); `sim_D_raw_mean_S0`, `sim_D_raw_mean_S1` (raw H minus H0sd means, showing the prior offset), `sim_Dm_mean_S1` (the bias the frozen contrast avoids); `sim_band_halfwidth_H5_max` (S0d), `sim_h5_decision_code_S0d`, `sim_h5_decision_code_S1d`, `sim_h5_decision_code_S1d_half`, `sim_D5_raw_mean_S1d`; consequence of delta: `sim_cov90_H0sd_S1`, `sim_cov90_H_S1`. The reachability rules of section 6 use these values as written. The dry run cannot change delta or any rule.

## 12. Compute budget (sandbox 1800 s) and scale-down level

Steps as separate script runs: (0a) timing, (0b) dry-run scenarios, (1) preparation and hyperparameters, (2) permutation and donor-swap nulls, (3) ladder scoring (every model and its M_prior), (4) bootstrap, tests, groups, (5) robustness, one item per run. Heaviest: H, H_w and Ha with 380 components, vectorised over ids per gamma value. H_wg and H_wgm add only one mixture sum per target each, because they reuse H_w's component predictives and marginal likelihoods. M_prior scores are a single extra pass per model with no update; the permutation null adds 5 passes of H and H_w (H_wg from the same pass).

**Fixing the level before real data.** Step 0a runs every step of the pipeline (1 to 5) on the full-size synthetic data (17,000 / 11,300 ids, S0), each as its own sandbox run, at level 0, and records the wall time of each. compute_level is the smallest level L in 0 to 4 at which every step's projected time is at most 1440 s (0.8 x 1800 s), with the projection rules: level 1 halves the bootstrap time; level 2 also scales permutation and swap time by 2/5; level 3 also scales gamma-indexed model time by 10/19; level 4 also scales sigma-indexed time by 10/20. If no level fits, stop and report. Step 0a writes `compute_level` to `analysis/results/step0_dryrun.json` before step 0b and step 1 run, and every later step (including all step-0b scenarios) reads it from there. If a real step still exceeds 1800 s at that level, the level goes up by one, step 0b and all steps of the main analysis rerun at the new level, and both levels are reported. This depends only on run time, never on outcome values.

Levels: 0 full; 1 B 2000 to 1000; 2 also permutation and swap repeats 5 to 2; 3 also gamma grid to 10 points (0.05 to 0.95 step 0.10); 4 also sigma grid to 10 points. Levels 1 and 2 change only Monte Carlo error. Levels 3 and 4 change the gamma and sigma grids, so they change the models themselves: gamma_star, m_g, Sigma_R(g), pi, and every model output. The level is applied to all steps and written into the result file. The critic's re-derivation must use the same `compute_level` as the result file. Tolerances cover levels 0 to 2; at levels 3 and 4 a re-derivation at a different level is not comparable.

## 13. Tolerances

Point estimates are deterministic given the rules; 0.002 nats covers EM and optimiser stopping differences between implementations. CI and band bounds 0.003 nats: expected SE of a mean gain near 0.003 nats (per-rating difference SD about 0.3 nats, about 11,000 ids), percentile Monte Carlo error at B = 1000 about 0.1 SE, plus the point tolerance. Per-group numbers 0.004 (mean) and 0.005 (bounds), as groups are smaller. Permutation and swap numbers 0.004, as random draws differ between implementations. Coverage, PIT and end-mass values 0.005 (randomised PIT over about 125,000 ratings has SD below 0.0015). Slopes 0.0005 (bounds 0.0008). p-values 0.01. Q 0.5, I^2 0.02. `gain_HP_endheavy_share` 0.02 (a ratio of two sums). Synthetic numbers 0.002 (gains) and 0.005 (coverage), as the synthetic data are regenerated from fixed seeds. Counts, codes, checks, `compute_level`, `falsification_k_first`, `rb4_squeeze_n` and gamma_star 0. Section 19: `pi_gs_mi` 0.002 nats (a deterministic function of the fitted pi, so only EM stopping differences enter); H over H_wgm numbers as the H2 descriptive numbers (0.002 points, 0.003 bounds).

## 14. Robustness (reported next to the main result, never replacing it)

Standard robustness set for items 4, 6, 7, 8 and 9, with prefix rbX: `rbX_n_ids_heldout`, `rbX_gain_HP_mean`, `rbX_gain_HP_ci_low`, `rbX_gain_HP_ci_high`, `rbX_HHwg_mean`, `rbX_HHwg_ci_low`, `rbX_HHwg_ci_high`, `rbX_HHwg_band_min_low`, `rbX_HHwg_band_max_high`, `rbX_h2_decision_code`, `rbX_cov90_H` (definitions as the main numbers, on that item's held-out set; `rbX_h2_decision_code` applies the section 6 rule including the main dry-run reachability results).

1. N and N_map with prior SD 1 and 10 times the between-id SD (main N: 3 times). Numbers `rb1_sd1_h7_HfixN_mean`, `rb1_sd10_h7_HfixN_mean`, `rb1_sd1_h7_HfixNmap_mean`, `rb1_sd10_h7_HfixNmap_mean`, `rb1_sd1_cov90_N`, `rb1_sd10_cov90_N`. P, H and H_wg do not depend on this item, so the standard set is not repeated.
2. N_map in place of N for H7 and calibration: `h7_gain_HfixNmap_k1to3_mean`, `h7_gain_HNmap_k1to3_mean`, `cov90_Nmap`.
3. P0 (no covariates) as the reference: `gain_PP0_mean`.
4. Logit-normal likelihood on squeezed ratings y' = (y (n - 1) + 0.5) / n (Smithson and Verkuilen 2006 [unverified, from memory]). n is one fixed number for both training and scoring: n = 12 x `n_ids_valid`, written as `rb4_squeeze_n`. Bin probabilities from the logit-normal CDF at the squeezed bin edges on the original scale. All hyperparameters refitted. Standard set rb4.
5. Time-block split by design family (section 10): `tb_*`.
6. Excluding ids with zero rating variance over 12 ratings (training and held-out; hyperparameters refitted). Standard set rb6.
7. Design 3-5 only: all hyperparameters (gamma_star, m_g, Sigma_R(g), S, pi, sigma_P, covariate levels) refitted on designVersion 3-5 training ids only, scored on designVersion 3-5 held-out ids. Standard set rb7.
8. Second development split, seed string "b22-dev-v2", everything refitted. Standard set rb8.
9. Design-family-specific population models: all hyperparameters fitted separately on design12 and design35 training ids; each held-out id is scored by its own family's models (H_w and H_wg built from its family's H); numbers pooled over all held-out ids. Standard set rb9.
10. H4 by difference of update gains, U_H0s - U_H0 (k = 1 to 11): `rb10_h4_upddiff_mean`, `rb10_h4_upddiff_ci_low`, `rb10_h4_upddiff_ci_high`.
11. Ha nested over H0sda, prior-matched: `m_HaH0sda_mean`, `m_HaH0sda_k1`, `m_HaH0sda_k5`, `m_HaH0sda_k11`, `m_HaH0sda_band_min_low`, `m_HaH0sda_band_max_high`. The H0sda over H0sd matched band is in the main numbers (`m_H0sdaH0sd_*`).
12. g-marginal-frozen reference H_wgm and the g-s dependence of pi (section 19): `pi_gs_mi`, `hwgm_prior_maxabs`, `h2_HHwgm_*`. Descriptive; the H2 rule does not change.

## 15. Carried conditions

Closed at this stage (revision 5):
- H2 cannot see individual forgetting (critic r20261104122617-266210 major): H2 decided on H over H_wg (section 3, 6); prior identity check `hwg_prior_maxabs`; descriptive split into `h2_HHw_*` and `gamma_HwHwg_*`; decision, permutation, group, tb and rbX sets moved to HHwg; scenario S1g and rule (ii) needs both S1 and S1g at code 1; code 0 label matches the contrast; H5 and inertia rule checked and unchanged (gamma_star on both sides).
- Section 11 states that step 0b runs the within-id permutation null at the fixed compute_level for every scenario that reports a decision code (S0, S1, S1g, S0d, S1d, S1d_half).
- Intermediate drift SD 0.1 added as `sim_h5_decision_code_S1d_half`, descriptive only.
- Band half-width next to delta: `sim_band_halfwidth_HHwg_max` and rule (i) (section 6).

Closed in earlier revisions and still holding: frozen references for H4 and H5; prior-matched update gains; R1 lag-1 persistence reference and H0 label rule; H0sda in the ladder and Ha as robustness; estimand "new id (install)"; designVersion time-block split, P with designVersion and deviceType, per-group CIs and Q, design-family refits (robustness 7, 9); Jangraw tag aligned with the card, drift and EV/RPE weights as known results; priors from training ids only, no published values (so no informative-prior sensitivity check is needed); labels "individual baseline or response style" and "dynamics or response inertia"; k tied to position (P's per-position log score); delta numeric with reason and MDE from the dry run; k = 0 identity per model with actual k = 0 values reported (lab condition "k = 0 is 0 by construction": true for H over P, H over H_wg, H over H_w, H_w over H_wg, H over H_wgm, H0sd over H0sd_w and every U_M; not for raw contrasts of other models over P); H0s and H0sd as own steps; B20/B21 references replaced by written-out forms; grouping, sampling frame, exclusion counts; novelty check under the new id (critic r20261101191216-512334); compute_level fixed before real data; the r rule (section 2 item 5).

Left for stage 5: apply the r rule, play order (before the first-play fallback), rating column, scale, slider start, end mass in the raw data, rating-to-trial index, 30 trials and 12 ratings per play, rate of identical consecutive ratings, id structure, duplicate-profile leakage count (no linking), `timesPlayed` and `dayNumber` definitions (`dayNumber` tagged [unverified] in vocabulary.csv); compute and report the section 19 numbers. Lab condition "check the rating scale": stage 5.

Left for stage 6: the wording and reporting conditions of section 19.

With the owner: Study 1 v5 soft gate. Not closable by an agent; does not block this plan.

## 16. Key numbers

Conventions: held-out ids of the `b22-dev-v1` split, first play, unless stated. "Mean gain A-B (k range)" = mean over held-out ids of the per-id average over that k range of the raw contrast d_ik (section 4), nats per rating. "Matched" = the same with dm_ik. "U_M" = update gain of M over M_prior. "CI" = 95% percentile id bootstrap, B = 2000, seed 22022. "Band" = simultaneous 95% max-t band over k = 1 to 11 (section 5). "Group CI" = within-group id bootstrap, B = 2000, seed 22026. Tolerance in brackets.

Counts, hyperparameters, compute
- n_ids_explore, n_ids_valid, n_ids_excluded, n_ids_train, n_ids_heldout, n_ratings_scored, n_ids_rankdef, n_ids_endheavy [0]
- gamma_star [0]; sigma_P [0.002]; compute_level [0]

H1, H1b, falsification
- h1_gain_HP_mean (primary): mean gain H-P (k = 1 to 11) [0.002]; h1_gain_HP_ci_low, h1_gain_HP_ci_high [0.003]; h1_p_adj [0.01]
- gain_HP_k0 (check) [0]; gain_HP_k1, gain_HP_k5, gain_HP_k11 [0.002]; gain_HP_band_min_low, gain_HP_band_max_high [0.003]
- h1b_slope_HP [0.0005]; h1b_slope_ci_low, h1b_slope_ci_high [0.0008]; h1b_p_adj [0.01]
- falsification_stat [0.003]; falsification_trigger, falsification_k_first, falsification_n_k [0]
- gain_HP_perid_q10, gain_HP_perid_q50, gain_HP_perid_q90 [0.003]

Update gains (U_M over M_prior), for M in H0, H0s, H0sd, H0sda, Hg, N, Ha, Hfix (H_fix), Hw (H_w), Hwg (H_wg), H0sdw (H0sd_w): upd_M_mean (k = 1 to 11) [0.002], upd_M_ci_low, upd_M_ci_high [0.003], upd_M_k1, upd_M_k5, upd_M_k11 [0.002], upd_M_band_min_low, upd_M_band_max_high [0.003]. U_H is the H1 set. Checks [0]: upd_k0_maxabs, hw_prior_maxabs, hwg_prior_maxabs, h0sdw_prior_maxabs.

Raw k = 0 contrasts: gain_H0P_k0, gain_H0sP_k0, gain_H0sdP_k0, gain_H0sdaP_k0, gain_HgP_k0, gain_NP_k0 [0.002]

H2 and the inertia rule
- Decision (H over H_wg): h2_HHwg_k0 (check) [0]; h2_HHwg_mean [0.002]; h2_HHwg_ci_low, h2_HHwg_ci_high [0.003]; h2_HHwg_k1, h2_HHwg_k5, h2_HHwg_k11 [0.002]; h2_HHwg_band_min_low, h2_HHwg_band_max_high, h2_HHwg_band_min_low_k6to11, h2_HHwg_band_max_high_k6to11, h2_HHwg_band_halfwidth_max [0.003]; h2_decision_code, h2_label_code [0]
- Descriptive, outcome weights given individual gamma (H over H_w): h2_HHw_k0 (check) [0]; h2_HHw_mean, h2_HHw_k1, h2_HHw_k5, h2_HHw_k11 [0.002]; h2_HHw_ci_low, h2_HHw_ci_high, h2_HHw_band_min_low, h2_HHw_band_max_high [0.003]
- Descriptive, forgetting-indexed population profile (H_w over H_wg): gamma_HwHwg_k0 (check) [0]; gamma_HwHwg_mean, gamma_HwHwg_k1, gamma_HwHwg_k5, gamma_HwHwg_k11 [0.002]; gamma_HwHwg_ci_low, gamma_HwHwg_ci_high, gamma_HwHwg_band_min_low, gamma_HwHwg_band_max_high [0.003]
- Descriptive, g-marginal-frozen reference (H over H_wgm, section 19): h2_HHwgm_k0 (check), hwgm_prior_maxabs (check) [0]; h2_HHwgm_mean, h2_HHwgm_k1, h2_HHwgm_k5, h2_HHwgm_k11 [0.002]; h2_HHwgm_ci_low, h2_HHwgm_ci_high, h2_HHwgm_band_min_low, h2_HHwgm_band_max_high [0.003]; pi_gs_mi [0.002]
- Difference of update gains Dm (descriptive): h2_Dm_k0 (check) [0]; h2_Dm_mean, h2_Dm_k1, h2_Dm_k5, h2_Dm_k11 [0.002]; h2_Dm_ci_low, h2_Dm_ci_high, h2_Dm_band_min_low, h2_Dm_band_max_high [0.003]
- Raw D (descriptive): h2_D_k0, h2_D_mean, h2_D_k1, h2_D_k5, h2_D_k11 [0.002]; h2_D_ci_low, h2_D_ci_high, h2_D_band_min_low_k6to11, h2_D_band_max_high_k6to11 [0.003]
- Permutation null: h2_HHwgperm_mean, h2_HHwgperm_k6to11_mean [0.004]; h2_HHwgperm_sd_repeats [0.002]; h2_E_k6to11_mean, h2_E_band_min_low_k6to11 [0.004]
- Raw H over H0sda: gain_HH0sda_mean, gain_HH0sda_k1, gain_HH0sda_k5, gain_HH0sda_k11, gain_HH0sda_k6to11_mean [0.002]; gain_HH0sda_k6to11_ci_low, gain_HH0sda_k6to11_ci_high, gain_HH0sda_band_min_low_k6to11 [0.003]
- Matched H over H0sda: m_HH0sda_mean, m_HH0sda_k1, m_HH0sda_k5, m_HH0sda_k11, m_HH0sda_k6to11_mean [0.002]; m_HH0sda_k6to11_ci_low, m_HH0sda_k6to11_ci_high, m_HH0sda_band_min_low_k6to11 [0.003]
- Inertia step: gain_H0sdaH0sd_mean, m_H0sdaH0sd_mean [0.002]; m_H0sdaH0sd_band_min_low, m_H0sdaH0sd_band_max_high [0.003]

Dry run (synthetic): sim_mde_HHwg, sim_band_halfwidth_HHwg_max, sim_HHwg_mean_S1, sim_HHw_mean_S1, sim_HHwg_mean_S1g, sim_HHw_mean_S1g, sim_HwHwg_mean_S1g, sim_D_raw_mean_S0, sim_D_raw_mean_S1, sim_Dm_mean_S1, sim_band_halfwidth_H5_max, sim_D5_raw_mean_S1d [0.002]; sim_h2_decision_code_S0, sim_h2_decision_code_S1, sim_h2_decision_code_S1g, sim_h5_decision_code_S0d, sim_h5_decision_code_S1d, sim_h5_decision_code_S1d_half [0]; sim_cov90_H0sd_S1, sim_cov90_H_S1 [0.005]

H3, H4, H5, Hg
- H3 decision: upd_H0_mean, upd_H0_ci_low, upd_H0_ci_high (above); h3_p_adj [0.01]. Raw: gain_H0P_mean [0.002], gain_H0P_ci_low, gain_H0P_ci_high [0.003]
- H4 decision: h4_gain_H0sH0m_mean [0.002], h4_gain_H0sH0m_ci_low, h4_gain_H0sH0m_ci_high, h4_gain_H0sH0m_band_min_low [0.003], h4_p_adj [0.01]. Raw: gain_H0sH0_mean [0.002], gain_H0sH0_ci_low, gain_H0sH0_ci_high [0.003]
- H5 decision (H0sd over H0sd_w): h5_H0sdH0sdw_k0 (check) [0]; h5_H0sdH0sdw_mean, h5_H0sdH0sdw_k1, h5_H0sdH0sdw_k5, h5_H0sdH0sdw_k11 [0.002]; h5_H0sdH0sdw_ci_low, h5_H0sdH0sdw_ci_high, h5_H0sdH0sdw_band_min_low, h5_H0sdH0sdw_band_max_high, h5_H0sdH0sdw_band_halfwidth_max [0.003]; h5_decision_code [0]. Descriptive: h5_upddiff_mean [0.002], h5_upddiff_ci_low, h5_upddiff_ci_high [0.003]; gain_H0sdH0s_mean [0.002]
- Hg: gain_HgH0sd_mean, gain_HHg_mean (raw), m_HgH0sd_mean, m_HHg_mean (matched) [0.002]

H7 and N
- Decision: h7_gain_HfixN_k1to3_mean [0.002]; h7_gain_HfixN_ci_low, h7_gain_HfixN_ci_high [0.003]; h7_p_adj [0.01]
- Descriptive: h7_gain_HN_k1to3_mean [0.002], h7_gain_HN_ci_low, h7_gain_HN_ci_high [0.003]; gain_HHfix_k1to3_mean, gain_NP_mean [0.002]
- Robustness: h7_gain_HfixNmap_k1to3_mean, h7_gain_HNmap_k1to3_mean [0.002]

H6 calibration (held-out ratings k = 1 to 11)
- cov90_H, cov90_H_ci_low, cov90_H_ci_high; cov50_H, cov50_H_ci_low, cov50_H_ci_high; pit_maxdev_H, pit_maxdev_H_ci_high [0.005]; h6_decision_code [0]
- Same for P and N [0.005]; cov90_H0sd, cov90_Nmap [0.005]
- end_mass_obs, end_mass_pred_H, cov90_H_noends, cov50_H_noends, pit_maxdev_H_noends [0.005]
- cov90_H_perid_sd [0.005]; cov90_H_perid_sd_binom_ratio [0.05]

End ratings (descriptive): gain_HP_noends_mean, gain_H0P_noends_mean, upd_H0_noends_mean [0.002]; gain_HP_endheavy_share [0.02]

R1 (H0 label rule): gain_H0R1_mean [0.002], gain_H0R1_ci_low, gain_H0R1_ci_high [0.003], gain_H0R1_k1, gain_H0R1_k5, gain_H0R1_k11 [0.002], gain_H0R1_band_min_low [0.003]; gain_HR1_mean [0.002], gain_HR1_ci_low, gain_HR1_ci_high [0.003]

Donor swap (descriptive): null_gain_HP_mean, null_gain_HP_ci_low, null_gain_HP_ci_high (repeat 1) [0.004], null_swap_sd [0.002]

Position and cohort: gain_PP0_mean [0.002]; p_logscore_k1, p_logscore_k11 [0.002]; p_logscore_slope [0.0005]

Groups: for each slot X in design12, design35, dev1, dev2, dev3, devother, age18to29, age30to39, age40to49, age50to59, age60plus, loc1, loc2, loc3, locother:
- gain_HP_X_mean [0.004]; gain_HP_X_ci_low, gain_HP_X_ci_high [0.005]
- HHwg_X_mean: mean H over H_wg gain (k = 1 to 11) over held-out ids in X [0.004]; HHwg_X_ci_low, HHwg_X_ci_high [0.005]

Heterogeneity: het_Q_HP_design [0.5]; het_I2_HP_design, het_I2_HHwg_design [0.02]; het_p_HP_design_adj, het_p_HHwg_design_adj, het_p_HP_device_adj, het_p_HHwg_device_adj, het_p_HP_age_adj, het_p_HHwg_age_adj, het_p_HP_location_adj, het_p_HHwg_location_adj [0.01]

Time block: tb_gain_HP_mean, tb_HHwg_mean [0.003]; tb_gain_HP_ci_low, tb_gain_HP_ci_high, tb_HHwg_ci_low, tb_HHwg_ci_high [0.004]

Robustness: the rb1, rb4 (with rb4_squeeze_n [0]), rb6, rb7, rb8, rb9, rb10 and m_HaH0sda numbers of section 14 (means 0.002, bounds 0.003, coverage 0.005, counts and codes 0).

## 17. Defaults chosen where the routing was open (critic should check)

- H_wg's s weights use the marginal likelihood summed over g under pi(g | s), and the u posterior stays per (g, s) component as in H_w. So H_wg still fits baseline and drift under each candidate gamma, but never reweights gamma given s.
- Rule (iii): if the synthetic null S0 (or S0d) gives code 1, a real code 1 is reported as 2. It only makes code 1 stricter. Accepted by critic r20261104155158-0a14c5.
- S1g keeps drift SD 0.05 (as in S0 and S1), so only the forgetting spread differs from S0. Gamma uniform on [0.3, 0.9] is continuous, so the true gamma is mostly off the grid G (a realistic test).
- The permutation null runs in step 0b for S0d, S1d and S1d_half too, though H5 does not use E (cost is small).
- Kept from revision 4: the conditional form of H_w and H0sd_w; the raw-band safeguard not adopted; the 0.8 safety factor and projection ratios for compute_level.
- Revision 5.1 default: H_wgm is not run in the permutation null, the group sets, tb or rbX (it is descriptive, and only the main held-out set is needed to judge the bias the critic named).

## 18. Change log against revision 4 (r20261104121846-37b25a)

- Major: H2 decided on H over H_wg (outcome weights and forgetting weights frozen at the prior; s weights updated; H_wg_prior = P, check `hwg_prior_maxabs`, `h2_HHwg_k0`). H over H_w (`h2_HHw_*`) is now descriptive and `gamma_HwHwg_*` is new and descriptive. New scenario S1g with `sim_h2_decision_code_S1g`, `sim_HHwg_mean_S1g`, `sim_HHw_mean_S1g`, `sim_HwHwg_mean_S1g`; rule (ii) now needs both S1 and S1g at code 1. New rule (iii). Code 0 label: "no individual outcome weights and no individual forgetting beyond baseline, noise and drift". H5 and the inertia rule reviewed and unchanged (section 3). Fallback (H_w with the "forgetting not tested" label) not needed.
- Minor 1: section 11 states that step 0b runs the permutation null at the fixed compute_level for every scenario with a decision code; step 0 split into 0a (timing) and 0b (scenarios).
- Minor 2: `sim_h5_decision_code_S1d_half` (drift SD 0.1), descriptive.
- Minor 3: section 16, the numbers list and vocabulary.csv updated.
- Renamed: h2_HHw_mean, h2_HHw_ci_*, h2_HHw_k1/k5/k11, h2_HHw_band_min_low, h2_HHw_band_max_high stay under the same names but are now descriptive; the decision set is h2_HHwg_* (new). h2_HHw_band_min_low_k6to11, h2_HHw_band_max_high_k6to11, h2_HHw_band_halfwidth_max became h2_HHwg_band_min_low_k6to11, h2_HHwg_band_max_high_k6to11, h2_HHwg_band_halfwidth_max. h2_HHwperm_* became h2_HHwgperm_*. h2_E_* keep their names, now with E = HHwg - HHwg_perm. HHw_X_* became HHwg_X_*. het_I2_HHw_design and het_p_HHw_*_adj became het_I2_HHwg_design and het_p_HHwg_*_adj. tb_HHw_* became tb_HHwg_*. rbX_HHw_* became rbX_HHwg_*. sim_mde_HHw became sim_mde_HHwg; sim_band_halfwidth_HHw_max became sim_band_halfwidth_HHwg_max. sim_HHw_mean_S1 kept (descriptive), sim_HHwg_mean_S1 added. New: upd_Hwg_*, hwg_prior_maxabs, gamma_HwHwg_*.

## 19. Revision 5.1 addendum: accepted-critic conditions for stages 5 and 6 (fixed before data, additive only)

Source: critic r20261104155158-0a14c5 minors 1 to 3, carried by lab head r20261104155325-bad6eb. Nothing in sections 1 to 18 changes. No decision rule, bound, test or existing number name changes. The new numbers are descriptive, are not corrected, and cannot change any code.

**19.1 g-s dependence of the fitted pi(g, s) (stage 5).** `pi_gs_mi` = mutual information of H's fitted joint prior weights over the 19 x 20 grid (or the grids at the fixed compute_level), in nats: sum over (g, s) with pi(g, s) > 0 of pi(g, s) log(pi(g, s) / (pi(g) pi(s))), with pi(g) and pi(s) the marginals. It is 0 if g and s are independent under pi. It is a deterministic function of the training fit and uses no held-out outcome. Reason: if pi(g, s) has g-s dependence, the effective g marginal of H_wg, sum over s of w_k(s) pi(g | s), still moves with the data, so H_wg partly learns forgetting through the noise level, and H over H_wg is biased slightly toward code 0.

**19.2 g-marginal-frozen reference H_wgm (stage 5, descriptive).** H_wgm uses H_w's components unchanged (same u posteriors, p_gs,k and L_gs,k). Weights: w_k(g, s) = pi(g) pi(s | g) L_gs,k / sum over s' of pi(s' | g) L_gs',k, with pi(g) = sum over s of pi(g, s) and pi(s | g) = pi(g, s) / pi(g); g values with pi(g) = 0 are dropped. So the g marginal stays exactly pi(g) at every k, and the s weights are updated within each g. Predictive = sum over (g, s) of w_k(g, s) p_gs,k(y). At k = 0, w_0(g, s) = pi(g, s), so H_wgm_prior = P exactly; check `hwgm_prior_maxabs` (max over held-out targets of |logscore H_wgm_prior - logscore P|) < 1e-9, and `h2_HHwgm_k0` |value| < 1e-9. Numbers for H over H_wgm on the main held-out set, same estimators as the H2 descriptive numbers (section 5 bootstrap with the shared index matrix, seed 22022, B per compute_level): `h2_HHwgm_mean` (k = 1 to 11), `h2_HHwgm_ci_low`, `h2_HHwgm_ci_high`, `h2_HHwgm_k1`, `h2_HHwgm_k5`, `h2_HHwgm_k11`, `h2_HHwgm_band_min_low`, `h2_HHwgm_band_max_high`. They are reported next to `h2_HHwg_mean`. Reading fixed now: if `pi_gs_mi` is near 0 the two contrasts should agree; a difference h2_HHwgm_mean minus h2_HHwg_mean shows how much forgetting H_wg learned through s. The H2 decision stays on H over H_wg whatever these numbers show.

**19.3 Wording of gamma_HwHwg_* (stage 6).** m_g and Sigma_R(g) are refitted per gamma value, so reweighting g also shifts the population mean and covariance of the outcome weights an id gets. `gamma_HwHwg_*` must be worded "forgetting-indexed population profile, including its g-specific mean outcome weights", not "pure individual forgetting". Likewise `h2_HHw_*` is not a pure outcome-weight component. The sum (the H2 decision contrast) is unaffected.

**19.4 Reporting rule (ii) (stage 6).** If rule (ii) turns a real code 0 into code 2, the report quotes `sim_HHwg_mean_S1g` and `sim_HwHwg_mean_S1g` (and `sim_HHwg_mean_S1` if S1 failed) as the reason, and says the contrast could not detect the synthetic forgetting (or outcome-weight) spread. This is a pre-stated design limit, not a data result. Rules (ii) and (iii) rest on single synthetic draws per scenario; the report says so.

**19.5 Known results (stage 6).** Positive mean CR, EV and RPE weights with fast decay, and population drift (Jangraw 2023), do not count as findings (section 1).
