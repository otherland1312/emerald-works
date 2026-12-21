# labC-c39, stage 6: interpretation into claims (revision 1)

Result run r20261114102857-8c62c2 (analysis/main.py). Re-derivation r20261114104105-544c3e (reviews/1027/rederive.py): 216 of 229 matched, all_pass = false. The earlier re-derivation r20261114102902 (script 1004) matched the replicate and floor numbers against the same result run.

Analyst model: Claude (Opus 5.5). An Anthropic model (claude-sonnet-4) is in the data. All three vendors (anthropic, google, openai) are reported on every line, and no vendor is ranked.

## Revision record (after critic r20261114104454-b9cd98 and lab head r20261114104616-1ca675)

Text fixes only. No new analysis was run, and main.py and the results are unchanged.

- Major 1: the ag and go variant differences are no longer called "beyond" or "entirely outside" ±0.405. Their 90% CIs (0.238 to 0.858, -0.965 to -0.355) have inner bounds inside the bound. Correct reading: the difference is non-zero, so H3 equivalence fails, but the data do not show a difference larger than ±0.405. The stage 5 carried condition that said "entirely outside the bound" was wrong, and this reading replaces it.
- Major 2: the wording "google reverses" and "higher in vr" is removed. The per-variant google lines are inconclusive after F3 (p_adj 0.108 to 0.175). The google va logging or harness alternative is now in the claim text.
- Major 3: the old C2 (per-variant ao lines, filed as null) is **withdrawn as a separate claim and folded into C1's caveats**. The claims are **renumbered**: old C3 is now C2, old C4 is C3, old C5 is C4, old C6 is C5. The per-variant 95% CIs are no longer judged against ±0.405.
- Minor: C1 has a caveat on the 2 problems whose d_p rests on one variant. C4 (old C5) uses the side-by-side H1 status and floor label wording. C5 (old C6) says "within x/÷1.5 (variant-averaged)" instead of "near-equal".

## Standing labels

- Every cross-vendor line is an **assistant-message count, harness artefacts not excluded**.
- Every pooled line is **averaged over two prompt protocols, variants not shown to agree**.
- **In-sample, no holdout (D-040).** All 24 problems are exploration. Nothing here is confirmed or replicated.
- Data: AutumnBench Experiments, Zenodo 10.5281/zenodo.17728515 v3, CC BY 4.0, commercial use allowed with attribution.

## Not tested (raw store members not mounted)

raw_members_mounted = 0. These are **not tested (raw store members not mounted)**: H4, artefact_flag, R7 (HTTP lines), R8 (actions.json), censoring, H2, all score gaps and the leave-one-type-out labels, and Gate T. The wording is **"Gate T not tested"**. It does not mean "no billed tokens". Under decision 144 option (c), C39 is **not a partial answer to OQ-C2**. OQ-C2 Track 1 waits for the experiment pack. OQ-C1 is not touched.

One trajectory has usage-like text in its message content (n_gate_t_content_usage_trajectories = 1). This is a **content text match, not billed tokens**. It is not part of any cost line.

## 1. Descriptive

- 24 problems, 8 environments x 3 types (MFP, planning, CD), 142 non-empty trajectories. 2 trajectories are empty (google va, openai vr). None are near-zero (1 to 2 rows).
- Median assistant messages per trajectory: anthropic 33 (va) and 27.5 (vr), google 30 and 34, openai 37 and 32.
- **H1 (anthropic/openai, variant-averaged):** log ratio -0.0905 (ratio 0.913). 95% CI -0.342 to 0.161, 90% CI -0.292 to 0.111. t test on 8 environment clusters, p 0.42, BH p_adj 0.96. Sign-flip null p 0.4375. falsification_stat 0.292 < 0.405, so **H1 is falsified under TOST ±0.405, on the variant-averaged number only**. The plan predicted a difference. The observed result is that assistant-message counts anthropic/openai fall within x/÷1.5 (variant-averaged), harness artefacts not excluded.
  - Beside H1, **R6**: rob_chars_log_ratio_ao = 1.906 (about 6.7x the visible assistant characters for anthropic over openai). Label: **visible text proxy, reasoning exposure differs by vendor, not cost**.
  - Beside H1, **R2**: rob_log1p_ao = -0.008. 2 empty trajectories (google va, openai vr); treating them as 0 moves the point to about 0. For 2 problems, d_p rests on one prompt variant only, which is why R2 moves the point. Both points lie inside ±0.405.
  - Spread: per-problem d_p median -0.126 (IQR -0.382 to -0.026). 21% of problems have d_p > 0.
- **Per variant (lead, plan 3.4):** ao va -0.126 (95% CI -0.500 to 0.247, F3 p_adj 0.54), ao vr -0.035 (95% CI -0.381 to 0.311, F3 p_adj 0.82). Neither 95% CI excludes 0, and no per-variant TOST was planned, so both per-variant ao lines are **inconclusive**.
- **Pooled ag and go:** ag -0.051 (95% CI -0.309 to 0.207), go -0.007 (-0.306 to 0.292). Both carry the label "averaged over two prompt protocols, variants not shown to agree".
- **Variant agreement (H3, null, 90% CI against ±0.405):**
  - ao: variant difference -0.091, 90% CI -0.494 to 0.312. It crosses the bound, so H3 does not hold for ao and is **inconclusive**.
  - ag: +0.548, 90% CI 0.238 to 0.858 (95% CI 0.161 to 0.935). go: -0.660, 90% CI -0.965 to -0.355 (95% CI -1.041 to -0.280). The difference is **non-zero** for both, so H3 equivalence fails. The inner CI bounds lie inside ±0.405, so **the data do not show a difference larger than ±0.405 (x/÷1.5)**.
  - Variant heterogeneity p: ag 0.012, go 0.0046. F4 BH adjusted: 0.037 and 0.027 (not re-derived).
  - The per-variant google lines are **inconclusive after F3** (ag va, ag vr, go va, go vr p_adj 0.108 to 0.175). No direction is read from them.
- **Per type (F2, exploratory candidates), H1 status and floor label side by side:**
  - ao MFP -0.109 (exact Walsh CI -0.311 to -0.029, Wilcoxon fallback). H1 status: 95% CI excludes 0, p_adj 0.035. Floor label: point magnitude 0.109 against a floor half-width of 0.165 (noise_floor_hw_type, tagged), so the point lies inside the floor.
  - ag CD +0.359 (95% CI 0.141 to 0.578, t). H1 status: 95% CI excludes 0, p_adj 0.035. Floor label: point 0.359 against a floor half-width of 0.165 (noise_floor_hw_type, tagged), with a CI lower bound of 0.141.
  - noise_floor_hw_type is a tagged number: run 1027 wrote not estimable because no prompt file was mounted; r20261114102902 matched it.
  - Type heterogeneity is not significant for ao (p 0.61, Friedman fallback, F4 p_adj 0.68) or ag (p 0.093, Friedman fallback because the sphericity proxy was 10.4 > 4; F4 p_adj 0.14). Go type heterogeneity p 0.021 (F4 p_adj 0.042), but no go per-type line passes F2. No type-specific explanation is offered.
- **Robustness of ao:** R1 MixedLM -0.080 (Wald CI -0.310 to 0.150). R5 problem units: CI -0.293 to 0.112. R10 without non-turn rows -0.078. R4 is unchanged (-0.0905), because censoring cannot be checked and no cap pile-up was found.
- **R10 harness note:** non-turn rows per cell are anthropic va 2, vr 0; google va 2, vr 5; openai va 30, vr 1. The non-turn rows sit mostly in openai va.
- **R3:** the google va truncation flag (n_truncated_cells = 1) rests on server-log part counts from the survey, not on message rows. Google va has 23 non-empty trajectories with median 30 rows. R3 equals h1_ag_vr and h1_go_vr by construction.

## Bookkeeping carried from stage 5

- **h1_friedman_p:** 0.0787 is labelled "common variants (lab head rule, set after re-derivation)". 0.1146 is labelled "own variants (plan text reading)". Neither crosses 0.05. No claim rests on either.
- **h1_omnibus_perm_p:** 0.697 under the cell rule "complete problem x variant cells only, 46 of 48". This is how the plan's ambiguity was resolved. Under the reading that keeps NaN slots inside the permutation, the value is 0.779. Null-model p only, no claim.
- **mfp_hash_ok = 1:** the source is the dataset docs hash record (sha256 89d90a48 for both new_system_prompt_mfp.txt and new_system_prompt_refined_mfp.txt) plus the structural variant-name mapping (va = new_system_prompt). mfp_hash_from_file = 0, so the va identification is structural. The replicate and floor numbers are matched by re-derivation r20261114102902.
- **Deviation:** a third variant, prompt_with_tutorial (7,566 rows, MFP hash da488278, "Unlimited steps" protocol), was found and not analysed. It limits how far any result holds across prompts. It is not added post hoc.
- Open stage 3 bookkeeping, for the runner: the H1 equivalence_bound field should read "±0.405 (ln 1.5), 90% CI, TOST falsification only". Where the floor is missing, the floor label reads "run-to-run floor not estimable", side by side with the H1 status.

## 2. Mechanistic

Causal verdict: **premature for any effort reading.**

1. **Most parsimonious: harness or protocol turn structure.** Under new_system_prompt ("Only one action is allowed per step"), each assistant message may correspond to one environment action. Then message count tracks the number of actions the task needs, not how much a model reasons or how many tokens it uses [hypothesis]. R6 (about 6.7x visible text while message counts are within x/÷1.5) fits this: messages differ greatly in size. H4 and artefact_flag would test it, and both are not tested.
2. **Alternative: comparable exploration policies.** The models may take comparable numbers of decision turns on these interactive tasks. This is not separable from (1) without action counts.
3. **Variant difference in the pairs that involve google.** Possible readings: (a) prompt sensitivity of the google model to the refined prompt [hypothesis]; (b) a logging or harness difference in google va. The survey flagged google va from low server-log part counts, which fits this reading, but the message rows look normal; (c) noise across 8 clusters. The per-variant google lines are inconclusive, and the data here cannot tell these readings apart.
4. **R6 size gap.** Hidden reasoning in the openai model versus visible text in the anthropic model, or verbosity differences [unverified background]. Not cost evidence in either case.

## 3. Integration

- H1 falsified (variant-averaged) agrees with R1, R5 and R10, which all keep the ao point near -0.08 to -0.09 with intervals inside about ±0.34. R2 shows the point depends on the 2 empty trajectories, but it stays inside the bound.
- The per-variant ao lines do not contradict the pooled line, but each alone is inconclusive. The variant-averaged falsification is the only H1 decision.
- The ao MFP candidate (-0.109) has the same sign as the pooled point and lies inside the type floor. Type heterogeneity for ao is not significant (p 0.61).
- The ag CD candidate sits next to a non-zero ag variant difference. A per-type line averaged over variants may carry the variant difference.
- **Charter confounders.**
  - Vendor conflict of interest: the analyst is Claude, and claude-sonnet-4 is in the data. All vendors are reported and none is ranked.
  - Memorisation: no published leaderboard number enters these message counts. The score gaps were not tested.
  - Harness or protocol: live, not tested.
  - Prompt variant: tested by H3. Equivalence fails for ag and go and is inconclusive for ao.
  - Truncation or logging differences by vendor: partly checked (R3, R10). Censoring cannot be checked.
  - Model version: one model per vendor. Results do not generalise beyond these three models.

## 4. Computational follow-up

- With route (ii) access to the raw store members (results.csv, run server logs, actions.json): run H4 (q_p = ln(A/S) ao in va, 90% CI within ±0.405) and artefact_flag as frozen. If H4 holds and actions per message is about 1 for both vendors, message count is an action count: reading (1). If q_p is clear of 0, message counts and action counts diverge by vendor.
- Same access: Gate T scan and line assignment rule. Pass leads to the token and price branch. Fail leaves OQ-C2 waiting for the experiment pack.
- Google va cell: with the server logs, compare action_took counts per google va trajectory to message rows. Very low action counts at normal message counts support a logging artefact; matching counts support a prompt reading.
- prompt_with_tutorial: only as a new pre-registered card (a fixed third-variant agreement test against ±0.405). Not post hoc here.

## 5. Verification route

- Locked confirmation part of the same dataset: **none** (no holdout, D-040).
- Independent open dataset: none with a clean register row is known. A second AutumnBench-style deposit with per-turn logs for the same vendors would be the route, and it needs a register check first.
- Forecast event: none applies.
- Raw store members of the same deposit test the harness alternative, but they are in-sample, not confirmation.
- New data from people: not needed, out of scope (D-018). New agent runs would be new data, outside Track 1.

## Claims

C1 to C5, in the structured output. Old C2 is withdrawn and folded into C1's caveats; the rest are renumbered (see revision record). All are in-sample and exploratory and proposed as weak, because the re-derivation did not pass overall, the harness alternative is untested, and the variants disagree.
