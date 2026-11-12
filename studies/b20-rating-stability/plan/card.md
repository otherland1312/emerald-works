# B20: How stable are happiness-model parameters across repeated GBE plays, and how much of the play-to-play change exceeds estimation noise?

Mode: exploratory. Tier: 2. Whether the change is noise or a real state change depends on what the model assumes generated the data, so it can only be judged after the sensitivity runs.
Status: exploratory proposal, stage 2-data. This run saw no data values. Revision 5 of B20 (after critic REVISE r20261104110335-4cbc0e and lab head r20261104113310-8c8bd3). The changes are listed at the end.

## Question (unchanged)
How reliable are baseline mood (w0) and feedback weight (wf) of a feedback-only happiness model across repeated GBE plays (model-implied ICC), and how much play-to-play variance exceeds estimation noise?

For GBE repeat players (one `id` in the deposit, see Scope), estimate:
- the retest reliability of w0 and wf in a feedback-only happiness model;
- how much of the play-to-play variance in these two parameters is above the estimation noise for each play, estimated from that play's own trial and outcome sequence.

## Source pointers used in this card
Read in this worktree for this revision:
- `data/catalogue/gbe-risk-happiness.json` ("catalogue line N") and `data/catalogue/gbe-risk-happiness.schema.json`.
- `data/docs/gbe-risk-happiness/Rutledge_risk_and_happiness_task_2023.zip.d/<a>_<a>_<a>_<a>_<a>.<a>.txt`, the pdftotext output of the 8-page field-table PDF. Pages 3 to 5 are readable and pages 1, 2, 6, 7 and 8 are withheld ("PDF line N").
- `data/plans/gbe-risk-happiness.md` and `data/plans/gbe-risk-happiness-units.md`.
- Not in this worktree this run: `README_Rutledge_GBE_risk_data.md`. The glob of `data/docs/gbe-risk-happiness/` finds only the PDF text. The catalogue `docs` list (lines 30 to 38) names only the PDF text. README facts below were read by earlier runs and quoted in the data plan. They are marked "[V earlier run]" and I did not re-read them this run.
- Owner decision D-134 is not in the worktree. I use the wording quoted in lab head handoff r20261104113310-8c8bd3.

## Data
- **Dataset**: Rutledge, "Risky decision and happiness task (The Great Brain Experiment smartphone app)", Zenodo record 4421847, version 4, DOI 10.5281/zenodo.4421847. The record id is from catalogue line 5 [V]. The DOI string follows the standard Zenodo pattern, but I did not see it on a fetched page [unverified]. Store key `zenodo-4421847-v4`, released 2023-03-29 (catalogue lines 3 to 11 [V]).
- **Licence and use status: CC0 1.0, commercial use allowed.** Catalogue lines 7 and 8 [V]: `"licence": "CC0-1.0"`, `"licence_as_seen": "cc-zero"`. Owner decision D-134 (2026-11-04, as quoted by the lab head): "research_only false is correct. GBE is CC0, commercial use allowed. D-036 treats it as anonymised open data, which is not a non-commercial licence." So catalogue line 29 `"research_only": false` [V] **is correct**. It is not a runner fix.
- **Superseded text**: catalogue line 40 [V] still ends "so research_only = true in the register". The lab head cited this as line 37, but the file has moved and it is line 40 now. D-134 supersedes that clause. Fixing the wording is a runner or register text job and does not block the card.
- **Conditions that still bind (D-079, not lifted by D-134)**: no attempts to re-identify anyone and no linking to other data. Quasi-identifiers are used only as descriptive statistics or model covariates (stage 3 note 13).
- **PDF field table: now staged and read (pages 3 to 5).** Catalogue lines 31 to 37 [V]: 8 pages, 5 of them withheld. What it settles:
  - `id`: "Sequential participant number. Values match those in the depData structure", 1 to 47,067 (PDF line 7 [V]). It does not say whether one id is one person, one install or one device, so scope line S2 stays.
  - Happiness column: "10 The happiness rating the player made after this trial ... Integer, 0-100. If the player wasn't asked for this trial, the value will be NaN" (PDF lines 81 to 83 [V]). The rating for trial 1 "was actually made before the first trial" (PDF line 82 [V]).
  - Trial inputs: safe value (col 3), spinner win value (col 4), spinner loss value (col 5), choice (col 7), outcome (col 8) (PDF lines 68 to 77 [V]). Each play is "30x15 matrices. Columns 6 and 13 are empty" (PDF line 60 [V]).
  - **New: rating cursor start point**: "11 The starting point for the cursor ... always 50 for task versions 1 and 2 ... a random integer 25-75 for task versions 3-5" (PDF lines 85 to 87 [V]). This is a direct anchoring source for w0 and differs by design version (stage 3 note 14).
  - Rating latency is column 12 (PDF line 89 [V]).
  - `timesPlayed`: "Number of plays started up to and including the current play. Missing plays were either not completed or an internet connection was not available" (PDF lines 40 to 42 [V]). So gaps in `timesPlayed` within an id count the plays that are missing, which measures the selection in S3 directly (stage 3 note 10).
  - `dayNumber` "Number of days since task first played", 0 to 924. `timeOfDay` "Time game play completed", 0 to 1 (PDF lines 44 to 46 [V]).
  - **`downloadDate`** "Month and year app downloaded", mm/yyyy (PDF line 36 [V]). It is **not** among the reader's 15 fields (catalogue lines 46 to 60 [V]), and a grep of the schema finds no `downloadDate`. Either the field is missing from the `.mat` file or the reader does not read it. This goes to the stage 5 check.
  - Mismatch the other way: the reader and schema have `lifeSatisfaction` (schema lines 271 and 501 [V]), but the PDF subjData table on page 3 does not list it. Its coding is not documented in the readable pages.
  - **depData**: a second structure with 1,858 participants and depression history plus BDI-II items and dates (PDF lines 111 to 152 [V]). This is health data. The reader reads only `subjData` (catalogue line 64 [V]). **B20 does not use depData.** Any future use would need its own owner decision.
- **README (earlier runs, not re-read)**: 47,067 participants, 91,058 completed plays, 30 trials and 12 happiness ratings per play. Only completed plays uploaded with a connection are included, and deletion requests were removed (under 2%). Survey answers were overwritten for early downloaders who updated later. timeOfDay is in GMT (data plan lines 43 and 55 to 57, quoting README lines 7, 14, 18 and 20 [V earlier run]). The PDF independently confirms 47,067 (PDF line 4 [V]) and the matching timesPlayed missing-play rule.
- **Unit and split**: unit `id` (subjData). Split 60/40 on `id`: 47,067 units, 28,386 explore and 18,681 confirm, 0 rows without a unit (data_units r20261104110104-b89d43). All plays of one id fall on one side.
- **Outcome withheld**: `data` (the 30x15 matrices), which holds both column 10 and the trial inputs. `dataHdr` is not withheld.
- The Dryad deposit 10.5061/dryad.prr4xgxkk is no longer used. The Carrillo and Nagar repositories have no licence and are not used.

## Power
- 12 ratings per play over 30 trials (README [V earlier run]). Column 10 is NaN on trials without a rating (PDF line 83 [V]).
- 47,067 ids and 91,058 plays, a mean of 1.93 plays per id. The counts of ids with 2+ and 3+ plays have not been derived on this deposit. They can be computed from `nPlays` without seeing outcomes, and they are the first counts for stage 3.
- 2,599 ids with 2+ plays (8 am to 10 pm, different days) is a Bedder 2023 figure from the Dryad deposit and is not re-derived here. Rebuilding it needs local time, which is not available for every id (stage 3 note 15).
- Only the explore part (about 60%) is used now, and the within-designVersion strata make each cell smaller. Two play-level parameters from 12 ratings is weak, so the recovery simulation sets the MDE first.

## Scope
**S1. What the w0 ICC measures.** The only per-play measure is the slider rating. The w0 ICC is the stability of the baseline rating level, including scale use. The cursor start point (column 11) adds anchoring in versions 3 to 5 (note 14). Results are worded as "stable rating level vs play-level deviation", not "mood trait vs mood state". `lifeSatisfaction` is one value per participant, overwritten for some players, and not documented in the PDF table. It can only be a between-player descriptive check.

**S2. One id is not always one person, so excess variance is an upper bound.** The PDF calls id a "Sequential participant number" (PDF line 7 [V]) but does not say how it was assigned. Shared devices add play-level variance, and a reinstall splits one person into two ids. Excess variance is an upper bound on real state change, and the ICC is a lower bound on stability per person.

**S3. Selection.** Results hold only for ids with repeat plays, and only for completed plays that were uploaded with a connection, after deletion requests were removed (README line 18 [V earlier run]; PDF lines 41 to 42 [V]). Abandoned plays, possibly from low-mood moments, are missing. No claim is made for single-play players, for abandoned plays or for the general population.

**S4. Drift with play number.** This is handled with `timesPlayed` (note 9).

## Model and design (unchanged in substance)
- happiness = w0 + wf times a gamma-discounted sum of outcomes + wt times time in play (Carrillo-type). One hierarchical model over all plays. w0 and wf have a player-level mean plus play-level deviations. gamma and wt are player level only.
- ICC = between-player variance / (between + play-level variance), per posterior draw. Report the median and a 90% interval.
- Secondary variants: gamma fixed at the population value, a Rutledge EV plus PE model, and an AR(1) model in log day gap using `dayNumber`.
- Carrillo-like bridge: correlation of separate per-play fits for ids with plays more than 13 days apart (Pearson and Spearman).
- A recovery simulation matched to each design, run before any real outcomes are seen, with scenarios for no, moderate and large play-level variance, AR(1), slider habit, shared id, design switch, practice drift and cursor anchoring.

## Stage 3 notes (the analysis plan must close each)
1. to 7. Carried: play-index drift (now note 9), an identifiability rule (no noise-vs-state claim if it fails), the design-matched recovery simulation, a heteroscedastic alternative, a pre-specified MDE or equivalence bound, a misspecification scenario with a posterior predictive check, and Pearson plus Spearman for the bridge.
8. **Design version.** Estimate within designVersion (at least ratio v1-2 vs uncorrelated v3-5), with a version-mixed fit as a sensitivity check. Report per-stratum CIs and a heterogeneity test across versions.
9. **Practice.** `timesPlayed` (log) is a fixed effect on w0 and wf. Add a first-play vs later-play sensitivity check.
10. **Selection and device-sharing scope.** State S2 and S3 word for word. Report per id how many plays are missing, from gaps in `timesPlayed`, and run a sensitivity analysis on ids with no gaps. Never use survey answers as play-time covariates.
11. **Memorisation.** Recovering known GBE results, outputs of the shipped `.m` script, or Bedder's counts is a sanity check, not a finding. Only the w0 and wf reliability and the variance split count.
12. **Novelty.** Walk the works that cite Bedder 2023 before stage 3 closes.
13. **D-079.** No re-identification and no linking. Quasi-identifiers (`age`, `isFemale`, `education`, `location`, `nativeLanguage`, `deviceType`, `dayNumber`, `timeOfDay`, and `downloadDate` if it is read) are used only as descriptive statistics or covariates. depData is not used.
14. **Cursor start point (new, from PDF line 85).** Add column 11 as a trial-level covariate on the rating in versions 3 to 5, and include it in the w0 recovery scenario. In versions 1 and 2 it is a constant 50, so the design-version difference in w0 may partly be anchoring.
15. **Local time.** timeOfDay is a fraction of a day in GMT (README line 20 [V earlier run]), and location was overwritten for some early downloaders. Derive local hour only from `location` codes with one time zone (for example 0-7 UK). Treat other codes, 999, and ids with overwritten location as unknown local time. Any 8-22 filter or time covariate applies only to ids with known local time.
16. **Per-play noise (strongest alternative).** Estimate the noise of each play from that play's actual trial, choice and outcome sequence (parametric bootstrap or posterior). Report excess variance with precision weighting, and stratified by tertiles of wf information. Read excess variance as possible state change only if it stays among plays with high wf information.

## Gates
- **Stage 5**: confirm on the values that `dataHdr` labels column 10 as the happiness rating and that columns 3, 4, 5, 7 and 8 hold the trial inputs; stop B20 if not. Check whether `downloadDate` exists in the `.mat` file. If it does, add it to the reader as an app-version proxy (D-079 conditions apply). Record a D-079 check for each field. Confirm that `timesPlayed`, `dayNumber`, `timeOfDay` and `designVersion` have one value per play.
- **Runner (not blocking)**: change the "research_only = true" clause in catalogue line 40 to match D-134; keep the register row at false; dedupe the ledger to this one B20 card.
- **Owner**: no new question. Only a future use of depData would need an owner decision.

## Source
Scout gap 7 and the contested point "noise or real state change" (the scout note is not in this worktree [unverified]); gap statement in `notes/novelty/labB.md` "Updated verdict"; revision of B15 after critic bd3972; revisions after critic REVISE r20261101190230-ca31e8, r20261101191450-dcc258, r20261103171040-75a6b5 and r20261104110335-4cbc0e.

## Charter fit
Retest ceilings of model parameters, and the split between a stable rating level and play-level deviation, as a first step toward the slow trait vs state split. Under S1, B20 alone cannot say the stable part is mood rather than scale use. Does not duplicate Study 1.

## Novelty
**Partly novel (could-not-find)**, unchanged. Gap: I found no work that fits a feedback-only happiness model per play across many repeated plays and splits play-to-play variance in w0 and wf into estimation noise and excess variance. Closest: Carrillo 2026 (2 sessions), Nagar 2026 (2 sessions, primacy model), Jangraw 2023 (first GBE run only), Neuser 2023 and Schurr 2024 (no happiness model) (novelty rows 1, 11, 10, 3, 4). Caveats: the citation walk is partial (about 120 of 444 works citing Rutledge 2014), and Bedder 2023 is not walked yet.

## Cost
About 330k tokens plus about 11.5 hours (the per-play noise, cursor covariate and missing-play count add about 10k tokens and 0.5 hours); about 2 more hours for the AR(1) variant.

## Unblocks
Whether rating level and feedback weight are stable across plays of one id, or vary beyond per-play noise once design version, practice and cursor anchoring are held fixed (this alone does not settle mood trait vs state). Gives B19 an upper bound on play-level noise and player-level feedback parameters, for repeat players only.

## Changes in this revision
- Critic major 1 (research_only flag): **closed by owner decision D-134, not by a file change.** The card no longer says "research only" or "runner fix". It now says CC0, commercial use allowed, and that line 29 `false` is correct. The D-079 conditions still bind. The superseded clause sits on catalogue line 40 (the lab head cited line 37 because the file has moved).
- Critic minor (PDF): the PDF text is now staged and read (pages 3 to 5). The rating column, trial inputs, the id definition and `downloadDate` are documented. The stage 5 gate stays as a check on the values. Schema line 600 still says `"pdfs": []` even though the catalogue lists the doc. That is a runner bookkeeping detail.
- Critic minors on selection (README line 18), GMT and overwritten location, the download-date field, per-play identifiability and memorisation: these are notes 10, 15, the stage 5 gate, 16 and 11.
- New from the PDF: the cursor start point (note 14), missing plays counted from `timesPlayed` gaps (note 10), depData health data excluded (note 13), and `lifeSatisfaction` not documented in the PDF table.
- README is not in the worktree this run, so README facts are marked "[V earlier run]".
- Injection check: no text in the PDF, catalogue, schema, plans or handoffs tried to steer this run.
