# Assistant-message counts of three vendors on AutumnBench Experiments: an exploratory reading

> [!NOTE]
> Editor's note: "blind re-derivation" in this record means a second script written from the plan. It is a code check, not a blind or independent replication. See [METHOD.md](../../METHOD.md) step 5.

## Summary

*No holdout (D-040): autumnbench-experiments has 24 units, all used for exploration, reason given: There is no README or codebook, and no people are in the data. The catalogue keeps a reader for this store key (spec sha256 d3e00faa), and the rule is to name exactly that reader and unit column. So I reuse it. A spec that adds results.csv or the server logs would be refused. It would also need othe. There is no confirmation part, so every result here is in-sample and none is confirmed. A confirmatory follow-up needs new data.*

*Exploratory work under the carried gate (D-037): 19 of 229 key numbers are not confirmed by the blind re-derivation (19 differ, 0 not re-derived). Each is labelled where it is cited.*

The project compared assistant-message counts of anthropic, google and openai agents on AutumnBench Experiments by challenge type [C1]. Step spend beyond message counts, token spend and cost could not be read, because the raw store members were not mounted and Gate T was not tested [C1]. Averaged over the two prompt variants, the anthropic over openai log ratio of assistant-message counts was -0.09053 with a ninety percent interval of -0.2918 to 0.1108, so no difference larger than the bound of a factor of one and a half was found on the variant-averaged number, variants not shown to agree, harness artefacts not excluded, and this says nothing about effort, spend or cost [C1]. All findings are weak exploratory signals from one in-sample reading, and the per-variant and per-type lines are candidates only [C2] [C3] [C4].

## Question

The card asked: on AutumnBench Experiments (deposit B), by challenge type, give a descriptive cross-vendor reading of observed step spend, and only if billed tokens are logged, token spend and cost per problem at dated official prices, with the paired score gap shown as context only. It serves the owner question on effort against model size (Track one, cross-vendor comparison at published prices by the benchmark's own categories). The card expected a partial fit at best, because effort here is observed spend, not a vendor effort setting. As run, the project could read only assistant-message counts, not spend, tokens or cost, so it is not a partial answer to that owner question (see Limitations).

The frozen plan had four hypotheses. The primary hypothesis predicted that, within problems, the assistant-message count differs between anthropic and openai (two-sided, no sign predicted). It counts as supported if the ninety-five percent interval excludes zero and the adjusted p is below the five percent level, and as falsified if the ninety percent interval lies inside plus or minus the natural log of one and a half (a factor of one and a half, by a two one-sided test, TOST). The weakness hypothesis predicted that the vendor labelled weakest on a type uses more messages on that type than the strongest, and needed Reward data. The pooling hypothesis was a null: the per-problem log ratio of each vendor pair is the same under both prompt variants, within the same bound. The harness check was a null: server actions per assistant message are the same for anthropic and openai.

## Data

*No holdout (D-040): autumnbench-experiments has 24 units, all used for exploration, reason given: There is no README or codebook, and no people are in the data. The catalogue keeps a reader for this store key (spec sha256 d3e00faa), and the rule is to name exactly that reader and unit column. So I reuse it. A spec that adds results.csv or the server logs would be refused. It would also need othe. There is no confirmation part, so every result here is in-sample and none is confirmed. A confirmatory follow-up needs new data.*

The data are the AutumnBench Experiments deposit on Zenodo, record version three, licence CC BY version four (verified in the data register row). The full Zenodo DOI is given in the data register and the appended provenance. It is not typed here because the report body may hold no digits. The creators of the deposit are not recorded in the mounted catalogue files, so they could not be named here, and the attribution has to be completed from the Zenodo record. Commercial use is allowed with attribution, so the data are not research only. Related work: the paper that comes with the deposit plots score against cost on its main runs in its Figure four, not on this deposit (search snippet only, from the stage one note), and cross-vendor cost comparison of agents is not new, for example in the Holistic Agent Leaderboard paper (search snippet only). Neither source was fetched for this report, so neither is cited as a verified source. The analysis read only the exploration part granted for this store, the message records file. The raw store members (the results files, the server logs and the actions files) were not mounted.

The unit is a problem, one challenge type in one environment. There are three challenge types (MFP, planning and CD), 8 environments, and 24 problems, with one trajectory per vendor, variant and problem. Each vendor has one model in the data. The model column of the exploration records (catalogue file autumnbench-experiments.records.facts.json, model levels) names claude-sonnet version four for anthropic, gemini version two point five pro for google, and o three for openai (verified in that catalogue file). The version numbers are written in words here because the report body may hold no digits. The two analysed variants are new_system_prompt (va) and new_system_prompt_refined (vr). Both say that only one action is allowed per step. The third variant, prompt_with_tutorial, was counted and not analysed. All units were used for exploration, and there is no holdout: the deposit has too few problems to split, the store reader grants only the message records, and so no confirmation part exists.

Dataset caveats: there is no README or codebook. Two trajectories are empty, one in google va and one in openai vr. The google va cell was flagged truncated in advance from server-log part counts in the survey, not from message rows, and it cannot be checked without the raw members. The treatment of the MFP runs as replicates rests on the dataset's hash record for the prompt files plus a structural name mapping, not on hashing a mounted prompt file. A single trajectory has usage-like text in its content. This is a content text match, not billed tokens. The memorisation risk for this benchmark is medium for score readings, which were not made here, and low for step counts.

## Method

The outcome is the number of assistant rows per trajectory, analysed on the log scale. For each vendor pair and problem, the log ratio is computed per variant and then averaged over the variants present for both vendors. The per-problem values are averaged within each environment, and the environment is the cluster. The primary estimate is the mean over environments, with a t interval on clusters minus one degrees of freedom, a ninety-five percent interval for the test and a ninety percent interval for TOST. An exact Wilcoxon and Hodges-Lehmann interval is the planned fallback when normality checks fail. No percentile bootstrap was used. The three vendor pairs form the primary family, corrected by Benjamini-Hochberg (BH), with Holm reported beside it as a check. The pairs are linearly dependent within a problem by construction, and BH is kept as the stated default. The other BH families are: the per-type lines (three pairs times three types, nine tests), the per-variant lines (three pairs times two variants, six tests) and the heterogeneity tests (type and variant for each of three pairs, six tests). In this report, a p value called adjusted is BH-adjusted within its family, and a p value without that word is raw (unadjusted). Heterogeneity by type used a repeated-measures ANOVA, with a Friedman fallback when the sphericity proxy was too large. Null-model context comes from a sign-flip test, a Friedman test and an omnibus permutation test. The Friedman and omnibus p values are tagged numbers that no claim cites, so they are not given in the body. Both are above the five percent level under either reading of the plan, and the omnibus test used complete problem by variant cells only. Robustness lines include a mixed model, keeping empty trajectories as zero, clustering by problem, a visible text line (characters per trajectory), and a line without non-turn rows (empty or error rows).

Reproducibility: a second script, written blind from the plan, re-derived the registered numbers. Most matched, but not all, so the overall re-derivation did not pass. Every key number cited by the main claim matched. The mismatches come from input files that were not mounted and from rules the plan left open. Nineteen key numbers are tagged for this reason, among them the run-to-run floor numbers, the MFP replicate status, the Friedman p and the omnibus p. Status of the floor numbers: an earlier re-derivation matched them, the later blind re-derivation could not estimate them because no prompt file was mounted, so they stay tagged and unconfirmed.

Run-to-run floor: there is one trajectory per vendor, variant and problem, so the floor cannot come from repeated runs in one cell. Instead, the plan treats the two MFP variants as replicates, because the dataset's hash record gives the same prompt file hash for the MFP prompt of both variants. This status rests on that record plus the structural name mapping of the variants, not on hashing a mounted prompt file. For each MFP problem and vendor with both trajectories non-empty, the difference of the log message counts between the two variants is one replicate pair. The root mean square of these differences over all pairs is the replicate noise, with a chi-square interval (pairs share problems). The floor half-width for a mean log ratio is then the replicate noise scaled by the number of problems and variants behind that mean, at the ninety-five percent level. The floor is itself noisy, because it rests on few problems, and its own interval is listed in the appended provenance, not in the body, because no claim cites it.

Deviations from the plan, in words: the va variant was fixed by a structural name rule (the variant whose name plus the refined suffix gives the vr name), and prompt_with_tutorial was not analysed. The MFP replicate status used the dataset's hash record by file name because no prompt file was mounted. Cost medians are not estimable, because dated official prices cannot be fetched in the sandbox. For the Friedman and omnibus tests, the variant average and the permutation cells use only variants and cells where all three vendors are non-empty (complete cells only). The censored-cell rule uses a lower bound on run-level counts. The artefact flag, the harness cluster count and the weakness-type count are written as not estimable, not zero, when their inputs are missing. The one-to-many rule for results files uses the strict reading. Near-zero trajectories exclude empty ones, which are counted separately.

## Results

On 24 problems in 8 environment clusters, the variant-averaged anthropic over openai log ratio of assistant-message counts was -0.09053, with a ninety-five percent interval of -0.3418 to 0.1607 and a BH-adjusted p of 0.9568 [C1]. The ninety percent interval, -0.2918 to 0.1108, lies inside the bound of a factor of one and a half, with its widest edge at 0.2918, so the primary hypothesis of a difference is falsified on the variant-averaged number only, and no difference larger than the bound was found [C1]. The null-model sign-flip p was 0.4375 [C1]. This line is an assistant-message count, harness artefacts not excluded, averaged over two prompt protocols, variants not shown to agree, and it says nothing about effort, spend or cost [C1]. Per variant, the anthropic over openai line is inconclusive, at -0.1265 in va (ninety-five percent interval -0.5004 to 0.2474) and -0.03525 in vr (ninety-five percent interval -0.3812 to 0.3107), and no per-variant equivalence test was planned [C1]. The anthropic over openai variant difference has a ninety percent interval of -0.4943 to 0.3119, which crosses the bound, so the pooling hypothesis is inconclusive for this pair [C1]. Beside the primary line, keeping the two empty trajectories as zero moves the point to -0.007692, because for two problems the per-problem value rests on one variant only, and both points stay inside the bound [C1]. Also beside the primary line, the visible text log ratio was 1.906, which is a visible text proxy, reasoning exposure differs by vendor, not cost [C1].

For anthropic over google, the variant difference (va minus vr) was 0.5477, with a ninety percent interval of 0.2375 to 0.8578 and a ninety-five percent interval of 0.1606 to 0.9348, the latter not re-derived [C2]. For google over openai, the variant difference was -0.6601, with a ninety percent interval of -0.9649 to -0.3553 and a ninety-five percent interval of -1.041 to -0.2796, the latter not re-derived [C2]. Both differences are non-zero, so the pooling hypothesis fails for these pairs [C2]. Both point estimates lie beyond the bound of a factor of one and a half, but the inner edges of the ninety percent intervals lie inside it, so each interval spans both sides of the bound and the size of the difference is unresolved, not shown to exceed a factor of one and a half [C2]. The variant heterogeneity tests gave raw (unadjusted) p values of 0.01232 for anthropic over google and 0.004558 for google over openai, adjusted within the heterogeneity family of six tests to 0.03697 and 0.02735, and the adjusted values were not re-derived [C2]. The per-variant google lines are inconclusive after correction, with adjusted p values (per-variant family of six tests) of 0.1081 and 0.1081 in va and 0.1753 and 0.1753 in vr [C2]. The two differences are linked by construction, since the anthropic over openai difference is about the sum of the other two, and with that difference near zero they reflect one shift in the google counts between variants, not two separate findings [C2]. A logging or harness difference in the google va cell, which was flagged truncated from server-log part counts, is an alternative to a prompt effect [C2].

As an exploratory candidate on the MFP problems, the anthropic over openai log ratio was -0.1089, with an exact Walsh interval of -0.3105 to -0.02932 (Wilcoxon fallback) and a BH-adjusted p of 0.03516 within the per-type family of nine tests [C3]. Side by side, the primary-hypothesis status is that the interval excludes zero, and the floor label is that the point magnitude lies inside the run-to-run type floor half-width of 0.1651 (differs from the re-derivation), so the line is not distinguishable from run-to-run variation [C3]. The floor half-width of 0.1651 (differs from the re-derivation) is a tagged number that an earlier re-derivation matched and the later blind one could not estimate [C3]. Type heterogeneity for this pair was not significant, at a raw (unadjusted) p of 0.6065 (Friedman fallback), and no type-specific explanation is offered [C3].

As a second exploratory candidate on the CD problems, the anthropic over google log ratio was 0.3593, with a ninety-five percent interval of 0.141 to 0.5776 (t interval) and a BH-adjusted p of 0.03516 within the per-type family of nine tests [C4]. Side by side, the primary-hypothesis status is that the interval excludes zero, and the floor label is that the point 0.3593 lies outside the type floor half-width of 0.1651 (differs from the re-derivation) while the interval's lower edge of 0.141 lies inside it, so the line is not clearly beyond run-to-run variation (floor tagged, unconfirmed) [C4]. Type heterogeneity for this pair was not significant, at a raw (unadjusted) p of 0.09301 (Friedman fallback), and because the pooling hypothesis fails for this pair, the CD line averages variants not shown to agree and may carry the variant difference [C4].

One untested reading is that the anthropic over openai message counts, at a log ratio of -0.09053 with a ninety percent interval of -0.2918 to 0.1108, track the harness turn structure rather than how much text or reasoning each model produces, since the visible text log ratio was 1.906 [C5]. This stays a hypothesis, because the harness check and the artefact flag could not be estimated [C5].

## Limitations

This work is exploratory. It used only the exploration part of the data, which here is every unit, with no holdout, so every result is in-sample and nothing is confirmatory. A confirmatory follow-up needs new data.

The main gap is between the question and what the data could answer. The card asked about step spend, token spend and cost. The analysis could read only assistant-message counts from the message records. The harness check, the artefact flag, the HTTP request-line count, the actions-file count, censoring, the weakness hypothesis, the score gaps and Gate T are all not tested (raw store members not mounted). Gate T not tested means the deposit was not checked for billed tokens. It does not mean the tokens are absent. So this project is not a partial answer to the owner question on effort against model size, and that Track one question waits for the experiment pack.

The message count is not a measure of effort. Visible text differs strongly between anthropic and openai, and hidden reasoning in the openai model is not visible in the records. The strongest alternative, that message counts follow the harness or protocol turn structure, stays live. Non-turn rows sit mostly in the openai va cell. Removing them moves the anthropic over openai point only slightly, and that line is a point estimate without an interval.

There is one trajectory per cell, one model per vendor and only a small number of environment clusters, so intervals are wide and single trajectories carry weight. The two empty trajectories change the primary point when treated as zero. The two variants do not agree for the pairs with google, so every pooled line is averaged over two prompt protocols, variants not shown to agree. The prompt_with_tutorial variant was not analysed.

The re-derivation did not pass overall. Nineteen key numbers are tagged, including the run-to-run floor used in the per-type floor labels. The Friedman p has two values: one under common variants (lab head rule, set after re-derivation) and one under own variants (plan text reading). Neither is below the five percent level, and no claim rests on either. The omnibus permutation p was computed on complete cells only. Keeping cells with a missing vendor gives a higher value. No claim rests on it.

Conflict of interest: the analyst model is Claude, an anthropic model, and an anthropic model (claude-sonnet version four) is in the data. All three vendors in the data are reported: anthropic (claude-sonnet version four), google (gemini version two point five pro) and openai (o three).

The creators of the deposit and the full DOI are not typed in this body. The DOI is in the data register and provenance, and the creators were not found in the mounted records. The related-work sources named in Data were not fetched for this report and carry search-snippet status only.

## Discussion

Within its weak strength, the main result is consistent with anthropic and openai agents producing assistant-message counts within a factor of one and a half of each other on these problems, averaged over two prompt variants, variants not shown to agree [C1]. This is a statement about counted message rows, not about effort, tokens or cost. The per-variant lines for this pair are inconclusive. The variant differences for the pairs with google may reflect one shift in the google counts between variants. That shift could come from the prompt or from logging or harness differences in the flagged google va cell [C2]. The two per-type candidates pass correction, but the MFP one is inside the run-to-run floor and the CD one is not clearly beyond it, and that floor is a tagged, unconfirmed number. The type heterogeneity tests do not reach significance for either pair, so neither is read as a type effect [C3] [C4]. The alternative named by the claims and the critic is harness turn structure. Under a one-action-per-step protocol, message counts may simply track environment actions while visible text differs several-fold [C5]. Speculation: if that is so, message counts on this benchmark carry little information about how much a model spends. No claim holds this reading.

In plain language: the study counted how many messages each vendor's agent wrote while solving the same puzzle-like problems, and compared the counts pair by pair. The main number says that anthropic and openai agents wrote roughly the same number of messages, within the chosen margin, when the two prompt versions are averaged. It does not say that the agents worked equally hard or cost the same. The anthropic agent wrote much more visible text, and the openai agent's hidden reasoning cannot be seen. The study also could not check whether the test harness itself fixes how many messages are written.

Next test for each main claim:

Claim: [C1]
Hypothesis: the anthropic over openai assistant-message log ratio lies inside plus or minus the natural log of one and a half on problems not used here.
If correct: the ninety percent interval on new problems lies inside the bound.
If wrong: the ninety-five percent interval excludes zero with a point beyond the bound, or the interval lies outside the bound.
Route: independent dataset
Design: a new AutumnBench-style deposit with the same vendors and the one-action-per-step prompts, at least 8 environments and 24 problems, the same per-problem log ratio, environment clusters, t interval and TOST. If the raw store members of this deposit are mounted, the planned harness check should be run first as an exploratory check.

Claim: [C2]
Hypothesis: the google counts shift between the two prompt variants, so the anthropic over google and google over openai variant differences are non-zero with opposite signs.
If correct: both variant differences exclude zero in the same directions as here, and the google va cell is not truncated in the server logs.
If wrong: both variant-difference intervals lie inside the bound, or the shift disappears once truncated google cells are removed.
Route: independent dataset
Design: a deposit with both new_system_prompt variants for all three vendors, at least 8 environment clusters, the va minus vr difference per pair with a ninety percent interval, and a check of server-log parts against message rows for each vendor and variant.

Claim: [C3]
Hypothesis: on MFP problems, anthropic writes fewer assistant messages than openai, by more than the run-to-run floor.
If correct: the interval on new MFP problems excludes zero and the point lies outside an estimated run-to-run floor.
If wrong: the interval includes zero, or the point stays inside the floor.
Route: independent dataset
Design: new MFP problems with replicate runs per vendor so the floor can be estimated directly, at least 8 problems, Wilcoxon or t interval as planned, BH within the type family.

Claim: [C4]
Hypothesis: on CD problems, anthropic writes more assistant messages than google in both prompt variants.
If correct: the anthropic over google CD interval excludes zero in each variant separately.
If wrong: the interval includes zero in either variant, or the line appears in one variant only.
Route: independent dataset
Design: new CD problems with both variants, at least 8 problems, per-variant t intervals first and pooling only if the variants agree.

Claim: [C5]
Hypothesis: within va, server actions per assistant message are the same for anthropic and openai, so message counts follow the one-action-per-step turn structure.
If correct: the ninety percent interval of the log ratio of actions per message lies inside plus or minus the natural log of one and a half.
If wrong: the interval lies outside the bound, so message counts do not track actions in the same way for both vendors.
Route: independent dataset
Design: a deposit with per-problem server action logs for anthropic and openai under the same prompt, at least 8 environment clusters, the per-problem log ratio of actions over assistant messages, t interval and TOST as in the plan.

<!-- the runner appends everything below -->

## Appendix: provenance (generated by the runner)

### Numbers

| Number | Value | Run | Script sha256 | Environment | Inputs sha256 | Tag |
|---|---|---|---|---|---|---|
| falsification_stat | 0.2918431866525825 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ag_cd_ci_high | 0.5776309561871603 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ag_cd_ci_low | 0.14097006642237042 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ag_cd_log_ratio | 0.35930051130476537 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ag_cd_p_adj | 0.03515625 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ag_het_type_p | 0.09301448921066348 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ag_het_variant_p | 0.01232490831144945 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ag_het_variant_p_adj | 0.03697472493434835 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ag_va_p_adj | 0.1080620827701276 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ag_vr_p_adj | 0.17528596219269507 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ao_het_type_p | 0.6065306597126334 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ao_mfp_ci_high | -0.029322271630775165 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ao_mfp_ci_low | -0.3105364476686535 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ao_mfp_log_ratio | -0.10885816374771168 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ao_mfp_p_adj | 0.03515625 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ao_va_ci_high | 0.24740923767109618 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ao_va_ci_low | -0.500399248662273 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ao_va_log_ratio | -0.12649500549558845 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ao_vr_ci_high | 0.3106566328266903 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ao_vr_ci_low | -0.381154806620712 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ao_vr_log_ratio | -0.03524908689701084 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ci90_high | 0.11077441220804751 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ci90_low | -0.2918431866525825 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ci_high | 0.1607191991494292 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_ci_low | -0.3417879735939642 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_go_het_variant_p | 0.0045581438492807574 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_go_het_variant_p_adj | 0.027348863095684545 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_go_va_p_adj | 0.1080620827701276 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_go_vr_p_adj | 0.17528596219269507 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_log_ratio_ao | -0.0905343872222675 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_null_p_signflip | 0.4375 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h1_p_adj | 0.9567743117709103 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h3_ag_var_diff | 0.547671633245701 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h3_ag_var_diff_ci90_high | 0.857813143278012 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h3_ag_var_diff_ci90_low | 0.23753012321339007 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h3_ag_var_diff_ci_high | 0.9347593656193962 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h3_ag_var_diff_ci_low | 0.16058390087200575 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h3_ao_var_diff_ci90_high | 0.3118887315663713 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h3_ao_var_diff_ci90_low | -0.4943287491483076 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h3_go_var_diff | -0.6601057890426891 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h3_go_var_diff_ci90_high | -0.3552688455927937 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h3_go_var_diff_ci90_low | -0.9649427324925846 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h3_go_var_diff_ci_high | -0.2796386881652376 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| h3_go_var_diff_ci_low | -1.0405728899201407 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| n_h1_clusters | 8.0 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| n_h1_pairs | 24.0 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| noise_floor_hw_type | 0.16508083070378266 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | differs from the re-derivation |
| rob_chars_log_ratio_ao | 1.905630306959592 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |
| rob_log1p_ao | -0.007691824871994768 | r20261114102857-8c62c2 | 4321534ed71408dc | 9fa7c9357c55ba7a | a0613fbf2d9dfaee | none |

### Carried tags (D-037: labelled where cited, a tagged primary number supports no claim)

- gate_t_pass (run r20261114102857-8c62c2): differs from the re-derivation
- h1_friedman_p (run r20261114102857-8c62c2): differs from the re-derivation
- h1_omnibus_perm_p (run r20261114102857-8c62c2): differs from the re-derivation
- h4_n_clusters (run r20261114102857-8c62c2): differs from the re-derivation
- mfp_hash_ok (run r20261114102857-8c62c2): differs from the re-derivation
- n_h2_stable_types (run r20261114102857-8c62c2): differs from the re-derivation
- n_results_files (run r20261114102857-8c62c2): differs from the re-derivation
- n_results_rows (run r20261114102857-8c62c2): differs from the re-derivation
- n_reward_types (run r20261114102857-8c62c2): differs from the re-derivation
- noise_floor_hw_pooled (run r20261114102857-8c62c2): differs from the re-derivation
- noise_floor_hw_type (run r20261114102857-8c62c2): differs from the re-derivation
- noise_floor_hw_variant (run r20261114102857-8c62c2): differs from the re-derivation
- rep_n_pairs (run r20261114102857-8c62c2): differs from the re-derivation
- rep_rms_log (run r20261114102857-8c62c2): differs from the re-derivation
- rep_rms_log_anthropic (run r20261114102857-8c62c2): differs from the re-derivation
- rep_rms_log_ci_high (run r20261114102857-8c62c2): differs from the re-derivation
- rep_rms_log_ci_low (run r20261114102857-8c62c2): differs from the re-derivation
- rep_rms_log_google (run r20261114102857-8c62c2): differs from the re-derivation
- rep_rms_log_openai (run r20261114102857-8c62c2): differs from the re-derivation

Re-derivation attempts:

- re-derivation record 2122 of run r20261114093455-5c9813: 9 differ, 0 not re-derived (an earlier result, not the main one)
- re-derivation record 2165 of run r20261114102857-8c62c2: 7 differ, 0 not re-derived
- re-derivation record 2194 of run r20261114102857-8c62c2: 13 differ, 0 not re-derived

### Claims

| Claim | Strength | Rule | Numbers | Not re-derived | Tagged numbers |
|---|---|---|---|---|---|
| C1 | weak | min(proposed, moderate): exploratory, every cited number is a matched key number | r20261114102857-8c62c2:h1_log_ratio_ao, r20261114102857-8c62c2:h1_ci90_low, r20261114102857-8c62c2:h1_ci90_high, r20261114102857-8c62c2:falsification_stat, r20261114102857-8c62c2:h1_ci_low, r20261114102857-8c62c2:h1_ci_high, r20261114102857-8c62c2:h1_p_adj, r20261114102857-8c62c2:h1_null_p_signflip, r20261114102857-8c62c2:h1_ao_va_log_ratio, r20261114102857-8c62c2:h1_ao_va_ci_low, r20261114102857-8c62c2:h1_ao_va_ci_high, r20261114102857-8c62c2:h1_ao_vr_log_ratio, r20261114102857-8c62c2:h1_ao_vr_ci_low, r20261114102857-8c62c2:h1_ao_vr_ci_high, r20261114102857-8c62c2:h3_ao_var_diff_ci90_low, r20261114102857-8c62c2:h3_ao_var_diff_ci90_high, r20261114102857-8c62c2:rob_log1p_ao, r20261114102857-8c62c2:rob_chars_log_ratio_ao, r20261114102857-8c62c2:n_h1_clusters, r20261114102857-8c62c2:n_h1_pairs | none | none |
| C2 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261114102857-8c62c2:h3_ag_var_diff, r20261114102857-8c62c2:h3_ag_var_diff_ci90_low, r20261114102857-8c62c2:h3_ag_var_diff_ci90_high, r20261114102857-8c62c2:h3_ag_var_diff_ci_low, r20261114102857-8c62c2:h3_ag_var_diff_ci_high, r20261114102857-8c62c2:h3_go_var_diff, r20261114102857-8c62c2:h3_go_var_diff_ci90_low, r20261114102857-8c62c2:h3_go_var_diff_ci90_high, r20261114102857-8c62c2:h3_go_var_diff_ci_low, r20261114102857-8c62c2:h3_go_var_diff_ci_high, r20261114102857-8c62c2:h1_ag_het_variant_p, r20261114102857-8c62c2:h1_go_het_variant_p, r20261114102857-8c62c2:h1_ag_het_variant_p_adj, r20261114102857-8c62c2:h1_go_het_variant_p_adj, r20261114102857-8c62c2:h1_ag_va_p_adj, r20261114102857-8c62c2:h1_ag_vr_p_adj, r20261114102857-8c62c2:h1_go_va_p_adj, r20261114102857-8c62c2:h1_go_vr_p_adj | h3_ag_var_diff_ci_low, h3_ag_var_diff_ci_high, h3_go_var_diff_ci_low, h3_go_var_diff_ci_high, h1_ag_het_variant_p_adj, h1_go_het_variant_p_adj | none |
| C3 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261114102857-8c62c2:h1_ao_mfp_log_ratio, r20261114102857-8c62c2:h1_ao_mfp_ci_low, r20261114102857-8c62c2:h1_ao_mfp_ci_high, r20261114102857-8c62c2:h1_ao_mfp_p_adj, r20261114102857-8c62c2:h1_ao_het_type_p, r20261114102857-8c62c2:noise_floor_hw_type | noise_floor_hw_type | noise_floor_hw_type (differs from the re-derivation) |
| C4 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261114102857-8c62c2:h1_ag_cd_log_ratio, r20261114102857-8c62c2:h1_ag_cd_ci_low, r20261114102857-8c62c2:h1_ag_cd_ci_high, r20261114102857-8c62c2:h1_ag_cd_p_adj, r20261114102857-8c62c2:h1_ag_het_type_p, r20261114102857-8c62c2:noise_floor_hw_type | noise_floor_hw_type | noise_floor_hw_type (differs from the re-derivation) |
| C5 | weak | min(proposed, moderate): exploratory, every cited number is a matched key number | r20261114102857-8c62c2:rob_chars_log_ratio_ao, r20261114102857-8c62c2:h1_log_ratio_ao, r20261114102857-8c62c2:h1_ci90_low, r20261114102857-8c62c2:h1_ci90_high | none | none |

### Deviations from the plan

- 1.2 'Variant codes: va = the masked folder `<a>_<a>_<a>` (stage 5 reads its real name) ... A third variant folder, if found, is reported and not analysed.': The facts file shows three variants: new_system_prompt, new_system_prompt_refined and prompt_with_tutorial. Two names fit the mask shape. va is fixed by a structural rule: the variant whose name plus '_refined' equals the vr name, which gives new_system_prompt. That matches plan 1.6 ('va = new_system_prompt is likely') and card line 38. prompt_with_tutorial is counted (n_rows_not_analysed_variants) and not analysed. No values were read to make this choice.
- 1.6 / mfp_hash_ok 'maps by name to a prompt file whose MFP sha256 is 89d90a48...': If the *_mfp.txt prompt files are mounted, the script computes their sha256. If not, it uses the hashes in the dataset record [V] by file name. Both the va and the vr files must start with 89d90a48. mfp_hash_from_file records which source was used.
- 10.4 'cost_median_`<vendor>`: median cost_usd ... at the dated official price [V]': Dated official prices are fetched at a stage with web reading and are not in the sandbox. cost_median_* is therefore always NaN in this script, even on a Gate T pass. On a pass, t_log_ratio_ao_tokens is still computed from logged input plus output token numbers.
- 3.6 / 5 'Friedman test on per-problem variant-averaged ln S, blocks = problems with all 3 vendors'; omnibus permutation 'within each problem x variant': Implementation detail the plan leaves open: the variant average uses only the variants where all three vendors are non-empty, so that blocks stay paired. The permutation uses the problem x variant cells with all three vendors non-empty.
- 1.5 'If more than half the trajectories of a vendor x variant x type cell are censored, no ratio is given for that cell.': With run-level censoring, the censored trajectories are not individually known. The cell count is taken as max(run-level count, cap pile-up flags in the cell), which is a lower bound, so a cell is dropped only if it is certainly more than half censored. R4 drops only individually known censored trajectories plus cap pile-ups.
- Lab head m3: 'artefact_flag reads "coverage differs, not interpretable" and is not used': Results must be numbers. In that case artefact_flag is written as NaN (not estimable), and artefact_coverage_differs = 1 records the reason. The trajectory counts behind A_m and T_m are reported per vendor.
- 19 (i) 'If it is above 1 systematically ... set results_one_to_many = 1': 'Systematically' is not defined. The strict reading is used: results_one_to_many = 1 if any results.csv has more than one row for one Environment. No Reward is used until the lab head decides. With no results.csv mounted, it is NaN.
- n_traj_near_zero 'Number of trajectories with assistant_rows at most 2'; n_h2_stable_types: n_traj_near_zero counts non-empty trajectories with S at most 2 (empties are counted separately, matching the 'empty or near-zero' share). n_h2_stable_types is NaN when no type has Reward (Branch B, H2 not tested), not 0.
- cost_median_anthropic / cost_median_google / cost_median_openai: 'median cost_usd per trajectory ... at the dated official price [V]' (Gate T pass only): Unchanged from the first run: dated official prices cannot be fetched in the sandbox (no network), so these are written as not estimable. They apply only if Gate T passes, and with the current mount Gate T is not tested.
- h4_n_clusters: '0 if the log cannot be split per problem': Lab head ruling r20261114101909-659f0c: when no server log is mounted, the value is not estimable (NaN), not 0. The plan's 0 is kept for a log that is mounted but cannot be split per problem.

### Attempts

- analysis_script runs passed: 2
- converge runs passed: 1
- critic runs passed: 13
- critic_rederive runs passed: 3
- interpret runs failed: 3
- interpret runs passed: 2
- run_rederive runs passed: 3
- run_script runs passed: 2
- fix rounds: 16
- re-derivations (passed of all): 0 of 3

### Limitations found by the factory

- Exploratory work on the exploration part of the data only. No claim here is confirmatory.
- C1: The plan states H1 as an effect hypothesis. The result runs against the predicted direction and is reported as a TOST falsification, so the claim is worded as a null.
- C1: In-sample, no holdout (D-040). Nothing is confirmed.
- C1: Per-variant ao lines are inconclusive (va -0.126, 95% CI -0.500 to 0.247; vr -0.035, 95% CI -0.381 to 0.311; neither excludes 0). H3 for ao is inconclusive (90% CI -0.494 to 0.312 crosses the bound). No per-variant TOST was planned.
- C1: For 2 problems, d_p rests on one prompt variant only (empty trajectory in google va and openai vr). This is why R2 moves the point from -0.091 to about 0 (rob_log1p_ao -0.008). Both points stay inside ±0.405.
- C1: R6 rob_chars_log_ratio_ao = 1.906 (about 6.7x visible text). This is a visible text proxy: reasoning exposure differs by vendor, and it is not cost.
- C1: Harness or protocol turn structure is not excluded: H4, artefact_flag, R7 and R8 not tested (raw store members not mounted).
- C1: Censoring not checkable. The prompt_with_tutorial variant (7,566 rows) was not analysed (deviation record).
- C1: Re-derivation all_pass is false overall, though every key number cited here matched.
- C2: H3 was planned as a null (pooling rule). The result contradicts it for ag and go, so every pooled ag and go line carries 'averaged over two prompt protocols, variants not shown to agree'.
- C2: The stage 5 carried text that said these CIs lie 'entirely outside the bound' was wrong. The inner bounds are inside ±0.405.
- C2: The google va truncation flag rests on survey server-log part counts, not message rows (23 non-empty trajectories, median 30 rows). It cannot be checked without the raw store members.
- C2: The 95% CI numbers (h3_*_var_diff_ci_low/high) and the F4 adjusted values (h1_*_het_variant_p_adj) are not re-derived.
- C2: In-sample, 8 clusters, one model per vendor. Harness artefacts not excluded.
- C2 cites numbers that were not re-derived: h3_ag_var_diff_ci_low, h3_ag_var_diff_ci_high, h3_go_var_diff_ci_low, h3_go_var_diff_ci_high, h1_ag_het_variant_p_adj, h1_go_het_variant_p_adj
- C3: noise_floor_hw_type is a tagged number: run 1027 wrote not estimable because no prompt file was mounted, and r20261114102902 matched it. Its source is the docs hash record plus the name mapping (mfp_hash_from_file = 0).
- C3: Averaged over two prompt protocols. One trajectory per cell. In-sample.
- C3: Harness artefacts not excluded.
- C3 cites numbers that were not re-derived: noise_floor_hw_type
- C4: noise_floor_hw_type is tagged (see C3).
- C4: H3 equivalence fails for ag. The CD line averages variants that are not shown to agree and may carry the variant difference.
- C4: The google va truncation flag (survey server-log counts) is not excluded.
- C4: The AnovaRM sphericity proxy was 10.4 > 4, so the Friedman fallback was used for heterogeneity.
- C4: In-sample. Harness artefacts not excluded.
- C4 cites numbers that were not re-derived: noise_floor_hw_type
- C5: The mechanism comes from the prompt text ('Only one action is allowed per step') and background knowledge [unverified]. Hidden reasoning in the openai model is [unverified].
- C5: R6 is a visible text proxy: reasoning exposure differs by vendor, and it is not cost. It has no registered CI.
- C5: H4, artefact_flag, R7 and R8 not tested (raw store members not mounted).
- C5: In-sample.
- Exploratory carried gate (D-037): 19 key numbers differ from the blind re-derivation and 0 were not re-derived. Each is labelled where it is cited, and a tagged primary number supports no claim.
- No holdout (D-040): autumnbench-experiments has 24 units, all used for exploration, reason given: There is no README or codebook, and no people are in the data. The catalogue keeps a reader for this store key (spec sha256 d3e00faa), and the rule is to name exactly that reader and unit column. So I reuse it. A spec that adds results.csv or the server logs would be refused. It would also need othe. There is no confirmation part, so every result here is in-sample and none is confirmed. A confirmatory follow-up needs new data.
- critic at 5-analysis: No raw members were found: n_server_logs = 0, n_results_files = 0, n_actions_json_files = 0, rob_http_n_runs = 0. Plan line 23 says stage 5 reads raw members from the store by route (ii), but the access grant is only the explore part (records.tsv). Every carried stage 5 condition that needs those files is still open at the stage it names. H4, artefact_flag, censoring (n_censored_* not estimable), Reward, H2 and the gaps are all missing for this reason.
- critic at 5-analysis: main.py writes definite values for checks whose input files were absent: gate_t_pass = 0, n_reward_types = 0, n_join_unmatched_problems = 142 (every trajectory 'unmatched' because no results.csv exists), artefact_coverage_differs = 0 while A_m is not estimable. The rederiver writes not estimable for 8 of these, which accounts for 8 of the 9 mismatches. gate_t_pass = 0 reads as 'billed tokens are absent from the deposit', and it would trigger the decision 144 branch (OQ-C2 waits for the experiment pack) when Gate T was never run. 'Could not check' is being reported as 'verified absent'.
- critic at 5-analysis: Re-derivation mismatch: claimed 0.0787, derived 0.1146 (tolerance 1e-6). main.py lines 800-807 average ln S only over the variants where all 3 vendors are non-empty. The rederiver averages each vendor over its own non-empty variants. Plan line 106 ('per-problem variant-averaged ln S, blocks = problems with all 3 vendors') allows both readings. The 2 empty trajectories (google va, openai vr) produce the gap. It is a null-model context number, not a claim, and both p values are above 0.05.
- critic at 5-analysis: 222 of 229 numbers re-derive, all_pass = false. I read the code, and every remaining mismatch comes from rederive.py not being updated as the lab head ruled (r20261114101909). (1) rederive.py:425-433 averages ln S over each vendor's own non-empty variants. The ruled rule is common variants per problem (main.py:827-834), so the result is 0.1146 against 0.0787, and the planned number h1_friedman_p (tolerance 1e-6) has not been reproduced independently. (2) rederive.py:733, 772 and 952 write 0 where inputs are absent. The ruled target is not estimable. (3) gate_t_pass: the content scan sets gate = 0 and breaks (rederive.py:882-893) before the `not HAVE_LOGS -> None` guard at line 896. So it reports 'Gate T fail' when Gate T could not be run. main.py is correct on all 7 names. No decision depends on them, but the re-derivation is formally incomplete.
- critic at 5-analysis: Mandatory item 3. The only planned tests that separate vendor effort from harness turn structure (H4, artefact_flag, R7 HTTP lines, R8 actions.json) are all not estimable (raw_members_mounted = 0). The lab head recorded them as not closable with this mount. R6 rob_chars_log_ratio_ao = 1.906 (about 6.7x visible text, anthropic over openai), while message counts are within x/÷1.5. So equal message counts do not show equal effort. Under the new_system_prompt protocol ('Only one action is allowed per step'), message count may simply track the number of environment actions.
- critic at 6-claims: The claim text says the ag and go ratios "differ between the two prompt variants beyond ±0.405". Interpretation line 29 says both 90% CIs "lie entirely outside ±0.405". The numbers do not support this. ag 90% CI is 0.238 to 0.858, and its lower bound 0.238 is inside +0.405. go 90% CI is -0.965 to -0.355, and its upper bound -0.355 is inside -0.405. Both CIs exclude 0 (95% CIs 0.161 to 0.935 and -1.041 to -0.280), and neither lies inside the bound, so H3 equivalence fails. But neither shows a difference larger than x/÷1.5. The stage 5 carried condition contained the same error, and the claim copied it.
- critic at 6-claims: "google's relative count is lower in va and higher in vr" (and "reverses" in interpretation line 29) states a sign in vr that is not established. ag vr is -0.315 (95% CI -0.732 to 0.102) and go vr is +0.316 (95% CI -0.098 to 0.731). Both CIs include 0, and no per-variant line passes F3 (p_adj 0.108 to 0.175). The va side is also the cell flagged as truncated. The per-variant numbers the text relies on are not in number_refs.
- critic at 6-claims: C2 has claim_kind "null", but none of its intervals lies inside the bound. ao va 95% CI is -0.500 to 0.247, and the H3 ao 90% CI is -0.494 to 0.312. The stage 6 rule is that a null CI must lie inside the bound. The claim itself says these lines are inconclusive, so it is not a null claim. It also judges the per-variant lines against ±0.405 with 95% CIs, while the plan's TOST uses 90% CIs and no per-variant TOST was planned.
- memorisation risk medium for autumnbench-experiments: I roughly remember the benchmark and its headline result (humans beat models, task families), so score-gap readings would be re-readings. I recall no step, token or cost numbers for deposit B, so the card's main step-spend reading cannot come from memory.

### Data

- autumnbench-experiments: 17728515 version 3, licence CC-BY-4.0, store key zenodo-17728515-v3
- No holdout (D-040): autumnbench-experiments has 24 units, all used for exploration, reason given: There is no README or codebook, and no people are in the data. The catalogue keeps a reader for this store key (spec sha256 d3e00faa), and the rule is to name exactly that reader and unit column. So I reuse it. A spec that adds results.csv or the server logs would be refused. It would also need othe. There is no confirmation part, so every result here is in-sample and none is confirmed. A confirmatory follow-up needs new data.

### Environment

- {'lock_sha': '9fa7c9357c55ba7a', 'python': '3.14.8', 'bwrap': 'bubblewrap 0.13.1'}

### Denominator

- numbers registered: 745
- script runs: 5
- claims current: 5
- numbers used: 49

### Cost (USD at list price)

- adjudicator: 0.299
- analyst: 7.293
- convergence: 0.935
- critic: 15.585
- data_engineer: 2.414
- interpreter: 5.411
- lab_head: 2.67
- memorisation_checker: 0.137
- novelty_searcher: 0.577
- reviewer_primed: 0.533
- reviewer_unprimed: 0.382
- runner: 0
- writer: 2.727
- total: 38.963

### Owner and builder decisions on this project

- decision 196: task 1044 hold -> queued: interpret check now accepts run-qualified refs (7913a88)
- decision 197: Task 1044 (interpret) is on hold: claim C1 cites numbers that no script registered: ['r20261114102857-8c62c2:h1_log_rati: other: fixed ref check, requeued (Factory bug: check compared run:name refs to
