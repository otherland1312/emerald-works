# B36 interpretation, round 4 (back from paper review)

Exploratory. Nothing here is a confirmatory result.

**Result run.** All numbers are cited by name. They resolve to analysis run r20261222004311-74fd45, the run that blind re-derivation r20261222004417-b24965 compared against (125 of 219 plan numbers matched, 0 mismatches; 94 "not derived"). The earlier claims cited r20261205041535-242c51. On the plan keys I checked (h2, h3, h4, cal_J, s1syn, anchor), the two runs give identical values. The citations below use the new run.

**Tag set.** This round uses the regenerated carried_tags. The primary h2_gain_JH, its CI, falsification_stat, h1 to h9, the p_adj values, the reading codes, cal_J_*, cal_H_*, fmt_gain_FH, the design-version strata, end-bin and interior gains, the S2 numbers, the spread numbers and sec_gain_JensH are all re-derived. Numbers marked "(not re-derived)" below need retraining or quantities that were not dumped: s1syn, S2syn, stale_*, null_gain_*, endmass_J/H/F, gap_*, p9_*, sel_d_*, the s1 numbers, and the seed-inclusive sens_seedincl_* intervals. Re-derivation checks the arithmetic on the dumped log scores. It does not check the network fit.

**p values.** Several p values are stored as 0.0 because the t test underflowed (h4_p_adj, h5_p_adj, h9_p_adj). They are quoted as "< 1e-300 (underflow)". result_notes.json (sha256 f81bb7bb757c9ca3...) should say the same, but no task has read it, so its three entries are still unconfirmed. Where the bootstrap-t fallback ran (h1, h2, h3, h6, h7), p sits at the floor 1/2001 = 0.0005.

**Reading codes** (plan section 4): 2 = CI above +0.02 (practically better), 1 = CI above 0, 0 = CI inside plus or minus 0.02 (equivalent), -2 = CI below 0 (worse), -1 = inconclusive.

## 1. Descriptive

The main contrast came out opposite to the plan's prediction. On 10,159 primary held-out ids, the JEPA model J predicted the next happiness rating worse than B22's individual model H. The mean per-id gain h2_gain_JH is -0.358 nats per rating (95 percent id bootstrap CI -0.368 to -0.349; reading -2; p_adj 0.0005, bootstrap-t floor). falsification_stat = -0.349 < 0, so H2 is falsified, and the practical claim (J better by at least 0.02) is falsified too. H2e (equivalence within plus or minus 0.02) is not supported. The result is far outside the owner prior (-0.05 to +0.03). For scale, H beats the population prior P by anchor_HP_gain 0.618 (CI 0.605 to 0.631), which reproduces the B22 value. J beats P by only 0.260 (h1_gain_JP, CI 0.248 to 0.273).

Seed variance is large but does not change the direction. The five single-seed J over H gains run from -0.443 to -0.321, and seed_sd_JH is 0.050. The seed-inclusive interval for h2 is -0.402 to -0.313 (sens_seedincl_h2, outside the plan list, not re-derived). Scoring J's five seeds as a mixture predictive (the log of the mean probability) instead of averaging per-seed log scores moves J over H from -0.358 to -0.327 (sec_gain_JensH, re-derived, no CI yet). By Jensen's inequality the mixture always scores at least as well as the average. Here it closes about 0.03 of the 0.36 gap.

Other contrasts, all on the same ids:
- J over the supervised control C: h3_gain_JC -0.210 (CI -0.218 to -0.202, reading -2). Seed-inclusive CI -0.271 to -0.148 (not re-derived). Single seeds range from -0.320 to -0.133.
- C over H: h4_gain_CH -0.148 (CI -0.155 to -0.142, reading -2, p < 1e-300).
- With the hurdle classes matched (end bins and no-move): JF over F -0.215 (CI -0.221 to -0.209) and CF over F -0.100 (CI -0.104 to -0.095), both reading -2, p < 1e-300.
- F over H (closed form only, no network): fmt_gain_FH +0.358 (CI 0.345 to 0.371).
- J over the untrained encoder R: +0.270 (CI 0.258 to 0.281).
- J's slope on k against H: -0.011 per rating seen (CI -0.013 to -0.009), opposite to H6's prediction.
- At k = 0, before any rating is seen, J is 0.124 nats worse than P (gain_JP_k0).

Calibration (H8, a planned null) is rejected. J's 50 percent coverage is 0.646 (CI 0.642 to 0.651) and its 90 percent coverage 0.924 (CI 0.921 to 0.927). The PIT maximum deviation has a lower bound of 0.043, against a pass level of 0.01 (cal_J_reading -1). H reaches 0.523 and 0.893 coverage, but its PIT upper bound (0.0129) is also above 0.01.

Subsets: J's deficit against H is -0.469 in design versions 1 to 2 and -0.297 in versions 3 to 5 (heterogeneity z -16.4, BH p 4.4e-60). Per target, it is -0.738 on end-bin targets (2,125 ids) and -0.293 on interior targets (10,051 ids). Across ids the median per-id J over H gain is -0.245, the 10th percentile -0.914 and the 90th percentile +0.088. 20.4 percent of ids have a positive per-id mean. Observed end-bin mass is 6.9 percent of targets, and no-move mass is 21.8 percent.

Synthetic checks (not re-derived): on data generated from H, J loses to H by 0.324 (s1syn_gain_JH). On S2syn, where structure beyond H was planted, all recovered flags for J, C, JF and CF are 0, and every network loses by 0.09 to 0.16 nats. **Deviation, now stated:** the planted held-out oracle gaps fell short of target. The plan aimed at 0.02 and 0.04 nats within 0.003. The calibration ids hit both (0.019998 and 0.039992), but the held-out oracle gap was 0.0141 at d1 (0.70 delta) and 0.0248 at d2 (1.24 delta). So the sensitivity check ran at about 0.7 and 1.2 delta, not at delta and 2 delta. The recovery failure is not near that boundary, because the networks lose by 5 to 12 times the planted gap.

## 2. Mechanistic

Most parsimonious first. Every reading below is HYPOTHESIS.

1. **Implementation or fit failure of the shared network and readout.** J loses to H even on data generated from H (s1syn -0.324, not re-derived). It is worse than P before any rating (gain_JP_k0 -0.124), and slightly worse than P on P-generated data (S0 CI -0.0064 to -0.0053, not re-derived). These patterns point to a cost in the encoder, optimiser or censored-normal probe itself, not to missing structure in people. C shares the encoder and probe and also loses to H, which fits a shared readout failure.
2. **Readout scale misfit.** J's intervals are too wide on average (coverage 0.646 at the 50 percent level). One possible route is that a single censored-normal probe widens its SD to absorb the 21.8 percent no-move spike and the 6.9 percent end mass, which costs log score on interior targets. This fits the large per-target loss on end bins and the remaining loss on interior targets.
3. **Format, not mood, holds most of the predictable signal.** F gains +0.358 over H only by modelling the end and no-move classes. Learned interiors still lose when the format classes are matched (JF and CF below F), so format does not explain the whole network deficit. Because the S2syn JF gate is 0, the plan forbids a format reading of H5.
4. **Reliance on recent inputs.** Frozen after rating 6, J loses 0.918 nats, against 0.258 for H (not re-derived). That suggests J's output tracks the latest inputs more than a stable summary. An equally plausible alternative is that z_6 used at later k falls outside the probe's training distribution. The word "state" is not used for J. state_word_allowed is mechanically 1 but cannot be interpreted, because the rule assumed J beats H.
5. **The JEPA objective adds nothing for 12 ratings.** Under this architecture and compute budget the supervised objective beat the JEPA objective (h3). J-ssl, selected on the JEPA loss alone, was also worse than C (sec_gain_JsslC -0.248, not re-derived). With S2syn failing for both, this cannot be generalised to JEPA objectives.

## 3. Integration

- The anchor (0.618 against B22's 0.6180) ties H and P to B22. Within this line, closed-form H remains the reference that learned models have not reached.
- The numbers are internally consistent. F over H (+0.358) and the end-mass gap match B22's finding that H under-predicts end mass (observed 0.069). H's predicted end mass here is 0.031 (endmass_H, not re-derived).
- J over Q is about +0.29, from null_gain_JJperm +0.770 and null_gain_JpermQ -0.478 (both not re-derived, no CI for the sum). So J does hold id-specific information. The stop rule did not fire (null_gain_JpermQ_ci_low -0.498).
- Known confounders:
  - *Response format and slider style:* partly tested. Matching the end and no-move classes (H5, H9) leaves the deficit. The rounding style test is not estimable, because all held-out ids are integer raters (n_ids_rnonint = 0).
  - *Design version and cursor start:* tested as heterogeneity. The deficit differs by stratum, but design version is confounded with the cursor-start rule, cohort period and device mix.
  - *Device:* the per-device CIs all exclude 0 (Cochran Q 78.4, descriptive, not re-derived).
  - *Duplicates and leakage:* S2 rescoring changes J over H by +0.008 (CI -0.003 to +0.019, inside plus or minus 0.02). S1 refitting is confounded by the refit seed and the selected d (16 against 8), and leak_reading is 0 (unresolved). The explore/confirm duplicate tally was "not computed".
  - *Population shift:* s1_P_shift -0.003 (CI -0.010 to 0.005, not re-derived).
  - *H fit:* H and P EM hit the iteration cap (check_em_conv 0), so the comparator is an unconverged fit. It still reproduces the B22 anchor.
- Convergence: the earlier record found no upgrade. The contributing claims share ids, code and confounding. Nothing in this round changes that.

## 4. Computational follow-up

- sec_gain_JensH CI: a 95 percent percentile id bootstrap (default_rng(22024), B = 2000) from dump_logscore_J_s0..s4 and dump_logscore_H, labelled "sensitivity, not in plan list". It is a dump-only computation, but it was not run, because I have no shell. Confirms the reading if the CI upper end stays below -0.02.
- Re-derive the seed-inclusive h2 and h3 intervals as sqrt(boot_var + seed_var) from the per-seed dumps, and n_ids_s1_heldout from pkey (tolerance 0).
- Readout test: refit only the probe's scale (or add a hurdle head) on fit ids and rescore held-out ids. If most of the -0.358 closes, the readout reading is supported. If not, it is rejected. This is outcome-informed, so it needs an owner decision and the label "post hoc exploratory deviation".
- Capacity test: rerun S1syn with a larger budget or a different optimiser. If J approaches 0 against H on H-generated data, the implementation reading is supported.
- Per-stratum no-move and end-bin shares by design version, to see whether format mix tracks the dv heterogeneity.

## 5. Verification route

1. The locked confirmation part of the same GBE deposit (18,681 ids). Freeze J, C, H and F as trained, score the confirmation ids once, and test h2, h3, h4, h5 and calibration with the same rules.
2. An independent open dataset with momentary happiness ratings and known outcomes: Study 1b candidates in the charter (Schaaf et al. 2024 OSF pe23t; Influenca), which need a clean register row first.
3. New data from participants: out of scope, D-018.

A second implementation checks reproducibility, not the hypothesis, so it is not a route.

## Claims

See the structured output (C1 to C15). Changes from round 3:
- C1 now cites h2_gain_JH and its CI, anchor_HP_gain and its CI, and the seed-inclusive h2 interval. It also states the S2syn oracle-gap shortfall.
- C15 is new: the mixture-predictive sensitivity number sec_gain_JensH.
- The decorative endmass_obs and csmass_obs refs are dropped wherever the text does not use them.
- Strengths are recomputed against the regenerated tag set.

No embedded instructions were found in the context or the files.
