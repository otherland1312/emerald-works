# Q04 stage 6: interpretation into claims, revision 3

Project labQ-q04, card Q04. Exploratory, nothing here is confirmatory. This file supersedes `analysis/claims/interpretation.md` and `analysis/claims/interpretation-r2.md`. It answers critic r20261102114729-97be1f (REVISE round 2) through lab head routes r20261102115932-67b3e2 and r20261102120002-9459ac.

Data: pilot of 200 exploration persons (econographics.tab, Dataverse doi:10.7910/DVN/IGVOFO v1.0). Licence CC0 1.0, so commercial use is allowed. YouGov terms [unverified]. A person still has to read the Dataverse terms tab. The 380 confirmation persons stay unread. No new human data.

Sources for every number: main run r20261101181215-dcccfa (analysis/main.py) and the independent re-derivation r20261102070615-175c69 (reviews/303/rederive.py). "a / b" means main / re-derived. Tags: (not re-derived), (mismatch), (tail-sensitive). "My arithmetic" marks values I computed from registered numbers; they are not registered numbers.

## 0. Recorded deviations, corrections and claim-set history

- Gate 1 deviation, verbatim: "Gate 1 not run; resolved by the plan 3.1 fallback, both D codings run, R1 insensitive; sentinel check open". r1_gain_Dalt (not re-derived) differs slightly from r1_gain_mean, so -1 codes occur in pilot D cells. The -1000/12000 sentinel check is open.
- Kd wording correction for logscore_row_uniform: main uses -log(Kd), Kd = number of offered categories (J-1 on standard screens, J on T, J+1 on D), not literal design J as plan 3.1 says. The re-derivation used design J, which explains the mismatch (-2.809 / -2.841). plan.md is unchanged. No claim rests on this value.
- Claim-set history. Round 1 emitted only C6 to C11. Round 2 (r20261102114415-785a16) listed C1 to C5 in its file, but they did not reach the ledger; the reason is not visible to me. This round re-emits C1 to C5 with the same ids. In every record the first number is a matched, non-count key number, no tagged number is the first or the only support, and every name is spelled as registered in the result. C6 to C11 were checked against the same rules and revised for the minor findings.
- carried_tags is stale for r1_gain_weighted, r4_sex_Q and r4_sex_p_holm: it says "mismatch", but the current comparison (r20261102070615-175c69) matches all three (r1_gain_weighted 0.0237 / 0.0191; r4_sex_Q 5.34 / 5.17; r4_sex_p_holm 0.077 / 0.088). Until the runner rebuilds the tags I use the conservative reading: they count as tagged, are used as description only, and are never cited first.
- No second wave exists, so the factor is never called a "trait" here.

## 1. Descriptive

**R1 (H1, H1n and H5 as one finding).** One cross-family factor over demographics, ability and response-style indices (1 + Z + C over 0 + Z + C) gives a mean held-out gain of 0.0193 / 0.0218 nats per held-out screen, fixed-gain 90 percent CI [0.0017, 0.0350] / [0.0061, 0.0362], n = 200. H1 predicted a positive label (CI low above +0.05); that did not happen. The fixed-gain CI is inside plus or minus 0.05. The refit check (not re-derived, widening only) gives a width ratio of 1.81 (resampling range 1.53 to 2.05); widened around the main estimate the interval is about [-0.011, 0.049] at 1.81 and [-0.015, 0.053] at 2.05 (my arithmetic). So H1n holds "within plus or minus 0.05 under the fixed-gain CI; borderline under the refit check", and "CI excludes 0" is not robust. k* = 0 in both runs. H5 uses the same step 0 to 1 contrast and is the same finding. kstep_12 was not tested (the sequence stopped at k* = 0) and is not re-derived. r1_p 0.059 / 0.019 (mismatch) is description only.

**R1 with and without the screen-out.** Without the 4 response-quality persons: 0.0157 [-0.0023, 0.0309] / 0.0193 [0.0048, 0.0325]. The screen-out CI lower end is -0.0023 (main) and +0.0048 (independent re-derivation): its sign depends on the implementation. Widened at 1.81 the main interval is about [-0.014, 0.046]; at 2.05 about [-0.018, 0.050] (my arithmetic).

**Other R1 robustness.** Ridge SD 5: 0.0157 [0.0005, 0.0286] / 0.0175 [0.0052, 0.0289]. Collapse threshold 10: 0.0191 [0.0039, 0.0329] / 0.0199 [0.0054, 0.0332]. Without T and D: 0.0260 [0.0033, 0.0465] / 0.0296 [0.0092, 0.0485]. Ridge SD 1: 0.0176 / 0.0213. Widened at 1.81 (my arithmetic): ridge5 about [-0.010, 0.041], collapse10 about [-0.007, 0.045], noTD about [-0.013, 0.065], which leaves the bound. Survey weights (treated as tagged, current comparison matches): 0.0237 [0.0078, 0.0399] / 0.0191 [0.0027, 0.0359].

**Calibration (H4).** Calibration slope for 1 + Z + C 0.792 [0.734, 0.851] / 0.798 [0.740, 0.855]; for 0 + Z + C 0.830 [0.780, 0.884] / 0.830 [0.780, 0.884]. H4 predicted a slope CI inside [0.9, 1.1]; it fails in both runs and both models. A slope below 1 means held-out row distributions are too sharp. Widened even by 2.05 the k1 interval is about [0.672, 0.912] / [0.679, 0.916] (my arithmetic), still excluding 1 and still not inside [0.9, 1.1]. ece_diff is about 0.005, CI touching 0 ([-0.0006, 0.0087] / [-0.0007, 0.0083]); whether k1 is worse calibrated than k0 is not settled.

**Content (H2).** r_V 0.086 [-0.051, 0.225], n = 200, the same in both runs. The content label needs r_V CI high below 0, so it is not given. r_V is a net of valuation correlation and habit (a positive valuation correlation pushes it negative, a shared row habit pushes it positive), so "undetermined" is not evidence of no habit and not evidence of no content. Model L: "not identified at this n (l04 arm), analyst run only, not re-derived". No claim is made about the direction of rho, and the profile CI is not used as evidence. The F- loading point estimate lies outside its own bootstrap CI (not re-derived). The R2 G gains (not re-derived) are weight-sensitive: G_E 0.018 unweighted, -0.018 weighted.

**Habit (H3), R2b.** Without c5 in the baseline, a fixed-loading row-position factor RP gains A = 0.058 [0.031, 0.088] / 0.059 [0.032, 0.088]. Factor 1 over RP gains B = 0.005 [-0.012, 0.020] / 0.003 [-0.014, 0.017]. A's CI low is below +0.05, so the habit label is not given. Widened with the borrowed R1 ratio: A about [0.006, 0.109] at 1.81 and [-0.001, 0.116] at 2.05; B about [-0.024, 0.033] at 1.81 (my arithmetic). r2c_corr_c5 = 0.27 (unplanned descriptive candidate, analyst only).

**Per-family gains (description only).** Unadjusted 90 percent fixed-gain CIs: M 0.040 [0.004, 0.075] / 0.039 [0.004, 0.074]; V 0.039 [0.004, 0.072] / 0.050 [0.014, 0.085] (point tail-sensitive); X 0.041 [-0.001, 0.078] / 0.044 [0.003, 0.080]; U 0.021 [-0.033, 0.068] / 0.028 [-0.013, 0.066] (CI low tail-sensitive); P -0.010 [-0.021, 0.0001] / -0.013 [-0.023, -0.003]; T 0.009 / 0.008 and D -0.003 / -0.003, both CIs include 0. After widening by 1.81 every family CI includes 0, for example M about [-0.025, 0.104], V about [-0.024, 0.101], P about [-0.029, 0.009] (my arithmetic). BH p for M, V, P, X 0.197 / 0.127 are description only and implementation-sensitive. Share positive 0.675 / 0.700 and person SD 0.146 / 0.132 are tail-sensitive. P holds only probability weighting screens, so construct and orientation are confounded.

**Groups (H6).** Under fixed-gain SEs the R1 gain is higher in men than women. Male 0.043 [0.027, 0.059] in both runs, n = 98; female -0.003 [-0.032, 0.022] main and +0.002 [-0.025, 0.026] re-derived, n = 102. Widened by 1.81: male about [0.014, 0.071], female about [-0.053, 0.046] (my arithmetic); these overlap. Holm p 0.077 / 0.088 and Q 5.34 / 5.17 are description only. grp_eta_sex 0.019 / 0.024. Education, age, income: Holm p 1.0 in both runs; homogeneity within plus or minus 0.05 not shown.

## 2. Mechanistic

Most parsimonious reading (HYPOTHESIS): the small cross-family signal is mostly a general tendency to switch early or late, partly measured by c5, rather than an option-content preference. Support: RP gains about 0.058 without c5, factor 1 adds little beyond RP, and r_V is not negative. The habit label failed its own rule, so this stays a hypothesis.

Leading competitor: tail-fit by near-deterministic responders plus response style. A few persons who switch at nearly the same p everywhere, or never switch, are what a fixed-loading RP factor fits best. The gains are very skewed, the two implementations disagree mostly on tail quantities, and the screen-out moves the R1 CI low to about 0.

Other alternatives: masked content (valuation correlation and habit cancel in r_V); construct, not layout (all minus screens are P or WTP); survey position or block-level drift (deployed order unverified); absorbed Z variance (ridge SD 5 keeps a similar point estimate, which argues against it as the main source); for the sex result, a sex difference in response style or chance amplified by understated SEs.

Calibration: slopes near 0.8 in both models are consistent with over-sharp ordinal predictions from penalised fits out of sample [unverified as a general pattern].

## 3. Integration

- R1 and R2b agree that the cross-family signal is small and not distinguishable from what a fixed row-position factor captures. The 0.05 bound is wider than the R1 gain itself (B 0.005 / 0.003 against R1 0.019 / 0.022), so B inside the bound does not show by itself that factor 1 is only RP.
- r_V and model L agree only on "content not shown".
- k* = 0 does not reproduce published component counts (Aguiar 2026: 2 and 7; deposit: 6) [V-note via the plan], and answers a different question.
- Predictions: R2 and WTA/WTP "undetermined" were expected and occurred. H1 positive and H4 calibrated were predicted and did not occur.
- Charter confounders for each comparison: response style (screen-out and c5 only; near-constant-p trim not run), screen position and fatigue (noTD arm only; order unverified), construct against layout (untestable except WTA/WTP), shrunk baseline (ridge SD 5), survey weights (R1 stable, R2 G sign flips), D coding (Gate 1 open; R1 insensitive), orientation from one 2017 walk-through. For sex: a sex difference in response style is untested.

## 4. Computational follow-up

1. Response-style decomposition: 1 + Z + C- over 0 + Z + C- next to r2b_A.
2. Tail test (needed by C6 and C11): r2b_A and r2b_B (a) with the response-quality screen-out, (b) with a near-constant-p trim whose SD-of-p cut is fixed in the follow-up plan before any data are read (suggestion: SD of p over the 20 oriented screens below 0.05), (c) the share of the r2b_A gain carried by the top 5 percent of persons. The row-tendency reading is confirmed only if r2b_A's refit CI low stays above +0.05 after the trim.
3. Measured refit widening (Bf at least 100) for r2b_A, r2b_B, the calibration slope, the per-family gains and the per-sex gains, plus a refit-bootstrap CI for the male-female difference.
4. Temperature recalibration fitted on training folds only.
5. Sex: per-sex response-style indices and share of near-constant responders.
6. A second implementation of model L, the l04 arm, the R2 G gains and the refit ratio (reproducibility only, not a verification route).

## 5. Verification route

- C1, C4, C5: locked confirmation part (380 persons), under a pre-registered test the owner approves, with refit CIs. C1 confirmed if the refit CI lies inside plus or minus 0.05; refuted if CI low exceeds +0.05.
- C2: same confirmation part. Miscalibration confirmed if the refit slope CI excludes 1; H4 equivalence fails if the CI is not inside [0.9, 1.1].
- C3: confirmation part for r_V. An independent open dataset with same-construct, opposite-orientation lists would need a clean register row; I know of none (could not verify).
- C6, C7, C11: confirmation part with the follow-up-2 trim rule fixed in the pre-registration.
- C8: candidate for the confirmation part; the confirmatory quantity is a refit-bootstrap CI for the male-female difference.
- C9, C10: confirmation part, refit CIs.
- Any route needing new data from people: out of scope, D-018.

Causal verdict: premature.

## Claims (full records; the same text is in the structured output)

**C1** (null, INFERENCE, weak). One cross-family factor adds 0.019 nats per held-out screen beyond Z and C (90 percent fixed-gain CI 0.002 to 0.035; re-derived 0.022, 0.006 to 0.036; n = 200), with k* = 0 in both runs. Within plus or minus 0.05 under the fixed-gain CI, borderline under the refit widening (about -0.011 to 0.049 at ratio 1.81, -0.015 to 0.053 at 2.05). H1's positive label was not reached, against the plan's prediction. Refs: r1_gain_mean, r1_gain_ci_low, r1_gain_ci_high, k_star, r1_refit_width_ratio, r1_refit_width_ratio_q95 (last two not re-derived, widening only).

**C2** (effect, DATA, moderate proposed). Held-out row probabilities are too sharp: calibration slope 0.792 (0.734 to 0.851; re-derived 0.798, 0.740 to 0.855) for 1 + Z + C and 0.830 (0.780 to 0.884) for 0 + Z + C. H4 fails in both runs, against the plan's prediction. ece_diff about 0.005, CI touching 0. Refs: calib_slope_k1, calib_slope_k1_ci_low, calib_slope_k1_ci_high, calib_slope_k0, calib_slope_k0_ci_low, calib_slope_k0_ci_high, ece_diff, ece_diff_ci_low, ece_diff_ci_high.

**C3** (null, DATA, weak). Content label not given; r_V inconclusive: 0.086 (-0.051 to 0.225), n = 200, both runs. r_V is a net of valuation correlation and habit, so this is not evidence of no habit. Model L "not identified at this n (l04 arm), analyst run only, not re-derived"; no claim on rho's direction. Refs: r_V, r_V_ci_low, r_V_ci_high, r_V_n_units.

**C4** (null, DATA, weak). After the screen-out of 4 persons the R1 gain is 0.016 (-0.002 to 0.031) main and 0.019 (0.005 to 0.032) re-derived; the sign of the CI lower end depends on the implementation, and widened intervals reach about -0.014 to -0.018. Response style is the named alternative. Refs: r1_gain_rq, r1_gain_rq_ci_low, r1_gain_rq_ci_high, r1_gain_mean, r1_refit_width_ratio, n_screened_out_rq.

**C5** (null, DATA, weak). Point estimates stay 0.016 to 0.030 across ridge SD 5, collapse 10 and no-T/D arms in both runs; all fixed-gain CIs are inside plus or minus 0.05, but the noTD interval leaves the bound after widening (about -0.013 to 0.065). Refs: r1_gain_ridge5 and CI, r1_gain_collapse10 and CI, r1_gain_noTD and CI, r1_refit_width_ratio.

**C6** (effect, DATA, weak). Under the fixed-gain CI, a fixed-loading row-position factor improves held-out prediction over a baseline without c5 by 0.058 nats per screen (0.031 to 0.088; re-derived 0.059, 0.032 to 0.088); at the upper refit ratio the CI touches 0 (about -0.001 to 0.116). CI low is below +0.05, so the habit label is not given. Refs: r2b_A, r2b_A_ci_low, r2b_A_ci_high, r1_refit_width_ratio, r1_refit_width_ratio_q95.

**C7** (null, DATA, weak). Factor 1 adds 0.005 nats per screen beyond the row-position factor (-0.012 to 0.020; re-derived 0.003, -0.014 to 0.017), inside plus or minus 0.05 also after widening (about -0.024 to 0.033). The bound is wider than the R1 gain (0.019 / 0.022), so this alone does not show factor 1 carries nothing beyond the row tendency. Refs: r2b_B, r2b_B_ci_low, r2b_B_ci_high, r1_gain_mean, r1_refit_width_ratio.

**C8** (effect, DATA, weak). Exploratory, candidate for the confirmation part: under fixed-gain SEs the R1 gain is higher in men (0.043, 0.027 to 0.059, both runs, n = 98) than in women (-0.003, -0.032 to 0.022 main; +0.002, -0.025 to 0.026 re-derived; n = 102); not robust to the refit widening, under which the per-sex intervals overlap. No pooled R1 statement without these CIs. Refs: r4_sex_b1_gain and CI, r4_sex_b2_gain and CI, grp_eta_sex, r1_refit_width_ratio, r4_sex_Q, r4_sex_p_holm (description), r4_sex_b1_n, r4_sex_b2_n.

**C9** (null, DATA, weak). Education, age and income: no evidence of heterogeneity (Holm p 1.0 both runs) but homogeneity within plus or minus 0.05 is not shown, so H6 is an inconclusive null for these groupings; widening only moves band CIs further from the bound.

**C10** (null kind by schema, description only, DATA, weak). Unadjusted 90 percent fixed-gain per-family CIs exclude 0 for M (0.040 / 0.039) and V (0.039 / 0.050, tail-sensitive) in both runs, but after refit widening every family CI includes 0, so the per-family pattern is inconclusive. BH p in caveats only.

**C11** (effect, HYPOTHESIS, weak). A reading to test: the cross-family signal may mostly be a general tendency to switch early or late, partly captured by c5. Leading competitor: tail-fit by near-deterministic responders plus response style.
