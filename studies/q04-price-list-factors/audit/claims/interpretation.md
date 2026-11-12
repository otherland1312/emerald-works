# Q04 stage 6: interpretation into claims

Project labQ-q04, card Q04. Exploratory. Pilot of 200 exploration persons (econographics.tab, Dataverse doi:10.7910/DVN/IGVOFO v1.0, CC0 1.0, commercial use allowed; YouGov terms [unverified]; a person still has to read the Dataverse terms tab). The 380 confirmation persons stay unread. No new human data.

Sources for every number: main run r20261101181215-dcccfa (analysis/main.py) and the independent re-derivation r20261102070615-175c69 (reviews/303/rederive.py, L-BFGS-B instead of EM). Where the two differ I give both as "main / re-derived". Numbers that were not re-derived or mismatched carry the tag (not re-derived) or (mismatch), and no claim rests on them alone.

## Recorded deviations and corrections (restated as required)

- Gate 1 deviation, verbatim: "Gate 1 not run; resolved by the plan 3.1 fallback, both D codings run, R1 insensitive; sentinel check open". The analyst noted that r1_gain_Dalt (0.0190, not re-derived) is not equal to r1_gain_mean (0.0193), so some pilot D cells hold -1 codes. The -1000/12000 sentinel check is open.
- Wording correction for logscore_row_uniform: main uses -log(Kd), with Kd the number of offered categories (J-1 on standard screens, J on T, J+1 on D), not literal design J. The re-derivation used design J, which explains the mismatch (-2.809 / -2.841). This value is not used to support any claim.
- The 14 analyst mismatch replies exist only in the analysis_script handoff r20261102064845-5b6deb, because the write scope blocked a replies file.
- The plan's own wording rule (plan.md:246): no second wave, so the factor is never called a "trait" here.

## 1. Descriptive

**R1 (H1, H1n, H5 as one finding).** Adding one cross-family person factor to demographics, ability and response-style indices (1 + Z + C over 0 + Z + C) gives a mean held-out gain of 0.0193 / 0.0218 nats per held-out screen, fixed-gain 90 percent CI [0.0017, 0.0350] / [0.0061, 0.0362], n = 200 persons. This is far below the H1 positive threshold (CI low > +0.05). The fixed-gain CI lies inside plus or minus 0.05, so H1n equivalence holds under that CI. The refit check (not re-derived) gives a width ratio of 1.81 (resampling range 1.53 to 2.05). Widened by 1.81 around 0.0193 the interval is about [-0.011, 0.049]; at 2.05 about [-0.015, 0.053]. So H1n is "within plus or minus 0.05 under the fixed-gain CI; borderline under the refit check", and "CI excludes 0" is not robust. k* = 0 in both runs. H5 rests on the same step 0 to 1 contrast, so it is the same finding, not a second one. kstep_12 was not tested (the fixed sequence stopped at k* = 0) and was not re-derived.

The per-person gains are very skewed (skewness -4.16, excess kurtosis 34; analyst only). Median gain 0.035 / 0.033, 10th percentile -0.073 / -0.073, 90th percentile 0.135 / 0.136 (all matched). Share positive 0.675 / 0.700 (mismatch, tail-sensitive). Person SD 0.146 / 0.132 (mismatch, tail-sensitive).

**R1 robustness.**
- Response-quality screen-out (4 persons): 0.0157 [-0.0023, 0.0309] main, 0.0193 [0.0048, 0.0325] re-derived. The sign of the CI lower end depends on the implementation.
- Without the fixed-position families T and D: 0.026 [0.003, 0.047] / 0.030 [0.009, 0.048]. Widened by 1.81 (my arithmetic) about [-0.013, 0.065], which leaves the equivalence bound.
- Weak covariate shrinkage (ridge SD 5): 0.0157 [0.0005, 0.0286] / 0.0175 [0.0052, 0.0289]. Ridge SD 1 and collapse threshold 10 give similar values (matched).
- Survey weights: 0.0237 [0.0078, 0.0399] main (tagged mismatch) / 0.0191 [0.0027, 0.0359] re-derived.
- Descriptive p-values, side by side and not used as evidence: r1_p 0.059 / 0.019 (mismatch). The BH family p-values (for example P, V, M, X 0.197 / 0.127) are also implementation-sensitive.

**Per-family gains (descriptive, BH-corrected, tail-sensitive).** V 0.039 / 0.050 (mismatch), M 0.040 / 0.039, X 0.041 / 0.044, U 0.021 / 0.028 (U CI low -0.033 / -0.013, mismatch), T 0.009 / 0.008, D -0.003 / -0.003, P -0.010 / -0.013. The V and M CIs exclude 0 in both runs. The P CI touches 0 in main ([-0.021, 0.0001]) and lies below 0 in the re-derivation ([-0.023, -0.003]). T and D results cannot rule out survey position or fatigue (plan.md:252).

**Absolute benchmarks.** Mean row log score -2.442 / -2.442 nats per screen for 0 + Z + C and -2.404 / -2.404 for 1 + Z + C. CRPS on the p scale 0.163 / 0.163 and 0.154 / 0.154. These pooled row-level scores are not the R1 gain: R1 averages family means and uses the joint per-screen score, so the pooled difference (about 0.037) should not be read as the R1 effect. Spread across persons of the 1 + Z + C log score: SD 0.461 / 0.458, 90th percentile -1.60 / -1.59, 10th percentile -2.64 (mismatch, tail).

**Calibration (H4).** Calibration slope (temperature exponent) 0.792 [0.734, 0.851] / 0.798 [0.740, 0.855] for 1 + Z + C and 0.830 [0.780, 0.884] / 0.830 [0.780, 0.884] for 0 + Z + C. H4 equivalence ([0.9, 1.1]) fails in both runs. A slope below 1 means the held-out predicted row distributions are too sharp. ECE: 0.0187 / 0.0180 (k1) and 0.0139 / 0.0134 (k0); ece_diff "about 0.005, CI touching 0" ([-0.0006, 0.0087] / [-0.0007, 0.0083]).

**R2 content against layout (H2).** r_V (same-construct WTA against WTP residual correlation) 0.086 [-0.051, 0.225], n = 200, identical in both runs. The content label needs r_V CI high < 0, so it is not given. Model L: "not identified at this n (l04 arm), analyst run only, not re-derived". In the l04 arm profile coverage was 0.53 to 0.68 (below 0.80); the l08 arm passed (0.84 to 0.88). No claim is made about the direction of rho_L. The F- loading point estimate (2.773) lies outside its own bootstrap CI [2.775, 4.053], all not re-derived. The R2 G gains (not re-derived) are weight-sensitive: g_e 0.018 [0.003, 0.032] unweighted against -0.018 [-0.034, -0.001] weighted; g_minus -0.006 [-0.015, 0.003] unweighted against -0.030 [-0.046, -0.013] weighted.

**R2b habit (H3).** A general row-position factor RP (loading +1 on all screens) over 0 + Z + C- (C- is C without c5, the mean-p index): gain A = 0.058 [0.031, 0.088] / 0.059 [0.032, 0.088]. Factor 1 over RP + Z + C-: gain B = 0.005 [-0.012, 0.020] / 0.003 [-0.014, 0.017]. A's CI excludes 0 but its lower end is below +0.05, so the habit label is not given. Widened by the R1 refit ratio 1.81 (my arithmetic, the ratio was measured on R1 only): A about [0.006, 0.109], at 2.05 about [-0.001, 0.116]; B about [-0.024, 0.033], still inside plus or minus 0.05. Factor 1 test scores correlate 0.27 with c5 (r2c_corr_c5, analyst only, description).

**R4 groups (H6).** Sex: male 0.043 [0.027, 0.059] (n = 98) / 0.043 [0.027, 0.059]; female -0.003 [-0.032, 0.022] (n = 102) / 0.002 [-0.025, 0.026]. Holm p 0.077 / 0.088 (mismatch on Q and p in an earlier comparison; both below 0.10). With SEs widened by 1.81, Q would fall from about 5.3 to about 1.6 (my arithmetic), most likely not passing Holm. So: "passes Holm at 0.10 under fixed-gain SEs in both implementations; not robust to the refit widening". No pooled R1 statement without the per-sex CIs. grp_eta_sex = 0.019 / 0.024: the factor score does not track sex, but its predictive value differs by sex. Education, age and income: Holm p 1.0 in both runs, but no grouping met "homogeneous within delta", so these are "no evidence of heterogeneity, not shown homogeneous".

## 2. Mechanistic

Most parsimonious reading. The small cross-family signal is mostly a general tendency to switch early or late in a list (a row-position or response-style tendency), not a content preference that flips with list orientation. Evidence: (a) once c5 is removed from C, a fixed-loading row-position factor gains about 0.058 nats, and factor 1 adds nothing measurable beyond it (B inside plus or minus 0.05 in both runs); (b) the factor 1 scores correlate 0.27 with c5; (c) the content condition r_V is not negative (point 0.086); (d) the probability weighting family P, a minus-orientation family, gains nothing or slightly loses. With c5 already in C, the remaining R1 gain (about 0.02) would then be the part of the row tendency that c5 measures poorly. This is a HYPOTHESIS: the habit label itself failed (A CI low below +0.05, rho not identified).

Alternatives, each different in mechanism:
1. Tail-fit artefact. The R1 gain lives in a few persons (skewness -4.2, kurtosis 34). The two estimators fit those persons differently, which moves share_positive, person_sd, fam_V, fam_U and r1_p. A small number of near-deterministic responders (all-left or all-right switching) could produce the whole aggregate gain. The screen-out result (CI low -0.0023 / +0.0048) fits this reading.
2. Weak true content factor masked by a net. r_V is the net of a valuation correlation (pushes negative) and a shared row habit (pushes positive), so 0.086 is compatible with both being present and partly cancelling. "Undetermined" is not evidence of no content and not evidence of no habit.
3. Construct, not layout. All minus screens are probability weighting or WTP, so any plus-minus pattern, including P's slight negative gain, may reflect construct differences rather than orientation.
4. Survey position or fatigue. T and D sit at fixed slots; block-level drift in the randomised blocks would push plus and minus screens of a block together. The noTD result keeps the point estimate, but the deployed order is unverified (plan.md:250).
5. Shrunk demographics. Z enters with ridge SD 0.5, so the factor can absorb Z-related variance. The ridge SD 5 arm keeps a similar point estimate (0.016 / 0.017), which argues against this being the main source, under the fixed-gain CI.
6. Sex difference. The male-only gain could reflect a sex difference in response style (for example in consistent row use), or chance amplified by understated SEs. The data cannot separate these; it is exploratory.

Calibration. Slopes near 0.8 for both models point to over-sharp ordinal predictions, a common result for penalised maximum-likelihood fits evaluated out of sample [unverified]. The factor model is slightly sharper still (0.79 against 0.83), consistent with person scores being estimated with noise from few screens per family; the ECE difference does not confirm this.

## 3. Integration

- R1 and R2b agree: both show a small cross-family signal that disappears once a general row-position factor is present. R2 G gains (not re-derived, weight-sensitive) cannot add to this.
- r_V and the R2 content conditions agree on "content not shown"; model L cannot speak (not identified at this n).
- k* = 0 against published structures: Aguiar 2026 reports 2 and 7 retained components and the deposit has 6 components [V-note, via plan.md:244]. Memorisation label: high for factor structure, low for held-out log score, calibration, family hold-out and rotation-free rho (plan.md:245). k* = 0 does not reproduce any published count, so it cannot be a memorised replication; it is also a different question (held-out family prediction, not variance explained).
- Card prediction (power section): "plus-format factor" or "undetermined" for R2, and WTA/WTP "undetermined". The R2 result matches the "undetermined" side. H1 predicted a positive gain above +0.05; that did not happen.
- Charter confounders checked: response style (partly testable, see follow-ups), screen position and fatigue (noTD arm; deployed order unverified), construct against layout (untestable at this design except WTA/WTP), shrunk baseline (ridge SD 5 arm), weights (R1 stable, R2 sign flips), D coding (Gate 1 open; R1 insensitive), a single 2017 walk-through for screen orientation.
- Charter relevance: the static single-session baseline that dynamic-state models must beat is 0 + Z + C at about -2.44 nats per screen, with factor 1 adding at most a few hundredths. Individual-level predictability varies a lot (person SD of log score about 0.46), much more than the factor gain.

## 4. Computational follow-up

1. Response-style decomposition on the pilot: refit R1 with c5 removed (1 + Z + C- over 0 + Z + C-) and compare with r2b_A; confirms the row-tendency reading if the R1 gain rises to about r2b_A and B stays inside plus or minus 0.05; refutes it if factor 1 gains clearly beyond RP.
2. Tail influence: recompute r1_gain_mean and CI after removing the 5 percent of persons with the most negative and the most positive g_i, and after removing persons with near-constant p across screens. Confirms the tail reading if the CI moves clearly to 0.
3. Refit-bootstrap CIs (Bf at least 100) for r2b_A, r2b_B, the calibration slope and the per-sex gains, so the widening is measured instead of borrowed from R1.
4. Calibration: refit with a post-hoc temperature fitted on training folds only and score held-out folds; if held-out log score improves by more than the R1 gain, calibration matters more than the factor for the benchmark.
5. Second implementation of model L, the l04 recovery arm and the R2 G gains, so those numbers can lose the "not re-derived" tag. This checks reproducibility only, not the hypotheses.

## 5. Verification route

- R1 / H1n (small or negligible gain): locked confirmation part (380 persons), only under a pre-registered test the owner approves. Confirm if the CI lies inside plus or minus 0.05 with refit CIs; refute if CI low exceeds +0.05.
- H4 calibration: same confirmation part; confirm miscalibration if the refit CI of the slope stays below 0.9.
- Row-tendency reading (r2b_A, r2b_B): same confirmation part; confirm if A's refit CI low exceeds +0.05 and B stays inside plus or minus 0.05.
- Content (r_V, model L): confirmation part, but model L is unlikely to be identified at n = 380 with 6 minus screens [unverified]. An independent open dataset with opposite-orientation price lists for the same construct would be needed; I know of no register row for one (could not verify).
- Sex heterogeneity: confirmation part, pre-registered with refit SEs.
- Any route needing new data from people: out of scope, D-018.

Causal verdict: premature. Nothing here tests causation.
