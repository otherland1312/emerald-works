# Q04 stage 6: interpretation into claims, revision 6

Project labQ-q04, card Q04. Exploratory: nothing here is confirmatory.

Why this file exists: critic r20261102131235-7b1d78 accepted interpretation-r5.md (C1 to C11), and lab head r20261102131350-ccab5a planned no more stage-6 tasks. This interpret run was still scheduled, with an empty input. To avoid churn, I change no claim text, kind, evidence class, number reference or strength. I only apply the two minor text fixes that the lab head carried to stage 7, so that the report can quote one consistent source:

1. The verification route is now two-sided: "refuted" means the refit CI lies entirely outside [-0.05, +0.05] (lower end above +0.05 or upper end below -0.05).
2. Section 2 now gives "0.005 / 0.003" (main / re-derived) for factor 1 beyond RP, the values in C7, instead of "about 0.004".

I also write every claim out in full here, because r5 referred back to r4 for some texts. The texts are the ones the ledger already holds. Runner: if this run was scheduled twice by mistake, please check why; no new content is needed at stage 6.

Data: a pilot of 200 exploration persons (econographics.tab, Dataverse doi:10.7910/DVN/IGVOFO v1.0). Licence CC0 1.0, so commercial use is allowed. YouGov terms are [unverified], and a person still has to read the Dataverse terms tab. The 380 confirmation persons stay unread. No new human data.

Sources: main run r20261101181215-dcccfa (analysis/main.py) and the independent re-derivation r20261102070615-175c69 (reviews/303/rederive.py). "a / b" means main / re-derived. "My arithmetic" means I computed the value from registered numbers; it is not a registered number. The refit widening scales the fixed-gain CI width around the main point estimate by r1_refit_width_ratio 1.81 (and by q95 2.05). The ratio is not re-derived, so I use it only to widen intervals.

Runner requests, still open:
- Add a 'description' claim_kind and re-tag C3 and C10. They use 'null' only as a placeholder; neither is a null finding.
- Rebuild carried_tags from comparison r20261102070615-175c69. r1_gain_weighted, r4_sex_Q and r4_sex_p_holm all match there but are still tagged "mismatch". I keep the conservative reading.

## 0. Carried deviations, restated

- Gate 1 deviation, verbatim: "Gate 1 not run; resolved by the plan 3.1 fallback, both D codings run, R1 insensitive; sentinel check open".
- Kd wording correction: logscore_row_uniform in the main run uses -log(Kd), where Kd is the number of offered categories, not the literal design J. This explains the mismatch (-2.809 / -2.841). No claim rests on this value.
- r1_p (0.059 / 0.019) and the BH p-values are description only, never evidence. They are implementation-sensitive.
- H1n and H5 count as one finding. kstep_12 was not tested (the sequence stopped at k* = 0) and was not re-derived.
- R2 G gains are weight-sensitive (G_E 0.018 [0.003, 0.032] unweighted, -0.018 [-0.034, -0.001] weighted) and not re-derived.
- Model L: "not identified at this n (l04 arm), analyst run only, not re-derived". No claim on the direction of rho. The F- loading bootstrap does not contain its point estimate.
- ece_diff: "about 0.005, CI touching 0".
- The screen-out CI lower end is -0.0023 (main) and +0.0048 (independent re-derivation): its sign depends on the implementation.

## 1. Descriptive

- **R1.** 1 + Z + C over 0 + Z + C gains 0.0193 / 0.0218 nats per held-out screen, fixed-gain 90 percent CI [0.0017, 0.0350] / [0.0061, 0.0362], n = 200. Widened: about [-0.011, 0.049] at 1.81 and [-0.015, 0.053] at 2.05. k* = 0 in both runs. H1 predicted a positive label and did not reach it.
- **By sex (no pooled statement without this).** Male 0.043 [0.027, 0.059], n = 98, both runs. Female -0.003 [-0.032, 0.022] / +0.002 [-0.025, 0.026], n = 102. Holm p 0.077 / 0.088: passes at 0.10 under fixed-gain SEs in both implementations, not robust to the refit widening. grp_eta_sex is about 0.02.
- **Screen-out of 4 persons.** 0.0157 [-0.0023, 0.0309] / 0.0193 [0.0048, 0.0325]. Widened (main): about [-0.014, 0.046] at 1.81 and [-0.018, 0.050] at 2.05.
- **Ridge SD 5.** 0.0157 [0.0005, 0.0286] / 0.0175 [0.0052, 0.0289]. Widened: about [-0.010, 0.041] at 1.81 and [-0.013, 0.045] at 2.05.
- **Collapse 10.** 0.0191 [0.0039, 0.0329] / 0.0199 [0.0054, 0.0332]. Widened: about [-0.007, 0.045] at 1.81 and [-0.011, 0.049] at 2.05.
- **No T/D.** 0.0260 [0.0033, 0.0465] / 0.0296 [0.0092, 0.0485]. Widened: about [-0.013, 0.065] at 1.81, which leaves the bound.
- **Calibration.** Slope k1 0.792 [0.734, 0.851] / 0.798 [0.740, 0.855]. Slope k0 0.830 [0.780, 0.884] in both runs. Widened by 2.05, k1 is about [0.672, 0.912], still below 1. ece_diff is about 0.005, CI touching 0. H4 fails in both runs.
- **WTA/WTP.** r_V 0.086 [-0.051, 0.225], n = 200, both runs.
- **R2 G_E (not re-derived).** 0.018 [0.003, 0.032] unweighted, -0.018 [-0.034, -0.001] weighted.
- **R2b.** A 0.058 [0.031, 0.088] / 0.059 [0.032, 0.088]. B 0.005 [-0.012, 0.020] / 0.003 [-0.014, 0.017].
- **Per-family gains, fixed-gain.** M 0.040 [0.004, 0.075] / 0.039 [0.004, 0.074]. V 0.039 [0.004, 0.072] / 0.050 [0.014, 0.085] (tail-sensitive). X, U, T and D include 0 in the main run. P is -0.010 [-0.021, 0.0001] / -0.013 [-0.023, -0.003]. Widened by 1.81, every family CI includes 0. BH-adjusted p 0.197 / 0.127 for M, V, P and X (description only, implementation-sensitive).
- **Other groups.** Education b1 0.029 [0.007, 0.050]; b2 0.001 [-0.042, 0.036]; b3 0.028 [0.004, 0.048]. Age b1 0.004 [-0.039, 0.039]; b2 0.033 [0.013, 0.052]; b3 0.022 [-0.001, 0.044]. Income b1 0.012 [-0.030, 0.047]; b2 0.014 [-0.013, 0.038]; b3 0.037 [0.014, 0.059]. Holm p 1.0 for education, age and income in both runs.

## 2. Mechanistic

Most parsimonious reading (HYPOTHESIS): the small cross-family signal is mostly a general tendency to switch early or late, partly captured by c5. It is not an option-content preference. Support: RP gains 0.058 / 0.059 without c5, factor 1 adds 0.005 / 0.003 (main / re-derived) beyond RP, and r_V is not negative.

Leading competitor: tail-fit by near-deterministic or near-constant responders plus response style, which may also explain the sex split. The gains are very skewed (analyst only), the two runs disagree mostly on tail quantities, and the screen-out moves the R1 CI lower end to about 0.

Other alternatives:
- masked content, where valuation correlation and habit cancel in r_V;
- construct rather than layout, since all minus screens are P or WTP;
- position drift or fatigue, since the deployed order is unverified;
- Z variance absorbed under shrinkage (ridge SD 5 argues against this as the main source);
- for the sex difference: a sex difference in response style or near-constant responding (untested).

Calibration slopes near 0.8 in both models fit over-sharp out-of-sample predictions from penalised ordinal fits [unverified as a general pattern].

## 3. Integration

R1, R2b and the robustness arms agree that the signal is small, and all point estimates are well inside plus or minus 0.05. The 0.05 bound is wider than the R1 gain itself, so B inside the bound does not by itself show that factor 1 is only RP. The pooled R1 hides a sex split under fixed-gain SEs that does not survive the refit widening.

Charter confounders:
- response style: tested only by the screen-out and c5;
- position and fatigue: noTD arm only, with the order unverified;
- construct against layout: testable only through WTA/WTP;
- shrunk baseline: ridge SD 5;
- survey weights: R1 stable, R2 G changes sign;
- D coding: Gate 1 open;
- orientation: from one 2017 walk-through.

## 4. Computational follow-up

1. Run r1_gain, r2b_A and r2b_B (a) with the screen-out, (b) with a near-constant-p trim whose cut is fixed in advance (suggestion: SD of p over the 20 oriented screens below 0.05), and (c) report the top-5-percent share of each gain. Also by sex.
2. Measure the refit widening (Bf at least 100) for r2b_A, r2b_B, the calibration slope, the per-family, per-band and per-sex gains, plus a refit-bootstrap CI for the male-female difference and for the pairwise band differences (H6).
3. Response-style decomposition: 1 + Z + C- over 0 + Z + C-, by sex as well.
4. Temperature recalibration fitted on training folds only.
5. A second implementation of model L, the l04 arm and the refit ratio. This checks reproducibility only and is not a verification route.

## 5. Verification route

- C1, C4, C5: the locked confirmation part (380 persons), under a pre-registered test the owner approves, with a refit 90 percent CI of the R1 gain. Three outcomes:
  - refit CI inside [-0.05, +0.05]: equivalence confirmed;
  - refit CI entirely outside [-0.05, +0.05] (lower end above +0.05 or upper end below -0.05): refuted;
  - anything else: inconclusive.
  For C1 and C4 the pre-registration also fixes the near-constant-p trim cut in advance and reports the top-5-percent share of the gain, to separate the tail-fit reading from a general row tendency. Per-sex refit CIs are reported next to the pooled result.
- C2: the confirmation part. Miscalibration is confirmed if the refit slope CI excludes 1. H4 equivalence fails if the CI is not inside [0.9, 1.1].
- C3: the confirmation part for r_V. An independent open dataset would need a clean register row; I know of none (could not verify).
- C6, C7, C11: the confirmation part, with the trim rule fixed in the pre-registration.
- C8: candidate for the confirmation part. The confirmatory quantity is a refit-bootstrap CI for the male-female difference.
- C9, C10: the confirmation part, with refit CIs.
- New data from people: out of scope, D-018.

Causal verdict: premature.

## Claims (full text; the same records are in the structured output)

Shared caveat SEX (C1, C4, C5), word for word: "The pooled R1 gain hides a sex difference under fixed-gain SEs: male 0.043 [0.027, 0.059], female -0.003 [-0.032, 0.022] / +0.002 [-0.025, 0.026]; Holm p 0.077 / 0.088 passes at 0.10 under fixed-gain SEs in both implementations but is not robust to the refit widening (see C8)."

- **C1** (null, INFERENCE, weak). One cross-family person factor adds 0.019 nats per held-out screen beyond demographics, ability and response-style indices (90 percent fixed-gain CI 0.002 to 0.035; re-derived 0.022, 0.006 to 0.036; n = 200), with k* = 0 in both runs. This is inside the H1n bound of plus or minus 0.05 under the fixed-gain CI but borderline under the refit widening (about -0.011 to 0.049 at ratio 1.81, -0.015 to 0.053 at 2.05). Against the plan's prediction, H1's positive label (CI low above +0.05) was not reached.
- **C2** (effect, DATA, moderate proposed). Held-out predicted row probabilities are too sharp: the calibration slope is 0.792 (90 percent CI 0.734 to 0.851; re-derived 0.798, 0.740 to 0.855) for 1 + Z + C and 0.830 (0.780 to 0.884) for 0 + Z + C. H4, which predicted a slope CI inside [0.9, 1.1], fails in both runs, against the plan's prediction. Whether k1 is worse calibrated than k0 is not settled (ece_diff about 0.005, CI touching 0).
- **C3** (description only; kind null by schema; DATA, weak). The content label is not given, because the same-construct WTA against WTP residual correlation is 0.086 (90 percent CI -0.051 to 0.225, n = 200, both runs), which is inconclusive. r_V is a net of valuation correlation and habit, so this is evidence neither of no habit nor of no content. G_E 0.018 [0.003, 0.032] unweighted, -0.018 [-0.034, -0.001] weighted, not re-derived.
- **C4** (null, DATA, weak). After the response-quality screen-out of 4 persons, the R1 gain is 0.016 (90 percent CI -0.002 to 0.031) in the main run and 0.019 (0.005 to 0.032) re-derived. Both are inside the H1n bound, but the sign of the CI lower end depends on the implementation, and refit widening gives about -0.014 to 0.046 at 1.81 and -0.018 to 0.050 at 2.05, which touches the bound. Response style is a live alternative for part of the R1 signal.
- **C5** (null, DATA, weak). Across ridge SD 5, collapse threshold 10 and the arm without T and D, the R1 point estimate stays between 0.016 and 0.030 in both runs, and every fixed-gain CI is inside plus or minus 0.05. After widening at 1.81, ridge5 (about -0.010 to 0.041) and collapse10 (about -0.007 to 0.045) stay inside, but noTD (about -0.013 to 0.065) leaves the bound, so equivalence is inconclusive there.
- **C6** (effect, DATA, weak). Under the fixed-gain CI, a fixed-loading row-position factor improves held-out prediction over a baseline without c5 by 0.058 (90 percent CI 0.031 to 0.088; re-derived 0.059, 0.032 to 0.088). At the upper refit ratio the CI touches 0 (about -0.001 to 0.116). Its lower end is below +0.05, so the habit label is not given.
- **C7** (null, DATA, weak). Factor 1 adds 0.005 beyond the row-position factor (90 percent CI -0.012 to 0.020; re-derived 0.003, -0.014 to 0.017), inside plus or minus 0.05 after widening (about -0.024 to 0.033). Because the bound is wider than the R1 gain itself, this cannot on its own show that factor 1 carries nothing beyond the row tendency at the scale of R1.
- **C8** (effect, DATA, weak, candidate). Exploratory, a candidate for the confirmation part: per-sex fixed-gain CIs do not overlap (men 0.043, 0.027 to 0.059, both runs, n = 98; women -0.003, -0.032 to 0.022 main, +0.002, -0.025 to 0.026 re-derived, n = 102); after refit widening they overlap. No pooled R1 statement is made without these per-sex CIs.
- **C9** (null, DATA, weak). Across education, age and income bands there is no evidence of heterogeneity (Holm p 1.0 in both runs), but homogeneity within plus or minus 0.05 is not shown, so H6 is inconclusive for these groupings.
- **C10** (description only; kind null by schema; DATA, weak). The unadjusted fixed-gain per-family CIs exclude 0 for M and V in both runs; after refit widening every family CI includes 0, so the per-family pattern is inconclusive. BH-adjusted p 0.197 / 0.127 for M, V, P and X (description only, implementation-sensitive).
- **C11** (effect, HYPOTHESIS, weak). The cross-family signal may mostly be a general tendency to switch early or late, partly captured by c5, rather than an option-content preference. The leading competitor is a tail-fit artefact by near-deterministic responders plus response style.
