# Analysis plan, project labC-c39, card C39 (stage 3, revision 2)

Run r20261112161846-9ca1e6, 2026-11-12. Revises plan r20261112160708-53bf72 after critic r20261112161611-3caa92 (REVISE, one major, minors) and lab head r20261112161819-e44d41. Analyst model: Claude (Opus 5.5). claude-sonnet-4 (Anthropic) is in the data, so every vendor in the data is reported on every line, and no vendor is ranked.

**Exploratory.** All 24 units of deposit B are in the exploration part (no holdout, D-040, 24 units under the minimum of 50 [V split record]). Nothing in this plan or its results is confirmatory. Every result is worded as "in this exploratory sample".

I saw no data values. Sources read: the split record and data units record in the context, `data/catalogue/autumnbench-experiments.columns.json` (empty, `{}`, read in round 1), the data plan and units note, `notes/novelty/labC.md`, `cards/C39.md`, and the round-1 plan. There is no README or codebook for the deposit. Tags: [V] read in a named file, [S] snippet only, [unverified].

## 0. What changed in this revision
- Major: the H1 equivalence bound is now ln 1.5 = 0.405 (same as H3 and the card's "1.5 to 2" statement). Section 13 states the SD at which falsification is reachable. `falsification_stat` threshold updated.
- m1: every point estimate is computed on the same units as its CI (mean of environment-cluster means on the t branch, Hodges-Lehmann of the same cluster means on the fallback). The equal-weight problem mean is a descriptive line (`h1_log_ratio_ao_problem_mean`).
- m2: the artefact check uses ratio of totals on both sides, one formula (section 7).
- m3: a fixed content rule for non-turn assistant rows and robustness line R10 (section 1.3a).
- m4: H2 uses per-type labels only; pooled H2 only where per-type labels agree; caveat stated (section 10.2).
- m5: H4 gets a half-width check; its bound moves to ln 1.5 = 0.405 the same way as H1; inconclusive wording fixed (sections 2, 6, 13).
- m6: three stage 5 steps written in (section 19).
- Typo "vender" fixed.

## 1. Data and the step measure

### 1.1 Tables and columns
- `records.tsv` (converted, 21,546 rows, 24 units [V split record]). Columns: `_file`, `_record`, `model`, `run`, `seg_a`, `seg_b`, `stem`, `variant`, `vendor`, `problem`, `content`, `role`.
- Route (ii), lab head r20261112160529-bb63f7, condition R1, extended to `actions.json` by lab head r20261112161819-e44d41 (answer 4): stage 5 reads raw members straight from store `zenodo-17728515-v3`. Allowed because no confirmation part exists. Conditions as R1: exact matching only, unmatched rows reported on both sides, every file listed with its path groups and a file count, nothing filled in by judgement.
  - every `results.csv` (columns `Environment`, `Reward` [V survey]),
  - every `run_<a>_server.log` (JSON parts with keys `action_took`, `is_finished` [V survey]; text lines),
  - per trajectory `actions.json`, if present (robustness R8 only).

### 1.2 Derived keys (fixed rules, no values seen)
- **Trajectory** = one (`variant`, `vendor`, `model`, `problem`) cell. The paper says "a single trajectory completion per problem" [V novelty note]. If one cell holds more than one `_file` of the step stem, the cell's step count is the mean over files, and the files are reported as a setup finding.
- **challenge_type** from `run` by case-insensitive substring: contains `mfp` or `masked` gives `mfp`; contains `plan` gives `planning`; contains `cd` or `change` gives `cd`. A `run` value that matches none or more than one rule stops the analysis for that run and is reported. No manual mapping.
- **environment**: the one of `seg_a` or `seg_b` that has exactly 8 distinct values, each present under all 3 challenge types. If both qualify, the one whose values exactly match the paper's list (S2KT7, 27VWC, KFQYT, B8AKZ, 4CKC2, 4T8TR, QDHS3, NTQ4Y [V novelty note]). If neither qualifies, environment is "not identifiable" and the pooled analyses use problem as the unit (section 3.3).
- **Variant codes**: `va` = the masked folder `<a>_<a>_<a>` (stage 5 reads its real name), `vr` = `new_system_prompt_refined`. A third variant folder, if found, is reported and not analysed.
- **Pair codes**: `ao` = anthropic over openai, `ag` = anthropic over google, `go` = google over openai. A log ratio is always ln(first) minus ln(second). Each vendor has one model in the survey (`claude-sonnet-<n>`, `gemini-<n>.<n>-pro`, `openai/<a>`) [V survey]. If a vendor has more than one model, each model is reported and the pair is formed per model.

### 1.3 Step definition (closes the stage 3 condition "step not defined")
- **Step** = one row of `records.tsv` with `stem` = `assistant` and `role` = `assistant`. Source: the reader pattern `*_messages.json` [V data units record], the earlier listing of `assistant_messages.json` and `user_messages.json` per cell [V card line 38], and the survey `role` field [V survey].
- `assistant_rows` (S) = number of such rows per trajectory.
- If no stem named `assistant` exists, S = for each trajectory the maximum over stems of the number of `role` = `assistant` rows in that stem. The maximum avoids counting the same messages twice if two files repeat them. Stage 5 lists all `stem` values and the `role` values per stem first.
- This is the only step measure present for every vendor and variant [V units note table]. Every cross-vendor step ratio is labelled **"assistant-message count, harness artefacts not excluded"**, through stage 6.
- One step is a model turn, not an environment action. Actions per turn are a setup fact checked in section 6 (only where `action_took` exists).

### 1.3a Non-turn assistant rows (closes carried condition m3, fixed before values)
A step row is a **non-turn row** (`nonturn_row` = 1) if either:
1. its `content` is missing, null, or empty after stripping whitespace; or
2. its `content` is at most 1,000 characters long and matches, case-insensitively, at least one of these fixed regular expressions (Python `re`, `re.IGNORECASE`):
   `rate.?limit`, `too many requests`, `\b429\b`, `internal server error`, `service unavailable`, `\boverloaded`, `api.?error`, `error code`, `invalid_request_error`, `resource_exhausted`, `quota exceeded`, `request timed out`, `timeout error`, `connection error`, `retrying`, `retry attempt`, `traceback \(most recent call last\)`.
The 1,000-character limit keeps long model turns that merely mention one of these words out of the rule (own default, an assumption). The list is closed: nothing is added after values are seen. Primary S keeps all step rows (the definition in 1.3 does not change). `assistant_rows_turn` = S minus non-turn rows. Robustness R10 recomputes the pooled ao, ag and go ratios on `assistant_rows_turn` (a trajectory with `assistant_rows_turn` = 0 is empty for R10). Stage 5 reports non-turn row counts per vendor x variant (`n_nonturn_<vendor>_<variant>`).

### 1.4 Empty, near-zero and truncated cells (fixed before values)
- A trajectory with S = 0 or with no messages file is **empty**: left out of every ratio and counted (`n_traj_empty`). Not imputed.
- A trajectory with S at most 2 is **near-zero**. The cut-off is **my own assumption** (a run with an exploration and a query phase is unlikely to be done in two model turns [unverified]), accepted as a stated assumption by lab head r20261112161819-e44d41. Counted per vendor x variant, kept in the primary.
- A vendor x variant cell is **flagged truncated** if any of: (a) its server log has `action_took` or `is_finished` in the "under 10" bucket while another vendor in the same variant is in the "under 1k" bucket [V survey: this flags google in `va` before any values]; (b) more than 25 percent of its trajectories are empty or near-zero; (c) fewer than 6 of 8 problems of any type have a non-empty trajectory. The truncated set is fixed by these rules alone and reported before any ratio. Robustness R3 leaves out every flagged cell.

### 1.5 Censoring and caps (closes the stage 3 condition "censoring not handled")
- The paper: "The interaction phase imposes no time limit"; a "1000-step timeout" is named only for the random-agent baseline [V novelty note]. The survey shows no cap key [V units note line 55].
- **Censored** = a trajectory whose run ends without `is_finished` true, where that key exists. It exists only for anthropic and openai in `va` [V units note]. Rule: if the server log lines can be assigned to a problem by an exact environment code (section 19, step iii), a trajectory is censored if its last JSON part does not have `is_finished` = true. If they cannot be assigned, censoring is counted at run level only: censored count = (non-empty trajectories of that type) minus (JSON parts with `is_finished` true), floored at 0, labelled "run level". This run-level count is valid only if stage 5 finds exactly one `is_finished` = true part per finished episode wherever episodes can be seen (section 19, step ii). If it finds more than one anywhere, run-level censoring is "not checkable". Everywhere else censoring is **"not checkable"**.
- **Cap pile-up** (a hidden cap): within a vendor x variant cell, 3 or more trajectories share the exact maximum S of that cell. Those trajectories are then treated as censored.
- Handling: censored trajectories stay in the primary (no cap is documented). If more than half the trajectories of a vendor x variant x type cell are censored, no ratio is given for that cell. Robustness R4 drops all censored trajectories.

### 1.6 Variants and replicates
- The variant prompts differ in step protocol: the tutorial planning prompt says "Unlimited steps, but plan carefully", two new_system_prompt files say "Only one action is allowed per step" [V units note line 55]. So ratios are given **per variant first**.
- MFP is a replicate only if stage 5 reads the masked `va` name, maps it to its prompt file by name, and the MFP prompt hash equals `89d90a48...` (shared by `new_system_prompt_mfp.txt` and `new_system_prompt_refined_mfp.txt`; `system_prompt_tutorial_mfp.txt` is `da488278...` [V dataset record]). `va` = new_system_prompt is likely from the earlier listing [V card line 38, unverified for this store]. If the hash does not match, `mfp_hash_ok` = 0, MFP is a prompt contrast like CD and planning, and no noise floor is estimated.

## 2. Hypotheses

- **H1 (effect, two-sided).** Within problems, the assistant-message count differs between anthropic and openai: the geometric mean ratio is not 1. No sign is predicted, because no source gives one; the sign is reported as observed. The three pairs (ao, ag, go) form the primary family; ao is the primary contrast.
  - Why ao is primary: it is the only pair whose step measure can be checked against server actions (`action_took` exists only for anthropic and openai in `va` [V units note]). Chosen from the survey, before any values.
  - Outcomes: "supported" (95% CI excludes 0 and `h1_p_adj` < 0.05), "falsified" (90% CI inside plus or minus 0.405, section 7), else "inconclusive". A non-significant H1 is never worded "no difference".
- **H2 (effect, Reward branch only, per type).** In each type T with a stable label, the vendor labelled weakest for T (leave-one-type-out Reward) uses more assistant messages on T's problems than the vendor labelled strongest for T: log ratio weakest over strongest above 0. Context for OQ-C2, not causal. Not tested on Branch B.
- **H3 (null).** The per-problem log step ratio of each pair is the same under both variants: the difference (va minus vr) lies within plus or minus ln 1.5 = 0.405 (ratio of ratios within x/÷1.5), judged by the 90% CI over environment clusters. This is the pooling rule (section 3.4).
- **H4 (null, harness check).** Within `va`, server actions per assistant message are the same for anthropic and openai: the per-problem log ratio of (action_took parts / S), anthropic over openai, has a 90% CI within plus or minus ln 1.5 = 0.405 (ratio within x/÷1.5). The bound moved from 0.223 to 0.405 because 0.223 is not reachable at the card's SD (section 13), the same change as H1. Not testable if the server log cannot be split per problem.

A null claim counts only if its 90% CI lies inside its bound. A CI that is neither clear of 0 nor inside the bound is "inconclusive". Fixed inconclusive wordings: H3 "variants not shown to agree"; H4 "turn structure not shown to match between anthropic and openai; harness artefacts not excluded".

## 3. Method

### 3.1 Why this method
- Outcome: a count per trajectory (S), heavy right tail expected. Analysed as ln S. Ratios across vendors are the target, so the log scale is natural.
- Design: every vendor and variant runs every problem once (repeated measures, units crossed with vendor and variant). The independent unit is the **environment** (8), because the same environment appears in all 3 types and the step counts of one environment's three problems are likely correlated. Within one type, the 8 problems are 8 different environments and independent.
- With one trajectory per cell, a mixed model adds little over a per-unit summary, and the per-unit summary gives a t interval with clusters minus 1 df. So the primary is the per-unit summary (the table's fallback route); the mixed model is robustness R1.
- No percentile bootstrap is used anywhere (4 to 8 clusters undercover; carried critic condition). Intervals are t intervals with clusters minus 1 df on mean log ratios, or exact Wilcoxon and Hodges-Lehmann intervals on the fallback.
- **Same units for point and CI (m1).** Every point estimate is computed on the values its CI uses: the mean of those values on the t branch, the Hodges-Lehmann estimate of the same values on the Wilcoxon branch.

### 3.2 Per-problem summary
For pair (X, Y), problem p, variant v with both trajectories non-empty: `log_ratio_pv` = ln S(X,p,v) minus ln S(Y,p,v). `log_ratio_p` (d_p) = mean of `log_ratio_pv` over the variants present for both (1 or 2). The cluster is the problem across variants; variants are averaged within the problem first, so one problem never counts as two clusters.
`env_mean` = mean of d_p over the types present for that environment (1 to 3).

### 3.3 Pooled estimate (primary)
- `h1_log_ratio_ao` = mean of the `env_mean` values (t branch) or Hodges-Lehmann of the `env_mean` values (Wilcoxon branch), n = `n_h1_clusters` (expected 8).
- Interval and test: one-sample t on the `env_mean` values against 0, 95% CI with t quantile at n minus 1 df, and a 90% CI for the falsification test. Fallback in section 4.
- Descriptive only: `h1_log_ratio_ao_problem_mean` = equal-weight mean of d_p over all problems. It is equal to the primary point when every environment has all 3 types.
- If environment is not identifiable: the same on the 24 problem values with n minus 1 df, labelled "environment clustering not applied".
- Ratio scale: `h1_ratio_ao` = exp(point). Same method for ag and go.

### 3.4 Per type, per variant, pooling rule
- Per type: the 8 problems of that type (8 environments, so problem = cluster), t with 7 df.
- Per variant: `log_ratio_pv` for one variant, environment means, point = mean of the environment means, t with n minus 1 df.
- Pooling: the variant-averaged pooled number is called "pooled over variants" only if H3 holds for that pair. Otherwise it is reported as "averaged over two prompt protocols, variants not shown to agree", and the per-variant numbers are the headline lines, shown first. The primary number is the same in both cases; only its label changes.

### 3.5 Heterogeneity (group mandate)
- The main predictor (vendor) is crossed with type and variant by design, so its association with them is 0 if cells are complete. Type and prompt protocol are likely modifiers, so per-group results with CIs and a heterogeneity test are planned for both. Group differences are judged by per-group CIs and the heterogeneity test, never by "significant in one, not in another".
- Type heterogeneity per pair: 8 environments x 3 types matrix of d_p. Repeated-measures ANOVA (statsmodels `AnovaRM`, subject environment, within factor type). Fallback Friedman.
- Variant heterogeneity per pair: e_p = `log_ratio_pv`(va) minus `log_ratio_pv`(vr), environment means, paired t, 95% CI and 90% CI (H3).

### 3.6 Omnibus across three vendors
- Friedman test on per-problem variant-averaged ln S, blocks = problems with all 3 vendors (scipy `friedmanchisquare`). Reported with the label-permutation null (section 5).

## 4. Assumption rule and fallback (applied by the script, as written)

Before every paired or one-sample t test (H1 pooled, per type, per variant; H2; H3; H4; variant heterogeneity):
1. Normality: Shapiro-Wilk on the values the test uses (environment means or per-type problem values). Fail if p < 0.05.
2. Outliers: fail if any value is more than 3 sample SDs from the mean.
3. Independence: by design (environment clusters; within a type, distinct environments). If environment is not identifiable, pooled tests run on 24 problems and carry the label in 3.3.
4. Transform: ln S only, fixed. No other transform.

Fallback if 1 or 2 fails: exact Wilcoxon signed-rank (scipy `wilcoxon`, `method="exact"`, `zero_method="wilcox"`) for p, Hodges-Lehmann estimate (median of Walsh averages) of the same values as the point, and the exact distribution-free CI [W(c), W(N minus c plus 1)] of the N = n(n+1)/2 ordered Walsh averages, with c the largest integer such that P(T at most c minus 1) is at most 0.025 under the exact null (for n = 8: c = 4, coverage 96.1 percent). The 90% CI uses 0.05 per tail. `h1_method` records 0 (t) or 1 (Wilcoxon).

Before each `AnovaRM`: Shapiro-Wilk on the residuals (d minus environment mean minus type mean plus grand mean), fail if p < 0.05; sphericity proxy: the ratio of the largest to the smallest variance of the three pairwise type differences, fail if above 4. Fallback: Friedman test. If environment is not identifiable: one-way ANOVA with Levene (fail p < 0.05) and Shapiro on residuals, fallback Kruskal-Wallis.

Before the mixed model (R1): convergence reached, else report "did not converge" and no number.

## 5. Null model (runs first)

If nothing interesting is going on, vendor labels are exchangeable within each problem x variant: d_p is symmetric around 0.
- Sign-flip null for each pairwise pooled mean: flip the sign of each `env_mean`. With 8 clusters all 2^8 = 256 flips are enumerated (exact, deterministic). With 24 problem units (environment not identifiable): 20,000 random flips, seed 20261112. p = share of flips with absolute mean at least the observed (exact case) or (1 + count) / (1 + 20,000).
- Label-permutation null for the omnibus: within each problem x variant, permute the three vendor labels of ln S (all 6 orders equally likely); statistic = variance across vendors of the vendor means of ln S; 20,000 draws, seed 20261112.
- The null model output is written before any H1 to H4 number.

## 6. Harness check (closes the action-per-turn condition)

Only anthropic and openai in `va` have `action_took` [V units note].
- **Totals (descriptive, used in section 7).** Over the same set of `va` problems where both anthropic and openai are non-empty (if the server log cannot be split per problem: over all non-empty `va` trajectories of each vendor, labelled "run level"):
  - A_m = number of server-log JSON parts with `action_took` for vendor m; T_m = sum of S over the same trajectories.
  - `act_per_asst_<m>_va` = A_m / T_m.
  - `act_total_log_ratio_ao_va` = ln(A_anthropic / A_openai); `asst_total_log_ratio_ao_va` = ln(T_anthropic / T_openai).
  - `act_ratio_ao_va` = exp(`act_total_log_ratio_ao_va` minus `asst_total_log_ratio_ao_va`) = `act_per_asst_anthropic_va` / `act_per_asst_openai_va`.
- **H4 test (only if the server log splits per problem).** For each `va` problem with both vendors non-empty and A > 0 for both: q_p = ln(A_anthropic,p / S_anthropic,p) minus ln(A_openai,p / S_openai,p). Problems with A = 0 for either vendor are left out and counted. Environment means of q_p (here one per environment, since `va` has one problem per environment per type, averaged over types), point = mean of the environment means, t with n minus 1 df, 90% CI; section 4 rules and fallback. H4 holds if the 90% CI lies inside plus or minus 0.405. If the log cannot be split per problem, only the 3 run-level totals exist and H4 is "not testable".
- If H4 is not shown (not testable, or CI not inside the bound), every ao line also carries "turn structure may differ between vendors". The ag and go lines always carry "turn structure not checkable for google".

## 7. Falsification test (for H1)

1. **Equivalence (TOST).** H1 is falsified if the 90% CI of `h1_log_ratio_ao` (section 3.3 method, same units as the point) lies entirely inside plus or minus 0.405 (ratio within x/÷1.5; two one-sided tests at 0.05). `falsification_stat` = the larger of |`h1_ci90_low`| and |`h1_ci90_high`|; H1 falsified if `falsification_stat` < 0.405. Source of the bound: the card's "1.5 to 2" and H3, not an expected result. Wording if falsified: "in this exploratory sample, the anthropic and openai assistant-message counts are within x/÷1.5 of each other".
2. **Artefact check (one estimator, ratio of totals on both sides, m2).** With the section 6 totals:
   ln `act_ratio_ao_va` = `act_total_log_ratio_ao_va` minus `asst_total_log_ratio_ao_va`.
   The `va` ao step difference is labelled "turn-structure artefact" and not supported as spend if |`act_total_log_ratio_ao_va`| is at most 0.223 and |`asst_total_log_ratio_ao_va`| is above 0.223 (the two vendors take about the same number of actions, but one of them spreads them over more assistant messages). `artefact_flag` = 1 if so, else 0. No CI enters this check; it is a descriptive rule on totals. 0.223 (ratio 1.25) is kept here because it compares two totals, not an interval to a bound.

## 8. Robustness (reported beside the main result, never replacing it)

- R1: statsmodels `MixedLM`, ln S ~ C(vendor) * C(variant) + C(challenge_type), random intercept for problem, REML; the anthropic vs openai contrast averaged over variants, Wald 95% CI.
- R2: ln(S + 1) with empty trajectories kept as S = 0.
- R3: drop every vendor x variant cell flagged truncated (section 1.4); recompute ag and go pooled.
- R4: drop censored and cap pile-up trajectories; recompute ao pooled.
- R5: problem as the unit (24, t with 23 df) instead of environment clusters; point = `h1_log_ratio_ao_problem_mean`.
- R6: visible text proxy: sum of character lengths of `content` over the step rows, ao log ratio. Labelled "visible text proxy, reasoning exposure differs by vendor, not cost". It never stands in for billed tokens or cost and stays out of the price branch.
- R7: HTTP request-line count per run (stage 5 lead: lines matching the shape "`<word>` Request: `<METHOD>` `<scheme>`://`<host>`" [unverified shape reading]), host names, and lines per assistant row per vendor; ao run-level ratio. Retries per vendor = request lines minus assistant rows, per run.
- R8: `actions.json` entries per trajectory, if the member exists for all six vendor x variant cells; ao pooled log ratio and Spearman rho with S per vendor. If missing anywhere, "not available" for that cell.
- R9: variant agreement restricted to non-MFP types.
- R10: drop non-turn assistant rows (section 1.3a) and recompute pooled ao, ag and go on `assistant_rows_turn`.

## 9. Noise floor (run-to-run variation)

Only if `mfp_hash_ok` = 1. For each MFP problem p and vendor m with both trajectories non-empty: `rep_log_diff` = ln S(m,p,va) minus ln S(m,p,vr).
- `rep_rms_log` = root mean square of `rep_log_diff` over all pairs (n = `rep_n_pairs`, at most 24). RMS, not SD, so a systematic shift between the folders counts as noise (conservative). 95% CI by the chi-square interval with `rep_n_pairs` df (caveat: pairs share problems).
- Under pure replicate noise, a mean log ratio over n problems with v variants each has a 95% half-width of 1.96 x `rep_rms_log` / sqrt(v x n). So `noise_floor_hw_pooled` (n = `n_h1_pairs`, v = 2), `noise_floor_hw_type` (n = 8, v = 2), `noise_floor_hw_variant` (n = `n_h1_pairs`, v = 1).
- Wording rule: a ratio whose |log point| is at most its floor half-width, or any ratio when the floor cannot be estimated, is worded "not distinguishable from run-to-run variation". Background: Bai et al. (arXiv 2604.22750) report run-to-run token variance up to 30x on the same tasks [V novelty note]. With at most 8 problems per vendor the floor is itself noisy, and its CI is shown beside it.

## 10. Branches fixed before any values

### 10.1 Reward branch (R1, R2, R3)
- Stage 5 reads every `results.csv` under the store, lists each with its path groups (variant, vendor, model, run) and reports `n_results_files` (not assumed to be six). Before the join it reports the rows per `Environment` x run structure (section 19, step i). It joins `Environment` to the environment column (1.2) by exact string match within the same variant, vendor, model and run. Unmatched rows are reported on both sides. A trajectory with more than one matching row gets no Reward and is counted as many-to-one, unless the lab head approves an aggregation rule under section 19 step i. No fuzzy matching.
- A type **has Reward** if every vendor x variant cell of that type has a matched Reward for at least 6 of its 8 problems (accepted by lab head r20261112161819-e44d41, answer 3).
- **Branch A (Reward reachable for a type):** weakness label and score-gap context for that type.
- **Branch B (raw members not reachable, or a type without Reward):** no weakness label and no score gap for that scope; the reading is labelled **"step-spend reading without weakness label"**; H2 is "not tested" there. The label is never taken from model names, release dates, prices or judgement.
- Both branches are written here; the script applies the rule, nobody chooses.

### 10.2 Weakness label, per type only (Branch A, m4)
- Reward scale: if every matched Reward is in [0, 1], the tie threshold is 0.05; if any is above 1, the scale is read as 0 to 100 and the threshold is 5 (the card's 5 points; a convention from the card, not a sourced value). This is a structural rule on the range, decided before any comparison.
- For type T and vendor m: `loto_reward_<m>_<T>` = mean over the 16 problems of the other two types of `reward_p` (Reward averaged over the variants present). T's own Rewards are never used for T's label.
- Label for T: **weakest** = the vendor with the lowest `loto_reward`, if it is at least the tie threshold below both others; **strongest** = the vendor with the highest, if it is at least the threshold above both others. Otherwise T is unlabelled.
- Stability (deterministic): recompute the label 8 times, each time leaving out one environment (its 2 problems in the other two types). T is stable only if all 8 recomputations and the full computation give the same weakest and strongest, each clear of the tie threshold. Unstable means unlabelled. `n_h2_stable_types` counts stable types.
- **H2 per type:** for each stable T, d_p = ln S(weakest_T) minus ln S(strongest_T) over T's 8 problems, variants averaged, t with 7 df (section 4 fallback). These are the H2 headline lines.
- **H2 pooled:** only if at least 2 types are stable and all stable types have the same weakest and the same strongest vendor. Then `h2_log_ratio_ws` over the problems of those types, environment-cluster means, section 3.3 method. Otherwise "pooled H2 not formed, per-type labels disagree or fewer than 2 stable".
- **Caveat, stated now:** (1) in a pooled H2 line, each type's label uses the Rewards of the other types, whose problems are also in the pooled step set, so the label and the steps are not fully separate; (2) a run that fails early can end with both a low Reward and few steps, so Reward and S can be linked mechanically and in either direction. H2 is context for OQ-C2, never "weaker model with more effort beats stronger".
- **List-price fallback dropped** (accepted by lab head r20261112161819-e44d41, answer 1). R2 forbids a label from prices when Reward is missing, and on Branch A an unstable label is "unlabelled".

### 10.3 Score gap (context only)
- `gap_<pair>_reward` = mean of the environment means of the paired difference in `reward_p` (first vendor minus second), environment-cluster t CI; per type with 7 df. No test is reported as a finding. These are re-readings of the paper's Table E.1 (memorisation medium, R4), never findings.

### 10.4 Gate T branch (owner decision 144, option (c), as relayed by lab head)
- Stage 5 scans every server log line and every `content` field for the case-insensitive pattern `(prompt_tokens|completion_tokens|input_tokens|output_tokens|reasoning_tokens|total_tokens|"usage"|cost|usd)` followed by a number in the same line. Lines are assigned to trajectories by the rule in section 19 step iii. Gate T passes for a vendor only if each of its trajectories has per-call input and output token numbers and no matching line of that vendor is unassignable. `gate_t_pass` = 1 only if all three vendors pass.
- **Fail (expected):** no token ratio, no cost, no break-even curve. C39 does not count as an answer to OQ-C2; it finishes as a descriptive step-spend reading and run-to-run noise floor, labelled "does not answer OQ-C2", and OQ-C2 Track 1 waits for the experiment pack. No content-length or tokenizer proxy stands in for billed tokens (R6 is descriptive only).
- **Pass:** `t_log_ratio_ao_tokens` (total billed tokens per trajectory, section 3.3 method) and cost per problem. Prices: the vendors' official price pages, fetched and dated at the stage that has web reading, each price tagged [V] with quote and fetch date (decision 69, relayed). If the usage block names a router (the folders look like router ids `anthropic/claude-sonnet-4` [unverified inference]), router prices are reported beside official prices. How reasoning tokens are counted is stated per vendor. A model missing from the current page is recorded "price missing" and gets no USD number. Wording: "at prices of date D, not the prices the authors paid".

## 11. Setup facts (Gate R)
Harness fields (max tokens, thinking budget, effort, retries) are read from the server logs if logged, and the paper's stated settings are a second source, each tagged. Every line where neither source gives the setting carries "setup not verifiable".

## 12. Correction for multiple tests (Benjamini-Hochberg, FDR 0.05, per family)
- F1 primary: 3 pooled pairwise ratios (ao, ag, go). `h1_p_adj` is the BH-adjusted ao p.
- F2: 9 per-type pairwise ratios.
- F3: 6 per-variant pairwise ratios.
- F4: type and variant heterogeneity tests (3 pairs x 2 = 6).
- F5: H2 per type (up to 3) plus pooled H2 if formed (up to 4 tests).
- Not corrected, because they are not tests of a claim: null-model p values (reported beside F1), score gaps (context, CIs only), H3 and H4 equivalence (decided by CI inside bound), robustness lines.

## 13. Power and interval widths (closes the stale card power field)
24 problems, no holdout, 8 per type, 8 environment clusters [V split record; 8 per type unverified until stage 5]. Assumed SD of d_p 0.7 on the ln scale (card assumption), 0.99 for a single-variant difference (0.7 x sqrt 2, variants independent [assumption]). t quantiles: t(0.975, 7) = 2.365, t(0.95, 7) = 1.895, t(0.975, 23) = 2.069, t(0.95, 23) = 1.714.
- Pooled, 8 environment clusters: env mean SD about 0.7 / sqrt 3 = 0.40 if the three problems of an environment are uncorrelated; 95% half-width 2.365 x 0.40 / sqrt 8 = 0.335 (x/÷1.40). Fully correlated, SD 0.7: 0.585 (x/÷1.80).
- Pooled, 24 problems (R5): 2.069 x 0.7 / 4.90 = 0.296 (x/÷1.34).
- Per type, 8 problems: 0.585 (x/÷1.80). Per variant pooled: 2.365 x 0.57 / 2.83 = 0.48 (x/÷1.61). Per variant per type: 0.83 (x/÷2.29). With SD 1.2: per type 1.00 (x/÷2.73).
- **H1 falsification reachability (major).** TOST needs |point| + 90% half-width < 0.405. 90% half-width with 8 clusters = 1.895 x SD_env / 2.828 = 0.670 x SD_env, so falsification is reachable at all only if SD_env < 0.605 (and then only for |point| < 0.405 minus the half-width). With 24 problems (R5): 1.714 x SD / 4.899 = 0.350 x SD, reachable only if SD < 1.158. At the card's assumptions: uncorrelated (SD_env 0.40) gives half-width 0.268, reachable for |point| below about 0.137; fully correlated (SD_env 0.7) gives 0.469, not reachable with 8 clusters. So H1 can end "falsified" only if the environment means are not much more spread than the uncorrelated case. This is stated now, before values.
- **H3** (bound 0.405): e_p SD about 1.4 at problem level, env mean SD about 0.81; 90% half-width 1.895 x 0.81 / 2.83 = 0.54, above the bound, so H3 is likely "inconclusive" and per-variant lines will likely be the headline. Stated now.
- **H4 half-width check (m5).** q_p SD has no source. At the card's 0.7: one `va` value per problem, environment means over 3 types SD about 0.40, 90% half-width 0.670 x 0.40 = 0.268 < 0.405, reachable for |point| below about 0.137; with SD_env 0.7, 0.469, not reachable. At the old bound 0.223 it would need SD_env < 0.333, so it was likely unreachable; hence the move to 0.405. If H4 cannot be reached, it is "inconclusive" with the fixed wording in section 2.
- Score gap, binary approximation, SD of a variant-averaged paired difference about 0.5: per type 0.42 (42 points), pooled 8 clusters about 0.24 (24 points). Context only.
- The earlier card numbers (12 problems, half split, "about 3" per type) are replaced. The old "about 3" matched a t quantile with 3 df on 4 clusters.

## 14. Tolerances
- Deterministic numbers (means, t intervals, exact Wilcoxon, exact 256-flip null, counts): tolerance 0 for counts and codes, 1e-6 for real numbers (floating point only).
- Monte Carlo p values (20,000 draws): SE at most sqrt(0.25/20,000) = 0.0035; tolerance 0.01 (about 3 SE).
- MixedLM (R1): optimiser differences; tolerance 1e-3.

## 15. Sandbox time
Everything is closed-form or small enumeration (256 flips, 20,000 permutations of 24 x 2 x 3 values, 8 leave-one-environment-out label recomputations). Expected well under 60 s of 1,800 s. If time runs short, the 20,000 permutation draws drop to 5,000 (tolerance then 0.02); no decision rule changes, because the null p is not in a decision rule.

## 16. Allowed and not allowed wording (stage 6)
Allowed: "in this exploratory sample, on type T, under variant V, vendor X's model took R times the assistant messages of vendor Y's model (assistant-message count, harness artefacts not excluded; interval ...)". Not allowed: "X beats Y", "weaker model with more effort beats stronger" in any causal sense, any vendor ranking, "X is cheaper" without Gate T pass, "no difference" for an inconclusive result. Every vendor in the data is reported. The analyst model (Claude) is named.

## 17. Card field corrections (authoritative text per lab head r20261112161819-e44d41; I cannot edit cards)
- Novelty: "Unchecked as a card" is stale. Stage 1 run r20261112155043-14db96 ran the check: partly novel, no reanalysis of B found (could-not-find, not absent). Add Erol et al., Cost-of-Pass, arXiv 2504.13359 [V] and JetBrains Research, The Complexity Trap, arXiv 2508.21433, and the Junie blog "From leaderboards to profiles" [S] (from `notes/novelty/labC.md` lines 44 and 45).
- Data: deposit B, route (ii), project labC-c39 (not labC-c35), single public version, revision 3, CC BY 4.0, commercial use allowed with attribution, not research only. All 24 units in exploration, no holdout.
- Power: replaced by section 13.
- Decision quotes, all relayed (the records are not in the worktree): D-042 "C37 is dropped, deposit A cannot answer it. Write a new exploratory card for OQ-C2 (weaker model with more effort against a stronger model, price-matched, by problem type) on deposit B, zenodo 17728515 ..." [relayed, card line 5]; decision 59 "D1: yes, all three (zenodo 17662893, 17728515, 23589126 v3, CC BY 4.0) may be opened at the analysis stage under the normal split rules." [relayed, card line 37]; decision 69 "C31 price source: the vendors' official price pages, dated, each price tagged [V]." [relayed, card line 71]; decision 78 the 200-member listing cap is "noted as a small factory change, until then read G0d at the analysis stage." [relayed, card line 37]; decision 144 option (c), relayed only by lab head r20261112160121-282736 and r20261112160529-bb63f7, no direct quote available.

## 18. Carried conditions: how each is closed
Closed here (stage 3): step definition (1.3); non-turn row rule and R10 (1.3a); censoring and cap rule (1.5); price source on both branches (10.2 list-price label dropped; 10.4 official dated [V] prices on the pass branch only, missing recorded as missing); corrected ratio interval with t quantile at clusters minus 1 df, no percentile bootstrap (3.1, 13); assistant-message label and within-group action_took check (1.3, 6); per-variant first, pooling rule, MFP replicates only after hash check (1.6, 3.4); truncation flag rule and sensitivity (1.4, R3); censoring "not checkable" elsewhere (1.5); content tokens are not billed tokens (10.4, R6); cluster is the problem across variants, variants averaged within problem (3.2); noise floor wording and Bai et al. (9); Gate R second source (11); router billing route (10.4); both Reward branches (10.1); H1 falsification reachable (7, 13); point and CI on the same units (3.1, 3.3); artefact check single estimator (7); H2 per-type labels and caveat (10.2); H4 half-width check (13); stale card fields and citations (17).
Left for stage 5: section 19 steps; read every results.csv and list paths with file count; read the masked `va` name and openai model name; map variants to prompt files and check the MFP hash; tabulate problem x run x vendor x model x variant cell counts, S distributions and near-zero shares, confirm 8 per type, report empty cells, no imputing; list stems and roles per stem; non-turn row counts per vendor x variant; Gate T free-text scan; HTTP request-line lead (R7) and retries per vendor; `actions.json` availability (R8).
Left for stage 6: no causal framing; report every vendor; name the analyst model; keep the assistant-message label.

## 19. Stage 5 steps fixed in advance (m6)
- **(i) results.csv structure before the join.** For every results.csv, report the number of rows per (`Environment`, run) and `results_rows_per_env_run_max`. If it is 1 everywhere, the join in 10.1 runs as written. If it is above 1 systematically (for example one row per query within MFP), set `results_one_to_many` = 1, document the structure as a deviation, propose an aggregation rule chosen from the structure alone (not from Reward values), and ask the lab head before applying it. Until the lab head answers, no Reward is used.
- **(ii) is_finished parts per episode.** Where episodes can be seen in the server log, report the number of `is_finished` = true parts per episode and `n_is_finished_parts_per_episode_max`. If above 1 anywhere, run-level censoring is "not checkable" (1.5).
- **(iii) Line-to-trajectory assignment (Gate T and censoring).** A server log line belongs to a trajectory only if it contains exactly one environment code from the environment column (1.2) as an exact substring, within that run's vendor, model and variant. A line with no code or with more than one code is unassignable. Report `n_gate_t_unassignable_lines` per vendor. Any unassignable usage or token line means Gate T fails for that vendor.
