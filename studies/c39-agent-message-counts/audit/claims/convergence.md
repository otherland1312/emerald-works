# Convergence, labC-c39 (stage 7)

Exploratory. In-sample, no holdout (D-040). Nothing here is confirmatory. Analyst model: Claude. claude-sonnet-4 is in the data, and all three vendors (anthropic, google, openai) are reported in the claims.

## Step 1: shared conclusion

Shared conclusion: In records.tsv, the anthropic/openai assistant-message count log ratio is small. Pooled and variant-averaged it is -0.091, within x/÷1.5 by TOST (C1). On the 8 MFP problems it is -0.109, a point inside the run-to-run type floor half-width of 0.165 (C3). This is an assistant-message count with harness artefacts not excluded. It says nothing about effort, spend or cost.

Contributing claims: C1, C3.

Not contributing:
- C2 (variant differences for ag and go) and C4 (ag on CD) are about other vendor pairs and other sub-questions. They do not support this sentence.
- C5 is HYPOTHESIS. It is untested and does not count as support.

## Step 2: independence

- shared_subjects: true. Both claims use dataset autumnbench-experiments (zenodo-17728515-v3), records.tsv, unit column `problem`, and the same exploration part (all 24 units, explore_sha256 d02b638f...). The 8 MFP problems in C3 are a subset of the 24 problems (8 environment clusters) behind C1. The trajectories are the same ones.
- shared_code: true. Both come from analysis/main.py, result run r20261114102857-8c62c2. The key step is the same per-problem d_p (ln S anthropic minus ln S openai, averaged over variants), from the same assistant_rows count.
- shared_confounding: true. Both use the same harness and prompt protocols (va and vr, averaged), the same one model per vendor, and the same environment grouping. The harness or turn-structure alternative (H4, artefact_flag, R7, R8 not tested, raw store members not mounted) applies to both in the same way.
- Motivation: C3 is a per-type breakdown (family F2) of the same contrast as C1 (family F1). It was planned together with C1 and does not answer a separate question with separate data.

## Step 3: upgrade rule

The two claims share subjects and code, so no upgrade is allowed. Both have ledger strength weak, so the proposed strength is weak. C3 is a subset of C1, so their agreement is the same evidence counted twice, not convergence.

## Step 4: dissenting signals

- C1: the pooled 90% CI (-0.292 to 0.111) and 95% CI (-0.342 to 0.161) include 0, while C3's MFP interval (-0.311 to -0.029) excludes 0. The two claims agree that the ratio is small, not on its direction.
- C1: the per-variant ao lines are inconclusive: va -0.126 (95% CI -0.500 to 0.247) and vr -0.035 (95% CI -0.381 to 0.311). Both CIs reach past ±0.405. The x/÷1.5 result holds only on the variant-averaged number.
- C1: H3 for ao is inconclusive. h3_ao_var_diff 90% CI is -0.494 to 0.312, which crosses -0.405, so the pooling over variants is not supported for ao.
- C1: R2 rob_log1p_ao = -0.008 moves the point to about 0 once 2 empty trajectories (google va, openai vr) are kept as 0. The point depends on how empty trajectories are handled.
- C1: R6 rob_chars_log_ratio_ao = 1.906 (about 6.7x visible text, anthropic over openai) runs strongly the other way on a different measure. Small message-count ratios do not mean small text or token ratios. R6 is a visible text proxy, not cost.
- C1: the re-derivation mismatches h1_friedman_p (0.0787 under the common-variant rule vs 0.1146 under own variants) and h1_omnibus_perm_p (0.697 on 46 complete cells vs 0.779 with NaN slots). No claim rests on them. Re-derivation all_pass is false overall.
- C1: n_nonturn_openai_va = 30, against 0 to 5 in every other cell. This vendor-specific harness signal hits the ao contrast. R10 moves ao only to -0.078.
- C3: noise_floor_hw_type (0.165) is a tagged number. It was not re-derived by reviews/1027/rederive.py (not estimable there) and was matched by r20261114102902. The floor label in C3 rests on it.
- C3: the other ao per-type lines do not show a small ratio. Planning is -0.051 with 95% CI -0.554 to 0.452, and CD is -0.150 with 95% CI -0.499 to 0.577. Both cross ±0.405 on the high side, so "small" is shown for MFP only. h1_ao_het_type_p = 0.61 (Friedman fallback) does not separate the types either.
- C2: H3 equivalence fails for ag and go. These two differences are linked by construction (e_ao is about e_ag + e_go), so they are one google-specific shift between variants. They show that pooled lines average protocols that are not shown to agree, which weakens any pooled reading, including C1's.
- C4: the ag CD log ratio of +0.359 (95% CI 0.141 to 0.578) shows that some vendor-pair and type cells are not small. It is a different pair, so it is not a contradiction, but the "small" result does not generalise across pairs.
- C5: the harness turn-structure reading is untested (H4, artefact_flag, R7 and R8 not tested, raw store members not mounted). If it holds, the small ratio in C1 and C3 would reflect protocol, not model behaviour. Censoring is not checkable. Gate T was not tested, so C39 is not a partial answer to OQ-C2.

## Reasoning

C1 and C3 both report a small anthropic/openai assistant-message log ratio, about -0.1. C3 is the MFP subset of C1's subjects, and both come from the same script, the same d_p step and the same harness. So shared_subjects, shared_code and shared_confounding are all true, and no upgrade is possible. The proposed strength stays weak, the lowest ledger strength of the two.

The dissent is substantial. The variant-level, per-type and robustness numbers listed above qualify the pooled reading, and the strongest alternative (harness turn structure) stays live. I checked all five claims and the registered numbers behind C1 and C3. Not all agree.

HYPOTHESIS for a later question [unverified]: per-type ao ratios might be smaller where the protocol fixes one action per step (MFP replicates) than in planning or CD. No claim states this, and testing it needs the raw store members (route ii).

Causal verdict: premature for any effort reading. No instruction-like text was found in the context or the files.
