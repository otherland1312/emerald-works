# Q04 stage 6: interpretation into claims, revision 4

Project labQ-q04, card Q04. Exploratory: nothing here is confirmatory. This file replaces `interpretation.md`, `interpretation-r2.md` and `interpretation-r3.md`. It answers the minor findings of critic r20261102120703-143714 and lab head r20261102120858-2d106f. The ledger now holds C1 to C11 from r3. The major finding (C1 to C5 missing from the ledger) is closed on the ledger side. I did not cause that and cannot see how it was fixed.

Data: a pilot of 200 exploration persons (econographics.tab, Dataverse doi:10.7910/DVN/IGVOFO v1.0). Licence CC0 1.0, so commercial use is allowed. YouGov terms are [unverified], and a person still has to read the Dataverse terms tab. The 380 confirmation persons stay unread. No new human data.

Sources: main run r20261101181215-dcccfa (analysis/main.py) and the independent re-derivation r20261102070615-175c69 (reviews/303/rederive.py). "a / b" means main / re-derived. "My arithmetic" means I computed the value from registered numbers; it is not a registered number. The refit widening scales the fixed-gain CI width around the main point estimate, by r1_refit_width_ratio 1.81 (and by q95 2.05). The ratio is not re-derived, so I use it only to widen intervals.

## 0. What changed from r3

- C4 and C5 now name the H1n bound (90 percent CI inside plus or minus 0.05 nats per held-out screen) and say where each interval sits against it, under the fixed-gain CI and after widening.
- C3 and C10 say "description only" in their first words. The schema has no 'description' kind, so they keep the kind 'null' as a placeholder. Neither one is a null finding. Runner: please allow a 'description' claim_kind.
- C5 cites the exact registered names (r1_gain_ridge5 / _ci_low / _ci_high, r1_gain_collapse10 / ..., r1_gain_noTD / ...).
- C9 cites all 9 band estimates and CIs. The widest band CIs are educ b2 [-0.042, 0.036], age b1 [-0.039, 0.039] and income b1 [-0.030, 0.047].
- C8 stays a labelled candidate at weak strength, with no registered difference CI.
- The borrowed refit widening for C2, C6 and C7 is used only in the conservative direction.
- carried_tags is still stale. It lists r1_gain_weighted, r4_sex_Q and r4_sex_p_holm as "mismatch", but comparison r20261102070615-175c69 matches all three. I keep the conservative reading: description only, never cited first. Runner: please rebuild carried_tags.

## 0b. Carried deviations, restated

- Gate 1 deviation, verbatim: "Gate 1 not run; resolved by the plan 3.1 fallback, both D codings run, R1 insensitive; sentinel check open".
- Kd wording correction: logscore_row_uniform in the main run uses -log(Kd), where Kd is the number of offered categories, not the literal design J. This explains the mismatch (-2.809 / -2.841). No claim rests on this value.
- r1_p and the BH p-values are cited as description only, never as evidence. Both values are given and they are implementation-sensitive.
- H1n and H5 count as one finding. kstep_12 was not tested (the sequence stopped at k* = 0).
- R2 G gains are weight-sensitive (G_E 0.018 unweighted, -0.018 weighted) and not re-derived.
- Model L: "not identified at this n (l04 arm), analyst run only, not re-derived". I make no claim on the direction of rho.

## 1. Descriptive

- **R1.** 1 + Z + C over 0 + Z + C gains 0.0193 / 0.0218 nats per held-out screen, fixed-gain 90 percent CI [0.0017, 0.0350] / [0.0061, 0.0362], n = 200. Widened it is about [-0.011, 0.049] at 1.81 and [-0.015, 0.053] at 2.05. k* = 0 in both runs. H1 predicted a positive label and did not reach it.
- **Screen-out of 4 persons.** 0.0157 [-0.0023, 0.0309] / 0.0193 [0.0048, 0.0325]. The CI lower end is -0.0023 (main) and +0.0048 (independent re-derivation), so its sign depends on the implementation. Widened (main): about [-0.014, 0.046] at 1.81 and [-0.018, 0.050] at 2.05. That is inside plus or minus 0.05, and at the upper end of the ratio range it touches the bound.
- **Ridge SD 5.** 0.0157 [0.0005, 0.0286] / 0.0175 [0.0052, 0.0289]. Widened: about [-0.010, 0.041] at 1.81 and [-0.013, 0.045] at 2.05.
- **Collapse 10.** 0.0191 [0.0039, 0.0329] / 0.0199 [0.0054, 0.0332]. Widened: about [-0.007, 0.045] at 1.81 and [-0.011, 0.049] at 2.05.
- **No T/D.** 0.0260 [0.0033, 0.0465] / 0.0296 [0.0092, 0.0485]. Widened: about [-0.013, 0.065] at 1.81, which leaves the bound.
- **Calibration.** Slope k1 0.792 [0.734, 0.851] / 0.798 [0.740, 0.855]. Slope k0 0.830 [0.780, 0.884] in both runs. Widened by 2.05, k1 is still below 1. ece_diff is about 0.005, CI touching 0.
- **WTA/WTP.** r_V 0.086 [-0.051, 0.225], n = 200, both runs.
- **R2b.** A 0.058 [0.031, 0.088] / 0.059 [0.032, 0.088]. B 0.005 [-0.012, 0.020] / 0.003 [-0.014, 0.017].
- **Per-family gains, fixed-gain.** M 0.040 [0.004, 0.075] / 0.039 [0.004, 0.074]. V 0.039 [0.004, 0.072] / 0.050 [0.014, 0.085] (tail-sensitive). X, U, T and D include 0 in the main run. P is -0.010 [-0.021, 0.0001] / -0.013 [-0.023, -0.003]. Widened by 1.81, every family CI includes 0.
- **Groups.**
  - Male 0.043 [0.027, 0.059], n = 98. Female -0.003 [-0.032, 0.022] / +0.002 [-0.025, 0.026], n = 102.
  - Education bands: b1 0.029 [0.007, 0.050]; b2 0.001 [-0.042, 0.036]; b3 0.028 [0.004, 0.048].
  - Age bands: b1 0.004 [-0.039, 0.039]; b2 0.033 [0.013, 0.052]; b3 0.022 [-0.001, 0.044].
  - Income bands: b1 0.012 [-0.030, 0.047]; b2 0.014 [-0.013, 0.038]; b3 0.037 [0.014, 0.059].
  - Holm p is 1.0 for education, age and income in both runs.

## 2. Mechanistic

Most parsimonious reading (HYPOTHESIS): the small cross-family signal is mostly a general tendency to switch early or late, partly captured by c5. It is not an option-content preference. Support: RP gains about 0.058 without c5, factor 1 adds about 0.004 beyond RP, and r_V is not negative.

Leading competitor: tail-fit by near-deterministic responders plus response style. The gains are very skewed (analyst only), the two runs disagree mostly on tail quantities, and the screen-out moves the R1 CI lower end to about 0.

Other alternatives:
- masked content, where valuation correlation and habit cancel in r_V;
- construct rather than layout, since all minus screens are P or WTP;
- position drift or fatigue, since the deployed order is unverified;
- Z variance absorbed under shrinkage (ridge SD 5 argues against this as the main source).

Calibration slopes near 0.8 in both models fit over-sharp out-of-sample predictions from penalised ordinal fits [unverified as a general pattern].

## 3. Integration

R1, R2b and the robustness arms agree that the signal is small, and all point estimates are well inside plus or minus 0.05. The 0.05 bound is wider than the R1 gain itself, so B inside the bound does not by itself show that factor 1 is only RP.

Charter confounders:
- response style: tested only by the screen-out and c5;
- position and fatigue: noTD arm only, with the order unverified;
- construct against layout: testable only through WTA/WTP;
- shrunk baseline: ridge SD 5;
- survey weights: R1 stable, R2 G changes sign;
- D coding: Gate 1 open;
- orientation: from one 2017 walk-through.

For sex, a difference in response style between men and women is untested.

## 4. Computational follow-up

1. Run r2b_A and r2b_B (a) with the screen-out, (b) with a near-constant-p trim whose cut is fixed in advance (suggestion: SD of p over the 20 oriented screens below 0.05), and (c) report the top-5-percent share of the r2b_A gain.
2. Measure the refit widening (Bf at least 100) for r2b_A, r2b_B, the calibration slope, the per-family, per-band and per-sex gains, plus a refit-bootstrap CI for the male-female difference and for the pairwise band differences (H6).
3. Response-style decomposition: 1 + Z + C- over 0 + Z + C-.
4. Temperature recalibration fitted on training folds only.
5. A second implementation of model L, the l04 arm and the refit ratio. This checks reproducibility only and is not a verification route.

## 5. Verification route

- C1, C4, C5: the locked confirmation part (380 persons), under a pre-registered test the owner approves, with refit CIs. Confirmed if the refit CI lies inside plus or minus 0.05. Refuted if CI low is above +0.05 or CI high is above 0.05 with the point outside.
- C2: the confirmation part. Miscalibration is confirmed if the refit slope CI excludes 1. H4 equivalence fails if the CI is not inside [0.9, 1.1].
- C3: the confirmation part for r_V. An independent open dataset would need a clean register row; I know of none (could not verify).
- C6, C7, C11: the confirmation part, with the trim rule fixed in the pre-registration.
- C8: candidate for the confirmation part. The confirmatory quantity is a refit-bootstrap CI for the male-female difference.
- C9, C10: the confirmation part, with refit CIs.
- New data from people: out of scope, D-018.

Causal verdict: premature.

## Claims (full text; the same records are in the structured output)

- C1 (null, INFERENCE, weak): see structured output; text as in r3, unchanged.
- C2 (effect, DATA, moderate proposed): unchanged; route wording fixed.
- C3 (description only; kind null by schema; DATA, weak).
- C4 (null, DATA, weak): now names the H1n bound.
- C5 (null, DATA, weak): exact names, names the H1n bound.
- C6, C7 (unchanged substance). C8 (weak candidate). C9 (all band CIs). C10 (description only). C11 (HYPOTHESIS).

Full claim texts are repeated in the structured output of this run.
