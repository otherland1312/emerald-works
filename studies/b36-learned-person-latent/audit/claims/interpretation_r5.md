# B36 interpretation, round 5 (stage 6 REVISE fixes)

Exploratory. Nothing here is a confirmatory result.

**Result run.** All numbers are cited by name. They resolve to analysis run r20261222004311-74fd45. Blind re-derivation r20261222004417-b24965 compared against that run: 125 of 219 plan numbers matched, 0 mismatches, 94 "not derived".

**Tag set.** The primary h2_gain_JH, its CI, falsification_stat, h1 to h9, the p_adj values, the reading codes, cal_J_*, cal_H_*, fmt_gain_FH, the design-version strata, end-bin and interior gains, the S2 numbers, the spread numbers and sec_gain_JensH are re-derived. Numbers marked "(not re-derived)" need retraining or quantities that were not dumped: s1syn, S2syn, stale_*, null_gain_*, endmass_J/H/F, gap_*, p9_*, sel_d_*, the s1 numbers, and the seed-inclusive sens_seedincl_* intervals. n_ids_s1_heldout is "not derived" in the comparison (the carried tag still reads "mismatch"; the runner is asked to correct it). No claim cites it. Re-derivation checks the arithmetic on the dumped log scores, not the network fit.

**p values.** h4_p_adj, h5_p_adj and h9_p_adj are stored as 0.0 (t test underflow) and are quoted as "< 1e-300 (underflow)". result_notes.json (sha256 f81bb7bb757c9ca3...) is unconfirmed. Where the bootstrap-t fallback ran (h1, h2, h3, h6, h7), p sits at the floor 1/2001 = 0.0005.

**Reading codes** (plan section 4): 2 = CI above +0.02, 1 = CI above 0, 0 = CI inside plus or minus 0.02, -2 = CI below 0, -1 = inconclusive.

## Changes from round 4

- C5: "the largest predictable component found" is deleted. C5 now states the F over H gain plainly. The only comparison kept is labelled arithmetic: about 58 percent of H's gain over P (0.358 / 0.618).
- C15 is removed as a claim. sec_gain_JensH (-0.327, re-derived) is now a descriptive sensitivity line in C1's caveats, labelled "sensitivity, not in plan list", with no inferential wording. Its bootstrap CI is on the follow-up list.
- C2: s1syn_gain_JH (-0.324, not re-derived) now sits in the same sentence as h2, h3 and h4, with "re-derivation checks arithmetic, not the network fit".
- C6: H wording is now "H is not shown calibrated on PIT (upper bound 0.0129 > 0.01); H's lower bound was not computed".
- C6 and C14: the 5-seed mixture is named as a possible cause of J's over-coverage. Per-seed coverage from the dump_pit files is on the follow-up list.
- Convergence: the comparison that supports the tag set is r20261222004417-b24965, not r20261221151958-dc2382. The no-upgrade decision stands.

## 1. Descriptive

The main contrast came out opposite to the plan's prediction. On 10,159 primary held-out ids, J predicted the next happiness rating worse than H: h2_gain_JH -0.358 nats per rating (CI -0.368 to -0.349, reading -2, p_adj 0.0005 at the bootstrap-t floor). falsification_stat = -0.349 < 0, so H2 and the practical claim are falsified, and H2e is not supported. H reproduces the B22 anchor over P (0.618, CI 0.605 to 0.631). J beats P by 0.260 (CI 0.248 to 0.273).

Seed variance is large but does not flip the direction: single seeds run from -0.443 to -0.321, seed_sd_JH 0.050, seed-inclusive interval -0.402 to -0.313 (not re-derived). As a descriptive sensitivity number (not in the plan list), scoring the five seeds as a mixture predictive gives sec_gain_JensH -0.327. It has no CI yet.

Other contrasts on the same ids: J over C -0.210 (CI -0.218 to -0.202; seed-inclusive -0.271 to -0.148, not re-derived). C over H -0.148 (CI -0.155 to -0.142). JF over F -0.215 (CI -0.221 to -0.209) and CF over F -0.100 (CI -0.104 to -0.095). F over H +0.358 (CI 0.345 to 0.371). J over R +0.270 (CI 0.258 to 0.281). Slope of J over H on k -0.011 (CI -0.013 to -0.009), opposite to H6. At k = 0, J is 0.124 nats worse than P.

Calibration (H8) is rejected for J: 50 percent coverage 0.646 (CI 0.642 to 0.651), 90 percent coverage 0.924 (CI 0.921 to 0.927), PIT max-deviation lower bound 0.043 against 0.01. H reaches 0.523 and 0.893 coverage. H's PIT upper bound is 0.0129, above 0.01, so H is not shown calibrated on PIT; its lower bound was not computed.

Subsets: J over H is -0.469 in design versions 1 to 2 and -0.297 in versions 3 to 5 (z -16.4, BH p 4.4e-60); -0.738 on end-bin targets and -0.293 on interior targets. Per-id median -0.245, 10th percentile -0.914, 90th percentile +0.088; 20.4 percent of ids positive. End-bin mass 6.9 percent, no-move mass 21.8 percent.

Synthetic checks (not re-derived): on H-generated data, J loses to H by 0.324. On S2syn all recovered flags for J, C, JF and CF are 0, and every network loses by 0.09 to 0.16 nats. Deviation: the planted held-out oracle gaps were 0.0141 (0.70 delta) and 0.0248 (1.24 delta), against targets 0.02 and 0.04, although the calibration ids hit both targets. The recovery failure is not near that boundary.

## 2. Mechanistic

All HYPOTHESIS. Most parsimonious first.

1. **Shared implementation or readout failure.** J loses to H on H-generated data (s1syn -0.324), is worse than P at k = 0 (-0.124), and is slightly worse than P on P-generated data (S0 CI -0.0064 to -0.0053, not re-derived). C shares the encoder and probe and also loses to H.
2. **Readout scale misfit.** J's intervals are too wide. A single censored-normal probe may widen its SD to absorb the no-move spike and end mass, which costs log score on interior targets.
3. **Seed-mixture widening.** J's calibration uses the 5-seed mixture predictive. If seeds disagree in location (seed_sd_JH 0.050 on the score scale), the mixture is wider than each seed, which alone could inflate coverage. Per-seed coverage would separate this from mechanism 2.
4. **Format holds much of the predictable signal.** F gains +0.358 over H by modelling the end and no-move classes. Learned interiors still lose when the classes are matched, so format does not explain the whole deficit. The plan forbids a format reading of H5 because the S2syn JF gate is 0.
5. **Reliance on recent inputs.** Frozen after rating 6, J loses 0.918 against 0.258 for H (not re-derived). Alternative: z_6 used at later k is outside the probe's training distribution. The word "state" is not used for J.
6. **The JEPA objective adds nothing for 12 ratings.** Under this architecture and budget, the supervised objective beat JEPA; J-ssl was also worse than C (-0.248, not re-derived). Not generalisable to JEPA objectives, because both fail S2syn.

## 3. Integration

- The anchor ties H and P to B22. F over H and the end-mass gap match B22's finding that H under-predicts end mass (observed 0.069, H 0.031, the latter not re-derived).
- J over Q is about +0.29 by arithmetic on null_gain_JJperm +0.770 and null_gain_JpermQ -0.478 (not re-derived, no CI). The stop rule did not fire.
- Known confounders:
  - Response format and slider style: partly tested (H5, H9). Rounding style not estimable (n_ids_rnonint = 0).
  - Design version and cursor start: heterogeneity tested; confounded with cursor-start rule, cohort period and device mix.
  - Device: every per-device CI excludes 0 (Cochran Q 78.4, descriptive, not re-derived).
  - Duplicates and leakage: S2 rescoring changes J over H by +0.008 (CI -0.003 to +0.019). S1 refit is confounded by seed and d (16 against 8); leak_reading 0. Explore/confirm duplicate tally not computed.
  - Population shift: s1_P_shift -0.003 (CI -0.010 to 0.005, not re-derived).
  - H fit: EM hit the iteration cap (check_em_conv 0), but H reproduces the anchor.
- Convergence (re-pointed to comparison r20261222004417-b24965): the contributing claims share ids, code and confounding. No upgrade.

## 4. Computational follow-up

- sec_gain_JensH CI: 95 percent percentile id bootstrap (default_rng(22024), B = 2000) from dump_logscore_J_s0..s4 and dump_logscore_H (log of per-target mean of exp over seeds, minus H, per-id mean over k = 1 to 11). Label "sensitivity, not in plan list". If the CI upper end is below -0.02, the ensemble reading matches C1.
- Per-seed coverage: from dump_pit_J_Fl/Fu and dump_pit_uniform, compute 50 and 90 percent coverage per seed. If per-seed coverage is near nominal while the mixture over-covers, mixture widening explains C6; if each seed over-covers, the readout scale reading stands.
- Re-derive the seed-inclusive h2 and h3 intervals (sqrt(boot_var + seed_var)) and n_ids_s1_heldout (tolerance 0).
- Probe-rescale and S1syn capacity tests: outcome-informed, need an owner decision and the label "post hoc exploratory deviation". Not planned here.
- Per-stratum no-move and end-bin shares by design version.

## 5. Verification route

1. Locked confirmation part of the same GBE deposit (18,681 ids): freeze J, C, H and F, score once, test h2 to h5 and calibration with the same rules.
2. Independent open dataset with momentary happiness and known outcomes (charter Study 1b candidates), after a clean register row.
3. New data from participants: out of scope, D-018.

A second implementation checks reproducibility, not the hypothesis.

## Claims

C1 to C14 in the structured output. No embedded instructions were found in the context or the files.
