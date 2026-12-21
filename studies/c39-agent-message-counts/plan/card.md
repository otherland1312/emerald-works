# C39: On AutumnBench Experiments (deposit B, DOI 10.5281/zenodo.17728515), by challenge type, a descriptive cross-vendor reading of observed step and token spend and, only if billed tokens are logged, cost per problem at dated official prices, with the paired score gap shown as context only (exploratory)

Origin: OQ-C2, Track 1 item C2. Revision of C38 under a new id, answering critic r20261104110409 (REVISE, 2 major, 6 minor) and lab head r20261104110559. C38, C37 and C35 are not edited. Analyst model: Claude (Opus 5.5). Exploratory phase; nothing here is a confirmatory result.

Owner decision D-042, as relayed in the runner input of run r20261104110104 and repeated by lab head r20261104110559: "C37 is dropped, deposit A cannot answer it. Write a new exploratory card for OQ-C2 (weaker model with more effort against a stronger model, price-matched, by problem type) on deposit B, zenodo 17728515 ..." [relayed; the record is not in the worktree, I searched for "D-042" and found it only in cards/C38.md]. Decisions 59 and 78 are also relayed only (see Data). The minor "quote the records" stays open until the records are visible to a synthesizer; it must be closed before stage 3.

## What changed against C38
- Major 1 (Gate T fallback): rewritten. Without billed tokens or a cost field in the logs, C39 reports no token ratio, no cost and no break-even curve. It then reports only step counts and a visible-text proxy in characters. No tokenizer is used, and no vendor token-counting API is called (that would be outward contact).
- Major 2 (fit): the question is renamed. It no longer promises a price-matched "weaker model with more effort" answer. It is a descriptive spend and dated-cost reading by type, with d as context only. Whether this counts as an answer to OQ-C2 is put to the owner (Owner question below). Cost lines that match the paper's Figure 4 count as re-readings.
- Minors: "original" variant labelled "prompt not verifiable"; MFP noise floor gets a setup caveat and an interval; reason for the 5-point tie threshold and a stability rule with the list-price label as fallback; shared_subjects with C36 stated; decision quotes marked as relayed; project mapping to labC-c35.

## Owner question (must be answered before stage 2; raised by lab head r20261104110559)
Does this reading count as an answer to OQ-C2 under D-042? In it, "effort" means observed spend (steps, and tokens if billed), not a vendor effort setting, and "weaker" means a leave-one-type-out score label, or list price if that label is unstable.
- (a) yes, as a partial, descriptive answer;
- (b) no: C39 is dropped and OQ-C2 Track 1 closes with "no eligible deposit supports it";
- (c) yes, but only if Gate T finds billed tokens; on Gate T failure the card is dropped.
Recommendation: (c). On the fallback branch the card gives only steps and score context, which says little about price and nothing the owner can use to run agents more cheaply. Under (a), the fallback branch still runs and is labelled "score-and-steps part only".

## Question
Deposit B holds runs of reasoning models from different vendors on the same 24 problems (8 environments x 3 challenge types: change detection CD, masked-frame prediction MFP, planning) under several system-prompt variants. For each model pair present and each challenge type, describe:
1. Steps per problem for each model, and the step ratio within the pair.
2. Only if Gate T passes: billed tokens per problem (input, output, reasoning), the token ratio, mean cost per problem at official vendor prices of a named date, and the break-even price-ratio curve.
3. As context only: the paired score gap d (lower-labelled model minus higher-labelled model), with its interval.
The pair label ("weaker"/"stronger") uses no score from the type being read (rule below).

Allowed wording: "in this exploratory sample, on type T, model W took X times the steps of model S [and, Gate T pass only, used Y times the billed tokens and cost Z times as much at prices of date D]; the score gap was d points (interval ...), shown as context". On the fallback branch add: "visible text proxy, reasoning exposure differs by vendor, not cost".
Not allowed: "W beats S", "more effort makes W as good as S", "use W for T", "W is cheaper" on the fallback branch, any vendor ranking, any causal wording.

## Fit and limits
- Fits charter item C2 and its novelty room on cross-vendor comparison at published prices [V, charter text in context]. Fit is partial, and the owner decides whether it is enough (Owner question).
- Effort is an outcome, not a lever. No vendor effort setting is known to vary within a model in B. If `run_no_server.log` logs effort fields (reasoning effort, thinking budget, max tokens), they are reported per model as setup facts, not used as a factor.
- Reverse direction is expected: a problem that is hard for a model can make it spend more steps. Spend and score are two descriptions of the same runs, not a dose and a response.
- Samples and retries are out of scope: one trajectory per model x type x environment x variant is the likely layout [inference from verify r20261101190724 row 5, and the paper's "a single trajectory completion per problem", verify C25-C28 row 14 [V]].

## Data
- Deposit B: "AutumnBench Experiments", DOI 10.5281/zenodo.17728515, version 3, experiments.zip 90,352,275 bytes, plus nine system-prompt text files [V, catalogue `data/catalogue/C30-zen-17728515.json`, as read for C38; not re-read this run]. Licence CC BY 4.0 [V, catalogue]. Commercial use allowed with attribution. Under 2 GB. `research_only: false`. Analysis only, never training.
- Opening B: decision 59, relayed by lab head r20261101191440: "D1: yes, all three (zenodo 17662893, 17728515, 23589126 v3, CC BY 4.0) may be opened at the analysis stage under the normal split rules." [relayed]. Decision 78, relayed: the 200-member listing cap is "noted as a small factory change, until then read G0d at the analysis stage." [relayed]. No download in this phase.
- Visible listing (first 200 members only): folders for anthropic/claude-sonnet-4 and google/gemini-2.5-pro under `new_system_prompt`; per cell `actions.json`, `assistant_messages.json`, `history.json`, `scratchpad_final.txt`, `thoughts.json` (missing for gemini-2.5-pro CD 27VWC, 4CKC2, 4T8TR), `user_messages.json`; per type `results.csv` and `run_no_server.log` [V, catalogue, per C38 and critic r20261104110409]. 8 environments.
- Paper (arXiv 2510.19788v3): Table E.1 rows "claude-4-sonnet", "gemini-2.5-pro", "o3"; columns include "original" [V, verify C25-C28 row 5]. "No token counts are mentioned. Cost appears only as 'Cost (USD)' in Figure 4" [V, verify C25-C28 row 14]. B's Zenodo page has "no mention of configuration settings, token counts or context windows" [V, verify C25-C28 row 4]. So the Gate T fallback is the likely branch.
- No human rows expected; any human row is excluded and counted. Personal identifiers are not analysed. Public problem text is allowed.

## Split and sample
- C39 uses the exploratory part of B already drawn for C33/C36 (environment as unit, all models, types and variants of an environment on one side) and never reads a holdout environment. Split fraction unknown to me [unverified]; on a half split, 4 environments, so 4 problems per type and 12 pooled.
- Shared subjects: C39 and C36 use the same exploratory environments of B. Flag as shared_subjects at stage 7. Neither card can corroborate the other, and the noise floor below, if C36 uses it, is not independent of C36.
- All gates are counted on the exploratory part.
- Releasing the full B (giving up C33's holdout on B) is an owner call; the card does not assume it.

## Gates (read at the analysis stage, in order)
- Gate M (models): at least 2 models with runs on the same problems under the same variant. Else drop: "Gate M: no pair".
- Gate S (scores): a per-problem score per model x type x variant in `results.csv`, scaled 0 to 100 (MFP and planning binary, CD graded [per C27 verify, not re-checked]).
- Gate R (same setup): hash checks only for the three variants that have deposited prompt files (3 variants x 3 types = 9 files [V, critic r20261104110409]). Any pair under "original" is labelled "prompt not verifiable". Harness fields in `run_no_server.log` (max tokens, thinking budget, retries, effort) are read and reported per model. A setup difference beyond the model gives the label "setup differs: ..."; unreadable setup gives "same setup not verifiable".
- Gate T (billed tokens): per-call billed input, output and reasoning tokens, or a cost field, in the logs (for example usage blocks inside `history.json` or `run_no_server.log`).
  - Pass, for both models of a pair: token ratios, cost per problem at dated prices, cost per score point and the break-even curve are reported for that pair.
  - Fail, for either model of a pair: no token ratio, no cost, no break-even curve for that pair. Reported: step counts and visible-text length in characters of the assistant message and thoughts files, labelled "visible text proxy, reasoning exposure differs by vendor, not cost". No tokenizer is applied. The reason: vendors expose reasoning differently (none for o3 if present; possibly summaries for Claude 4 and Gemini 2.5 [unverified, background knowledge per critic]; missing thoughts.json in three Gemini CD cells), so no tokenizer would fix the bias. Under this branch the card answers only the score-and-steps part of OQ-C2, and if the owner chose (c) the card is dropped.
- Gate P (pairs): at least 8 exploratory problems with both models of a pair for a pooled line. Per-type lines are always "descriptive, n problems".

## Weakness label (leave-one-type-out, with fallback)
- For type T and a pair, the score label "weaker" goes to the model with the lower mean score on the other two types (same exploratory part, all verifiable variants). T's own scores are never used.
- Tie threshold 5 points. Reason: on a half split the other two types hold about 8 problems, so one binary problem flip moves a model's mean by about 12.5 points. A gap under 5 points is less than half of one flip and can only come from graded CD fractions, so it is treated as no difference. This is a convention, not a sourced value.
- Stability: report the share of cluster-bootstrap resamples (over problems, 2,000) that give the same label. If that share is under 80% for a type, the list-price label becomes primary for that type and the score label is shown beside it.
- List-price label: the model with the lower official list price per output token at the named price date. If a model has no current price (see Prices), the pair has no list-price label and is reported unlabelled.
- Both labels are fixed before any type-level score is read.

## Analysis (all descriptive)
- Unit: problem x variant, paired across the two models; pairs formed within a variant, results also shown per variant. Intervals from a cluster bootstrap over problems (2,000 resamples). With 4 to 12 clusters, intervals are rough and every output says so.
- Per pair and type: step ratio with interval; d with interval as context; on Gate T pass also token ratios, cost per problem, cost per score point and the break-even curve (output price ratio at which mean cost per problem is equal, over a grid of input price ratios; the equal-ratio reading labelled as an assumption).
- MFP replicate pair (secondary, only if both identical-prompt MFP folders exist; default and refined MFP prompts share sha256 89d90a48...58469 [V, catalogue lines 233 and 258, per critic]): per model, the share of MFP problems where the two runs disagree, and the step ratio between them (token ratio only on Gate T pass), each with an interval. Label: "same prompt file, other setup per Gate R". With about 4 MFP problems per model this floor is itself very noisy. A d or ratio is called "within run-to-run noise" only with the floor's interval stated beside it.
- Number of lines shown is stated (up to 3 pairs x (3 types + pooled) = 12). No multiplicity correction is used as a decision rule, because nothing is decided.

## Prices (Gate T pass only)
- Source: vendors' official price pages, fetched and dated at the analysis stage, each price [V] with quote and fetch date (decision 69, relayed: "C31 price source: the vendors' official price pages, dated, each price tagged [V]."). Fetching a public price page at the analysis stage is reading, not contact; if the runner treats it as outward contact, prices are left out and only the break-even curve is given.
- Missing model on the price page: break-even curve only, no USD line.
- Tiered prices: tier applied per call from billed prompt tokens; rule stated.
- Wording: "at prices of date D, not at the prices the authors paid".

## Power (rough, binary approximation [inference])
- d: SE about sqrt(p_disc)/sqrt(n), p_disc 0.40 assumed. 12 problems pooled: 95% half-width about 36 points; 4 per type: about 60 points, uninformative alone, hence context only. Full B: about 25 points.
- Step or token ratio: with 12 clusters and a per-problem log-ratio SD of 0.7 [assumption], the 95% interval is about x/÷1.5, so ratios above about 1.5 to 2 pooled would be distinguishable from 1. Per type (4 clusters) only ratios above about 3 would be.
- A null on d is expected and is not "no gap".

## Conflict of interest and memorisation
- Analyst model: Claude (Opus 5.5). claude-sonnet-4 (Anthropic) is in B. Every vendor in B is reported, every line names both models, no vendor is ranked.
- Table E.1, Figure 4 (score against "Cost (USD)" per problem [V, novelty note line 259]) and published prices count as known to the analyst model. A per-model score matching Table E.1, and any cost-per-problem line matching Figure 4 to its reading precision, is a re-reading, not a finding. New are only paired step lines by type, billed-token lines if Gate T passes, the dated-price break-even curve, the leave-one-type-out label and the noise floor.

## Novelty
Unchecked for C39 as a card; partly novel. Gap: no reanalysis of B's logs found ("no reanalysis found", `notes/novelty/labC.md` line 113; "Not found: ... any cost reanalysis of AutumnBench", line 51, both as cited by C38 and checked by critic r20261104110409). Close prior work: the paper's Figure 4 (score against cost, overlaps the cost part); HAL cost-accuracy across models (2510.11977 [S]); CORE-Bench (2409.11363 [S]); 2610.19345 [V abstract per novelty note]; AgentFloor (2605.00334 [S]). Cross-vendor cost comparison itself is not new.

## Cost
About 120k tokens and 3 to 4 agent hours after the gates are read; plus about 0.5 hour for price pages on the Gate T pass branch.

## Unblocks
Either a dated cross-vendor spend reading for OQ-C2 on a multi-step task by the benchmark's own types, or a documented close of OQ-C2 Track 1 ("no eligible deposit supports a price-matched reading"). Also a run-to-run noise floor on B (with the shared_subjects caveat).

## Project
Attach to labC-c35, which lost its working card when C37 was dropped. Do not open a third project. Runner or owner action.

## Status
Tier 1 (mechanical: steps, tokens, prices, curve). Mode: exploratory. No new human data. No causal claim; causal verdict on the underlying owner question: plausible but not tested.
