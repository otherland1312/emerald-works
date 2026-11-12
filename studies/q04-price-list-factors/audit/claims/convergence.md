# Convergence report, labQ-q04 (stage 7, revision after critic r20261102131901-d54314)

Exploratory. Nothing here is a confirmatory result. Claims are taken as settled from analysis/claims/interpretation-r6.md (C1 to C11). This revision changes only the items routed by lab head r20261102132011-41e7b9: two stage-7 corrections to r6 (section 0), a reworded dissent 9, and new dissents 11 and 12. Everything else is unchanged from the accepted analysis.

## Step 0: stage-7 corrections to interpretation-r6.md

These corrections close the two carried stage-7 conditions. They apply to the r6 text as if written there. The claims C1 to C11 are not changed.

**Correction 1 (r6.md:44, section 1 "Other groups").** The band CIs that exclude 0, namely education b1 0.029 [0.007, 0.050], education b3 0.028 [0.004, 0.048], age b2 0.033 [0.013, 0.052] and income b3 0.037 [0.014, 0.059], are fixed-gain, likely too narrow; after refit widening at 1.81 every band CI includes 0 or nearly so (my arithmetic, ratio not re-derived). Widened around the point estimate at 1.81, they are about: education b1 -0.011 to 0.067, education b3 -0.015 to 0.065, age b2 -0.004 to 0.067, income b3 -0.005 to 0.077 (my arithmetic). All four then include 0. The ratio 1.81 (r1_refit_width_ratio, not re-derived) was measured on the pooled R1 and is used here only to widen.

**Correction 2 (r6.md:89, C2 verification route).** The confirmation route for C2 has three outcomes:
- refit slope CI entirely below 1: miscalibration confirmed;
- CI inside [0.9, 1.1]: C2 refuted;
- anything else: inconclusive.

The two-sided "refuted" outcome for C1, C4 and C5 (r6.md:86) and the 0.005 / 0.003 values (r6.md:48) stay as they are.

## Step 1: shared conclusion

**Shared conclusion:** In the 200-person exploration pilot, adding one cross-family person factor beyond Z and C gives at most a small held-out gain (R1 point estimates 0.016 to 0.030 nats per held-out screen across the primary run, the screen-out and three robustness arms, in both implementations). Every fixed-gain 90 percent CI lies inside plus or minus 0.05, and equivalence becomes borderline or inconclusive after refit widening.

Contributing claims: C1 (primary R1, k* = 0), C4 (R1 after the response-quality screen-out), C5 (R1 under ridge SD 5, collapse threshold 10 and no T/D). The sex caveat holds for every pooled R1 statement here: male 0.043 [0.027, 0.059], female -0.003 [-0.032, 0.022] / +0.002 [-0.025, 0.026]; the Holm result passes at 0.10 under fixed-gain SEs in both implementations but is not robust to the refit widening (C8).

Not included, and why:
- C7 (factor 1 beyond the row-position factor, 0.005 / 0.003) answers a different contrast (RP + Z + C- baseline). Its own text says the 0.05 bound cannot show that factor 1 carries nothing beyond the row tendency at the R1 scale.
- C6 and C11 are about the row-position factor and a hypothesis. They are not R1 gain size.
- C2 (calibration), C3 and C10 (description only), C8 and C9 (subgroups) do not state the size of the pooled R1 gain.

## Step 2: independence

- **shared_subjects: true.** C1, C4 and C5 all use the same 200 pilot caseids from econographics.tab (the exploration part of split econographics, unit column caseid). C4 drops 4 of these persons (n_screened_out_rq = 4). It does not use new persons.
- **shared_code: true.** All numbers come from one script, analysis/main.py (result run r20261101181215-dcccfa): r1_gain_mean, r1_gain_rq, r1_gain_ridge5, r1_gain_collapse10, r1_gain_noTD. The re-derivation is also one script for all of them (reviews/303/rederive.py). The key step, the family-held-out 5 x 5 CV gain of 1 + Z + C over 0 + Z + C, is the same function with one setting changed per arm.
- **shared_confounding: true.** All arms share the same Z and C covariates, the same 26 screens and family grouping (the noTD arm uses 5 of the 7 families), the same unverified deployed screen order, the same skewed per-person gain distribution (r1_skew -4.16, r1_kurt 34.3, analyst only), and the same response-style alternative (r2c_corr_c5 0.27, analyst only).
- **Independently motivated: no.** C4 and C5 are robustness variants that check C1. That is confirmation of one analysis, not convergence.

## Step 3: upgrade rule

Shared subjects and shared code are both true, so no upgrade is allowed. The ledger strengths are C1 weak, C4 weak, C5 weak. The lowest is weak, so the proposed strength is **weak**, with no upgrade. The conclusion is also an equivalence-type (bounded or null) result, and convergence of absence would not upgrade in any case. These three claims are one finding, checked for robustness. They are not three independent pieces of evidence.

## Step 4: dissenting signals

1. C1: after refit widening at the top of the ratio range (2.05), the R1 interval is about -0.015 to 0.053. Its upper end leaves the +0.05 bound, so H1n equivalence fails there. The ratio itself (r1_refit_width_ratio 1.81, q95 2.05) was not re-derived.
2. C1: the per-person gains are heavily skewed (r1_skew -4.16, r1_kurt 34.3, analyst only). A few persons carry much of the signal, and the near-constant-p trim and top-5-percent share tests have not been run.
3. C1: r1_p is 0.059 (main) against 0.019 (re-derived), a mismatch. The descriptive evidence for a nonzero gain depends on the implementation.
4. C4: the screen-out CI lower end is -0.0023 (main) and +0.0048 (re-derived), so its sign depends on the implementation. At ratio 2.05 the widened interval is about -0.018 to 0.050 and touches the bound.
5. C5: the noTD arm (0.026 main / 0.030 re-derived) widened at 1.81 is about -0.013 to 0.065. That leaves the bound, so equivalence is inconclusive for the five position-randomised families.
6. C5: the r1_gain_ridge5 CI lower end is 0.0005 (main) against 0.0052 (re-derived). This does not flip a sign, but the ridge5 arm is fragile near 0.
7. C8 (number in the C1/C4/C5 refs): the male band gain is 0.043, 90 percent CI 0.027 to 0.059, in both runs. Its upper end is above +0.05, so the "small for everyone" reading does not hold for men under fixed-gain SEs. The female band is about 0 (-0.003 / +0.002). r4_sex_p_holm 0.077 / 0.088 is description only and not robust to refit widening.
8. C10 (per-family R1 gains from the same work): fam_V is 0.039 (main) / 0.050 (re-derived, mismatch, tail-sensitive), with re-derived CI upper end 0.085. Fam_M (CI to 0.075) and fam_X (CI to 0.078 / 0.080) also reach above 0.05. Single held-out families can carry larger gains than the pooled mean. These are fixed-gain CIs; after refit widening every family CI includes 0.
9. C6 (related work): a row-position factor gains 0.058 (CI 0.031 to 0.088) over a baseline without c5; the point estimate exceeds 0.05, so the small R1 gain depends on c5 being in C. (Re-derived 0.059, 0.032 to 0.088.) This is the row-position factor's gain, not factor 1's.
10. C2 (same models): the calibration slope is 0.792 / 0.798 (CI 0.734 to 0.851 / 0.740 to 0.855) for 1 + Z + C. The log-score gains are measured on miscalibrated (too sharp) predictions, so their size may change after recalibration. This is a HYPOTHESIS that no claim states.
11. C7: its own caveat that the plus or minus 0.05 bound is wider than the R1 gain (0.019 / 0.022), so "inside plus or minus 0.05" says little about whether the gain is near zero. The same limit applies to the H1n equivalence in C1, C4 and C5: "inside the bound" is partly a property of the bound.
12. C9 (band numbers from the same work): the income b3 fixed-gain upper end is 0.059 / 0.057, above +0.05, as for the male band. After refit widening at 1.81 it is about -0.005 to 0.077 (my arithmetic, ratio not re-derived).

all_agreed: false.

## Hypotheses for later questions (not claims)

- HYPOTHESIS: the R1 gain may be concentrated in men and in a small tail of near-deterministic responders. A per-sex near-constant-p trim on the confirmation part would test this.
- HYPOTHESIS: temperature recalibration might change the R1 gain, because both models are too sharp.

## Carried to the report

- Strongest alternative: a tail-fit by near-deterministic responders plus response style, which may also explain the sex split. The trim (cut fixed in advance), the top-5-percent share (including for r2b_A and r2b_B) and the per-sex trim belong only to the confirmation route.
- H1's positive label was not reached, and H4 calibration fails in both runs (slope 0.792 / 0.798). An equivalence-bounded or null result is a valid result.
- Model L: "not identified at this n (l04 arm), analyst run only, not re-derived", with no claim about the direction of rho. The refit ratio 1.81 (range 1.53 to 2.05) is used only to widen intervals.
- Other stage-6 conditions stay as in r6: the Gate 1 sentence ("Gate 1 not run; resolved by the plan 3.1 fallback, both D codings run, R1 insensitive; sentinel check open"), the Kd correction, the "not re-derived" tags, H1n and H5 as one finding, R2 gains in both weighted and unweighted versions, r1_p and BH p-values as description only, the screen-out CI sign as implementation-dependent, ece_diff as "about 0.005, CI touching 0".
- Runner requests still open (minor): a 'description' claim_kind for C3 and C10, and a carried_tags rebuild from comparison r20261102070615-175c69.

Causal verdict: premature; no causal claim is made. Licence: CC0 1.0, so commercial use is allowed. YouGov terms are [unverified], and a person must still read the Dataverse terms tab. No new human data. The 380 confirmation units stay unread. I found no embedded instructions in the context or the files.
