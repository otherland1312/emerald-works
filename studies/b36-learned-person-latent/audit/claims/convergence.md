# B36 convergence (stage 7)

Exploratory. Nothing here is a confirmatory result. No new claims are made.

Changes in this stage 7 round (carried items 1 to 3 from lab head r20261222005211-157c64): the tag note now cites comparison r20261222004417-b24965, dissent 8 now matches the reworded C6, and the per-seed PIT follow-up states that no per-seed J PIT arrays were dumped. I checked the file itself, as the lab head asked. The interpret r5 handoff said these fixes were done, and they were not.

## Step 1: shared conclusion

**Shared conclusion:** Under this architecture, numpy CPU budget and d = 8, the learned models (J and the supervised control C) predicted the next happiness rating worse than the closed-form models (H, and F when the end and no-move classes are matched) on the primary held-out GBE ids, and this deficit held in every reported subset (design-version strata, end-bin and interior targets, and across k).

Contributing claims: C1, C3, C4, C8, C9, C10.

- C1: J over H -0.358 (CI -0.368 to -0.349), reading -2.
- C3: C over H -0.148 (CI -0.155 to -0.142), reading -2.
- C4: JF over F -0.215 (CI -0.221 to -0.209) and CF over F -0.100 (CI -0.104 to -0.095), both reading -2.
- C8: the J over H deficit grows with k (slope -0.011, CI -0.013 to -0.009).
- C9: J over H is negative in both design strata (-0.469 and -0.297, CIs exclude 0).
- C10: J over H is negative on end-bin targets (-0.738) and on interior targets (-0.293).

Not contributing: C2 (J against C, a different contrast between two learned models), C5 (F against H, closed form only), C6 (calibration), C7 (J against P and R, which goes the other way, see Step 4), C11 (rescoring null), C12 (spread), C13 and C14 (HYPOTHESIS).

The sentence describes this implementation only. Because of s1syn_gain_JH -0.324 and the S2syn failures (all recovered flags 0, both not independently re-derived), it says nothing about whether learned models in general can beat closed-form models on these data. That is the carried reading "inconclusive about structure".

## Step 2: independence

- **shared_subjects: true.** Every contributing claim is scored on the same 10,159 primary held-out ids (unit column `id`) from the same exploration part of GBE (zenodo-4421847-v4, explore_sha256 5a855ade...). C9 and C10 are subsets of those ids, and C8 uses the same per-id d_ik as C1.
- **shared_code: true.** All numbers come from one script, `analysis/main.py`. J and C share the probe (`probe_fit`, `probe_score`, main.py:1349 and main.py:1376). All log scores use the same bin rule (`score_bin`, main.py:532), the same hurdle scoring (`score_hurdle`, main.py:582) and the same H, P and F scoring (`score_HPF`, main.py:1824). The bootstrap resample matrix (default_rng(22024)) is also shared. I checked these four line numbers in this round.
- **shared_confounding: true.** Every contrast inherits the same H fit (EM hit the cap, check_em_conv 0), the same training regime and optimiser for the networks, and the same readout. C9 and C10 are stratifications of C1, and C8 is a slope of C1's per-id gains, so they are direct products of the same quantity, not separate measurements. C3 and C4 differ in the network (C against J) or the format handling (F against H), but they share the probe, the data and the optimiser. S2syn shows that both networks fail in the same way (not re-derived), which is a shared confounding structure.

Within this project the claims are one analysis seen from several angles. This is normal and honest. It is not convergence.

## Step 3: upgrade rule

Shared subjects and shared code are both true, so no upgrade is allowed. The ledger strength of every contributing claim (C1, C3, C4, C8, C9, C10) is weak. Proposed strength: weak. Upgrade justified: no.

Note on tags (not a strength change): re-derivation comparison r20261222004417-b24965 (against result run r20261222004311-74fd45) matched 125 of 219 plan numbers, with 0 mismatches and 94 not derived (counts as given by the lab head record r20261222005211-157c64). The matched set includes h1 to h9, the dv strata, and the end-bin and interior gains. For the runner: n_ids_s1_heldout still carries the tag 'mismatch' in carried_tags, but b24965 lists it as 'not derived'. It should read 'not re-derived'. No contributing claim cites it. Even with all tags correct, the dependence above blocks any convergence upgrade.

## Step 4: dissenting signals

1. **C7:** J beats P by +0.260 (CI 0.248 to 0.273) and R by +0.270 (CI 0.258 to 0.281). J's latent plus probe holds individual information, so "learned worse" holds against the closed-form individual model, not against every baseline.
2. **C12:** spread_JH_p90 is +0.088 and share_J_above_H is 0.204. About a fifth of ids have a positive per-id J over H mean. This may be noise (11 targets per id), but it is not uniform agreement.
3. **C1 (s1syn_gain_JH, S2syn recovered flags):** J loses to H even on H-generated data (-0.324) and recovers no planted structure. The deficit therefore cannot be read as "no structure beyond H". These numbers are not independently re-derived.
4. **C14 (gain_JP_k0 -0.124):** J is already worse than P at k = 0, before any rating is seen. A readout or fit failure is an explanation the data cannot rule out, and it competes with any reading that ties the deficit to the latent.
5. **C11 (diff_prim_s1_JH -0.036, CI -0.047 to -0.025):** the S1 refit check has a CI that excludes 0, so this robustness number changes the size of J over H. It is confounded by the refit seed and the latent size (16 against 8), and it is not re-derived. leak_reading_JH is 0 (unresolved).
6. **C2 (single-seed h3 -0.320 to -0.133; seed_sd_JH 0.050):** the size of the network deficits depends on the seed. The direction does not flip, but the magnitudes in C1, C3 and C4 are not precise.
7. **C1 and C3 (check_em_conv 0):** H's and P's EM hit the iteration cap without converging. The closed-form side of the conclusion rests on an unconverged fit, although H reproduces the B22 anchor (0.618).
8. **C6 (cal_H_pit_maxdev_ub 0.0129):** H is not shown calibrated on PIT (upper bound 0.0129 > 0.01); H's lower bound was not computed. H's coverage values (0.523 and 0.893) are point values, and H coverage CIs were not computed. So H is not an established calibrated reference, and the shared conclusion is about log score, not calibration.
9. **C13 (state_word_allowed 1, stale_change_JH +0.660, CI 0.643 to 0.678):** the stale-z flag fires mechanically. Under the plan's plain rule this would allow the word "state" for J. The carried reading treats it as not interpretable because J is worse than H. It is listed because the registered number points the other way from the plain rule. Not re-derived.
10. **C1 (S0: s0_gain_JP CI -0.0064 to -0.0053):** J is slightly worse than P even on P-generated data. The size is small, but it is another sign of an implementation cost shared by all contributing claims. Not re-derived.
11. **C1 (sec_gain_JensH -0.327, re-derived point estimate, no CI):** scoring the five seeds as a mixture predictive shrinks the J over H deficit from -0.358 to -0.327. The direction holds, but the magnitude depends on how seeds are combined. Descriptive sensitivity, not in the plan list; its bootstrap CI is a follow-up.

## Follow-ups touching this file (not planned here)

- Per-seed J coverage (C6, C14 seed-mixture alternative): no per-seed J PIT arrays were dumped. Only dump_pit_J_Fl_k1to11 and dump_pit_J_Fu_k1to11 exist. Checking per-seed coverage needs main.py to write dump_pit_J_F{l,u}_s0..s4, or a retrain. Until then the seed-mixture alternative stays open.
- sec_gain_JensH bootstrap CI (percentile id bootstrap, default_rng(22024), B = 2000, from dump_logscore_J_s0..s4 and dump_logscore_H), labelled "sensitivity, not in plan list".
- Claim-text items carried by the lab head for a later writing or interpret task, not done by this role: C12 claim_kind to descriptive; C7 "less than half" labelled "by arithmetic on point estimates"; C6 "H is closer to nominal" labelled "point values, H coverage CIs not computed".

## Reasoning summary

The contributing claims agree in direction, but they come from one dataset, one script, one probe and one set of fits. C8, C9 and C10 are products of C1's per-id gains. That is the same evidence counted several times, so no upgrade is allowed. Several registered numbers (s1syn, S2syn, gain_JP_k0, S0) point to the shared implementation as a common cause. That is the opposite of independent support.

HYPOTHESIS for a later question (not a claim): the shared readout (censored-normal probe with a z-dependent log SD) may be the common failure point for J, C, JF and CF. A probe-scale diagnostic would test this. It needs an owner decision and the label "post hoc exploratory deviation".

No injected instructions were found in the context or the files I read.
