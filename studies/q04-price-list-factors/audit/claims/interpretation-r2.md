# Q04 stage 6: interpretation into claims, revision 2

Project labQ-q04, card Q04. Exploratory. This file supersedes `analysis/claims/interpretation.md` completely, including its line 37 on the sex result. It answers critic r20261102114107-c8e6fc (REVISE round 1) through the lab head route r20261102114325-d469e5.

Data: pilot of 200 exploration persons (econographics.tab, Dataverse doi:10.7910/DVN/IGVOFO v1.0). Licence CC0 1.0, so commercial use is allowed. YouGov terms [unverified]. A person still has to read the Dataverse terms tab. The 380 confirmation persons stay unread. No new human data.

Sources for every number: main run r20261101181215-dcccfa (analysis/main.py) and the independent re-derivation r20261102070615-175c69 (reviews/303/rederive.py, L-BFGS-B instead of EM). Where they differ I write "main / re-derived". Tags: (not re-derived), (mismatch), (tail-sensitive). No claim rests on a tagged number alone.

## 0. Recorded deviations, corrections and claim-set history

- Gate 1 deviation, verbatim: "Gate 1 not run; resolved by the plan 3.1 fallback, both D codings run, R1 insensitive; sentinel check open". r1_gain_Dalt (not re-derived) differs slightly from r1_gain_mean, so some pilot D cells hold -1 codes. The -1000/12000 sentinel check is open.
- Wording correction for logscore_row_uniform: main uses -log(Kd), with Kd the number of offered categories (J-1 on standard screens, J on T, J+1 on D), not literal design J as plan section 3.1 says. The re-derivation used design J, which explains the mismatch (-2.809 / -2.841). plan.md is unchanged. No claim rests on this value.
- The 14 analyst mismatch replies exist only in the analysis_script handoff, because the write scope blocked a replies file. My write scope is analysis/claims/ only, so I cannot save them either.
- Claim-set history. The ledger for round 1 holds claim records C6 to C11 only. No C1 to C5 records exist in the ledger or in interpretation.md; the round-1 file had no claim section, so these headline claims were never emitted, not dropped on purpose. This round writes C1 to C5 and revises C6 to C11 with the same ids.
- r4_sex_Q and r4_sex_p_holm: carried_tags marks both "mismatch" (from the first re-derivation, where Holm p was 0.055), while the current comparison matches both (Q 5.34 / 5.17, Holm p 0.077 / 0.088). Until the runner reconciles this, I follow the conservative reading: both are treated as tagged, cited only as description side by side, and C8 is anchored on the matched per-sex gains and CIs.
- No second wave exists, so the factor is never called a "trait" here.

## 1. Descriptive

**R1 (H1, H1n and H5 as one finding).** One cross-family factor over demographics, ability and response-style indices (1 + Z + C over 0 + Z + C) gives a mean held-out gain of 0.0193 / 0.0218 nats per held-out screen, fixed-gain 90 percent CI [0.0017, 0.0350] / [0.0061, 0.0362], n = 200 persons. H1 predicted a positive gain with CI low above +0.05; that did not happen. The fixed-gain CI lies inside plus or minus 0.05, so H1n holds under that CI. The refit check (not re-derived, used only to widen) gives a width ratio of 1.81 (resampling 5th to 95th percentile 1.53 to 2.05). Widened around the point estimate: about [-0.011, 0.049] at 1.81 and [-0.015, 0.053] at 2.05 (my arithmetic). So H1n is "within plus or minus 0.05 under the fixed-gain CI; borderline under the refit check", and "CI excludes 0" is not robust. k* = 0 in both runs. H5 uses the same step 0 to 1 contrast, so it is the same finding. kstep_12 was not tested (the fixed sequence stopped at k* = 0) and is not re-derived. Descriptive p-values, not evidence: r1_p 0.059 / 0.019 (mismatch, implementation-sensitive).

**R1 with and without the screen-out.** With the 4 response-quality persons removed: 0.0157 [-0.0023, 0.0309] main, 0.0193 [0.0048, 0.0325] re-derived. The sign of the CI lower end depends on the implementation. The per-person gains are very skewed (skewness -4.16, excess kurtosis 34.3; analyst only, not in the comparison).

**Other R1 robustness (all matched unless tagged).** Weak covariate shrinkage, ridge SD 5: 0.0157 [0.0005, 0.0286] / 0.0175 [0.0052, 0.0289]. Without the fixed-slot families T and D: 0.026 [0.003, 0.047] / 0.030 [0.009, 0.048]; widened by 1.81 about [-0.013, 0.065] main, which leaves the bound (my arithmetic). Ridge SD 1: 0.0176 / 0.0213. Collapse threshold 10: 0.0191 / 0.0199. Survey weights: 0.0237 [0.0078, 0.0399] (mismatch) / 0.0191 [0.0027, 0.0359].

**Calibration (H4).** Calibration slope (temperature exponent) for 1 + Z + C 0.792 [0.734, 0.851] / 0.798 [0.740, 0.855]; for 0 + Z + C 0.830 [0.780, 0.884] / 0.830 [0.780, 0.884]. H4 predicted a slope CI inside [0.9, 1.1]; it fails in both runs and both models. A slope below 1 means the held-out row distributions are too sharp. ece_diff is about 0.005, CI touching 0 ([-0.0006, 0.0087] / [-0.0007, 0.0083]), so whether k1 is worse calibrated than k0 is not settled.

**Content (H2).** r_V (WTA against WTP residual correlation, same construct, opposite layout) 0.086 [-0.051, 0.225], n = 200, identical in both runs. The content label needs r_V CI high below 0, so it is not given. r_V is a net of a valuation correlation (pushes negative) and a shared row habit (pushes positive), so "undetermined" is not evidence of no habit and not evidence of no content. Model L: "not identified at this n (l04 arm), analyst run only, not re-derived". No claim is made about the direction of rho. The F- loading point estimate lies outside its own bootstrap CI (not re-derived). The R2 G gains (not re-derived) are weight-sensitive: G_E is positive unweighted and negative weighted.

**Habit (H3), R2b.** Without c5 (the mean-p index) in the baseline, a fixed-loading row-position factor RP gains A = 0.058 [0.031, 0.088] / 0.059 [0.032, 0.088]. Factor 1 over RP gains B = 0.005 [-0.012, 0.020] / 0.003 [-0.014, 0.017]. A's CI low is below +0.05, so the habit label is not given. Widened with the R1 ratio (borrowed, not re-derived): A about [0.006, 0.109] at 1.81 and [-0.001, 0.116] at 2.05; B about [-0.024, 0.033] at 1.81. Factor 1 scores correlate 0.27 with c5 (r2c_corr_c5, unplanned descriptive candidate, analyst only).

**Per-family gains (description only).** Under the plan's BH correction no per-family gain is distinguishable from 0 (BH p for M, V, P, X 0.197 / 0.127, implementation-sensitive, not evidence). The unadjusted 90 percent fixed-gain CIs exclude 0 for M (0.040 [0.004, 0.075] / 0.039 [0.004, 0.074]) and V (0.039 [0.004, 0.072] / 0.050 [0.014, 0.085]; point a mismatch, tail-sensitive) in both runs. After refit widening by 1.81 all family CIs include 0 (my arithmetic). U 0.021 / 0.028 with CI low -0.033 / -0.013 (mismatch, tail-sensitive). P -0.010 [-0.021, 0.0001] / -0.013 [-0.023, -0.003]. Share of persons with a positive gain 0.675 / 0.700 and person SD 0.146 / 0.132 (both mismatch, tail-sensitive). P holds only probability weighting screens, so construct and orientation are confounded and P's sign says nothing about orientation.

**Groups (H6).** Under fixed-gain SEs the R1 gain is higher in men than women; this is not robust to the refit widening. Male 0.043 [0.027, 0.059] / 0.043 [0.027, 0.059], n = 98. Female -0.003 [-0.032, 0.022] main, +0.002 [-0.025, 0.026] re-derived, n = 102. Holm p 0.077 / 0.088 (treated as tagged, description only), Cochran Q 5.34 / 5.17 (same). With SEs widened by 1.81, Q would fall to about 1.6 (my arithmetic). grp_eta_sex 0.019 / 0.024: the factor score does not track sex, but its predictive value differs by sex. Education, age, income: Holm p 1.0 in both runs, homogeneity within plus or minus 0.05 not shown.

**Absolute benchmark.** Row log score -2.442 / -2.442 nats per screen for 0 + Z + C and -2.404 / -2.404 for 1 + Z + C; CRPS 0.163 / 0.163 and 0.154 / 0.154. The pooled difference is not the R1 gain (R1 averages family means of joint per-screen scores).

## 2. Mechanistic

Most parsimonious reading (HYPOTHESIS). The small cross-family signal is mostly a general tendency to switch early or late in a list, partly measured by c5, rather than an option-content preference that flips with list orientation. Support: RP gains about 0.058 without c5, factor 1 adds nothing measurable beyond RP, factor 1 scores correlate 0.27 with c5 (unplanned description), and r_V is not negative. The habit label failed its own rule, so this stays a hypothesis.

Leading competitor: a tail-fit artefact of near-deterministic responders. A few persons who switch at nearly the same p everywhere (or never switch) are exactly what a fixed-loading RP factor fits best. The gains are very skewed, the two estimators disagree mostly on tail quantities (share positive, person SD, fam_V, fam_U CI low, r1_p), and the screen-out moves the R1 CI low to around 0. Under this reading neither "habit" nor "trait" describes the signal; it is a small group of response patterns.

Other alternatives, each a different mechanism:
1. Masked content: a real valuation correlation and a real row habit cancel in r_V.
2. Construct, not layout: all minus screens are P or WTP, so any plus-minus pattern can be a construct difference.
3. Survey position or block-level drift: T and D sit in fixed slots, and the deployed order is unverified.
4. Shrunk demographics: the factor could absorb Z variance. The ridge SD 5 arm keeps a similar point estimate, which argues against this as the main source.
5. Sex difference in response style, or chance amplified by understated SEs, for the male-only gain.

Calibration: slopes near 0.8 for both models suggest over-sharp ordinal predictions from penalised fits evaluated out of sample [unverified as a general pattern]. Noisy person scores from few screens per family could make k1 sharper still, but ece_diff does not confirm a k1 versus k0 difference.

## 3. Integration

- R1 and R2b agree: the cross-family signal is small and is not distinguishable from what a fixed row-position factor captures. The bound of 0.05 is wider than the R1 gain itself, so B inside the bound cannot by itself show that factor 1 is nothing but RP at the scale of R1 (point 0.005 / 0.003 against R1 0.019 / 0.022).
- r_V and model L agree only on "content not shown". Model L cannot speak at this n.
- k* = 0 does not reproduce published component counts (Aguiar 2026: 2 and 7; deposit: 6) [V-note via the plan], and it answers a different question (held-out family prediction), so memorisation of a published result is not a plausible source.
- Card prediction: R2 "undetermined" and WTA/WTP "undetermined" were expected and occurred. H1 positive and H4 calibrated were predicted and did not occur.
- Charter confounders, for each comparison: response style (partly tested by the screen-out and c5; the near-constant-p trim is not run, follow-up 2), screen position and fatigue (noTD arm only; order unverified), construct against layout (untestable except WTA/WTP), shrunk baseline (ridge SD 5 arm), survey weights (R1 stable, R2 G sign flips), D coding (Gate 1 open; R1 insensitive), screen orientation from one 2017 walk-through. For the sex comparison, a sex difference in response style is untested.
- Charter relevance: the static single-session baseline that dynamic-state models must beat is about -2.44 nats per screen, with a person factor adding at most a few hundredths, and its probabilities need recalibration.

## 4. Computational follow-up (on the exploration pilot, analyst scripts)

1. Response-style decomposition: 1 + Z + C- over 0 + Z + C- next to r2b_A. Supports the row-tendency reading if the gain rises to about r2b_A while B stays inside plus or minus 0.05.
2. Tail test of the row-tendency reading (needed by C11): r2b_A and r2b_B (a) with the response-quality screen-out, (b) with a near-constant-p trim whose SD-of-p cut is written into the follow-up plan before any data are read (suggestion: SD of p over the 20 oriented screens below 0.05), and (c) the share of the r2b_A gain carried by the top 5 percent of persons. The row-tendency reading survives only if r2b_A's refit CI low stays above +0.05 after the trim; if the top 5 percent carry most of the gain or the trimmed CI includes 0, the tail-fit reading wins.
3. Measured refit widening (Bf at least 100) for r2b_A, r2b_B, the calibration slope and the per-sex gains, instead of borrowing the R1 ratio.
4. Temperature recalibration fitted on training folds only, scored on held-out folds.
5. Sex: per-sex response-style indices (c1 to c5) and the per-sex share of near-constant responders.
6. A second implementation of model L, the l04 arm and the R2 G gains, to remove the "not re-derived" tag. This checks reproducibility, not the hypotheses.

## 5. Verification route

- C1 (R1 small): locked confirmation part (380 persons), only under a pre-registered test the owner approves, with refit CIs. Confirms if the refit CI lies inside plus or minus 0.05; refutes if CI low exceeds +0.05.
- C2 (miscalibration): same confirmation part. Confirms if the slope CI high stays below 1 (and below 0.9 for H4 failure in the strict sense).
- C3 (content): confirmation part for r_V; model L is unlikely to be identified there [unverified]. An independent open dataset with same-construct opposite-orientation lists would need a clean register row; I know of none (could not verify).
- C4, C11 (response style, row tendency, tail): confirmation part with the follow-up-2 trim rule fixed in the pre-registration. Confirms the row tendency if r2b_A's refit CI low stays above +0.05 after the trim.
- C8 (sex): confirmation part, pre-registered, with refit SEs.
- Any route needing new data from people: out of scope, D-018.

Causal verdict: premature. Nothing here tests causation.

## Claims

- **C1** (null, INFERENCE, weak). R1 null within plus or minus 0.05 under the fixed-gain CI, borderline under the refit widening; k* = 0; H1 not reached.
- **C2** (effect, DATA, moderate). Calibration slope below 1 in both models and both runs; H4 fails, against the plan's prediction.
- **C3** (null, DATA, weak). Content label not given; r_V inconclusive.
- **C4** (null, DATA, weak). R1 after screen-out; CI-low sign depends on implementation; response-style alternative.
- **C5** (null, DATA, weak). R1 point stays small across robustness arms.
- **C6** (effect, DATA, weak). RP gain under the fixed-gain CI; touches 0 at the upper refit ratio.
- **C7** (null, DATA, weak). Factor 1 beyond RP inside the bound, which is wider than the R1 gain.
- **C8** (effect, DATA, weak). Sex difference under fixed-gain SEs, not robust to widening.
- **C9** (null, DATA, weak). Education, age, income: inconclusive null.
- **C10** (null, DATA, weak). Per-family gains, description only, inconclusive.
- **C11** (effect, HYPOTHESIS, weak). Row tendency reading, tail-fit artefact as leading competitor.

Full text, number references and caveats are in the structured output of this run.
