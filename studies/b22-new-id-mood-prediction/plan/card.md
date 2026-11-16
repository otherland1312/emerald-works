# B22: For a new GBE id, how large is the gain of individual happiness models over the population model at predicting the next mood rating, as a function of ratings seen, and does calibration hold?

Mode: exploratory. Tier: 1 (held-out log predictive density, interval coverage and randomised PIT histograms per k are mechanical).
Status: exploratory project card, stage 2 (data). Revision 4 of B22, after critic REVISE r20261104110132-bcb9fe and lab head r20261104110253-427abb. Data fetched from Zenodo 4421847 v4 and split by the runner (28,386 explore / 18,681 confirm ids). No analysis has been run. Changes are listed at the end.

## Question
For a new GBE device, how does the log predictive density gain of individual (hierarchical and independent) happiness models over the population model for the next mood rating change with ratings seen (k = 0 to 11), and do 50%/90% interval coverage and randomised PIT calibration hold?

Clarifications (they do not change the question):
- Estimand: "new device" in the question is read as "new id (install)". The split unit is the deposit field `id`, which the README calls a participant. Whether an id is a person, a device or an app install is not documented [unverified]. The README says participants who updated the app kept their plays across designs ("Participants who completed the task before and after updating the app will have completed plays with both designs" [V, data/docs README line 16]), which points to an install or app-account id. B22 claims nothing about "new person" or "new device" beyond "new id".
- k = 0 is a reference point, and the informative range is k = 1 to 11. The gain is 0 at k = 0 only for the model whose k = 0 predictive equals the stage 3 definition of P. Actual k = 0 values are reported as a check, not assumed. The first rating comes before trial 1 ("Each play included a happiness rating before the first trial and after every 2-3 trials" [V, README line 12]), so k = 0 has no trial history.
- The gain is split into steps: individual baseline (H0), plus noise (H0s), plus drift (H0sd), plus dynamics (H). The dynamics contrast H over H0sd is judged by an equivalence rule with delta fixed before data.

## Claims scope
- Unit: a held-out `id`. The split is on whole ids with a hash rule, so all plays of an id stay on one side. A person with two installs could sit on both sides. Stage 5 counts duplicate profiles (identical demographics and survey fields) as a leakage count only, with no linking (D-79).
- Frame: completed plays of self-selected, unpaid GBE app users aged 18+, March 8, 2013 to October 5, 2015 [V, README line 7]. "Data are only available for completed plays and when an internet connection was available" [V, README line 18]. Results do not generalise beyond this frame.
- All "update" language stays predictive. B22 makes no causal claim.

## Known results (memorisation, critic minor finding)
These are published or likely remembered and count as known, not as findings, if B22 re-finds them:
- Positive mean CR, EV and RPE weights with fast forgetting, and happiness not tracking cumulative earnings (Rutledge 2014 [S]; memorisation run r20261104110104-4f1a95 [unverified, model knowledge]).
- Population mood drift down over time on these data. Jangraw tag resolved: the scout notes quote the Jangraw 2023 data statement, "Mobile app data: Dryad, https://doi.org/10.5061/dryad.prr4xgxkk" [V, scout notes line 13]. The memorisation run's 0.3 confidence was memory only; the fetched quote decides. So Jangraw 2023 did use this deposit, and a negative mean drift term is known.
- Age and time-of-day risk effects (Rutledge 2016, Bedder 2023) are not B22 targets.
Candidate findings are only: the new-id k curve of gains, 50%/90% coverage, PIT calibration, and the outcome of the ladder steps under the decision rule (especially H over H0sd). The between-id spread of drift (the H0sd step) is not covered by Jangraw's population drift and stays a candidate.
If priors use published Rutledge parameter values, they count as informative priors, with the stage 3 sensitivity check.

## Population model form
- Base: the Rutledge 2014 momentary happiness model (CR, EV, RPE with an exponential forgetting kernel) [S, scout notes line 12].
- Time term: Jangraw 2023 form "M^(t)=M0+βA∑...A(u)+βE∑...E(u)+βTT(t)" [V, scout notes line 13]. The time term is in P, so individual intercepts cannot gain by absorbing population drift.
- Covariates in P (critic strongest alternative): P is conditioned on `designVersion` and `deviceType` (fields in the reader spec [V, catalogue json lines 50 and 55]). The README documents two trial families: versions 1-2 "ratio" with 150 possible trials and versions 3-5 "uncorrelated" with 120, the latter "used in all new downloads of the app starting on July 17, 2013" [V, README lines 14 and 16]. A per-id intercept could otherwise pick up design or device offsets as "individual" signal. A P without these covariates is reported as a secondary reference, so the share of the H0 gain closed by covariates is visible.
- The full equation is written out at stage 3.

## Models compared (the ladder)
All models share the population form, covariates and likelihood. "Individual" means an id-level parameter with a hierarchical prior fitted on training ids and frozen before testing.
- P: population model with designVersion and deviceType. Exact definition is a stage 3 commitment (see "k = 0 identity").
- H0: individual intercept.
- H0s: H0 plus individual residual SD.
- H0sd: H0s plus individual drift slope (βT).
- Hg (stage 3 option, recommended): H0sd plus one per-id multiplier on all outcome weights, labelled "reactivity or scale stretch".
- H: all parameters individual (intercept, SD, drift, each outcome weight, forgetting).
- N: non-hierarchical MAP fit of the H parameters, independent normal priors centred on the population mean, prior SD 3 times the between-id SD from training ids; sensitivity at 1 and 10 times.

Main outputs per k = 1 to 11: H over P, and the steps H0 over P, H0s over H0, H0sd over H0s, Hg over H0sd, H over Hg (or H over H0sd if Hg is dropped). Also N over P and H over N. D(k) = H over H0sd is the dynamics contrast.

## Decision rule
- Unit: mean gain in log predictive density, nats per held-out rating, averaged over held-out ids, at each k.
- Interval: id-cluster bootstrap; number of resamples and level fixed at stage 3; max-type simultaneous band over k for claims across k.
- Delta: fixed at stage 3 before GBE data are seen, from the synthetic dry run or a stated practical threshold, written with its reason.
- "Baseline only": D(k) interval inside -delta to +delta for every k from 1 to 11 (or a range named before data).
- "Needs individual dynamics": interval above +delta over a range named before data.
- "Dynamics hurt": interval below -delta.
- Anything else: inconclusive.
- The same rule, with its own pre-fixed delta, may judge H0s over H0 and H0sd over H0s.

## k = 0 identity (stage 3 commitment)
- If P is the hierarchical prior predictive: H at k = 0 equals P (gain 0). H0, H0s, H0sd and N do not, in general.
- If P is the plug-in at population point values: N at k = 0 equals P. H and the H0 family have a wider spread and gain from spread alone at small k.
Stage 3 picks one, writes it out, restates the identity per model, and reports actual k = 0 values. Recommended: the prior predictive.

## Held-out sampling, time blocks and groups (stage 3 commitments)
- Main split: the runner's hash split on `id` (explore 28,386, confirm 18,681). Within explore, held-out ids for model development are drawn with a seed fixed at stage 3.
- Time-block sensitivity: there is no download-month field in the schema survey, although the README says "Download dates are the month that the app was downloaded" [V, README line 20]. No near-match field is substituted. The time-block split is by designVersion family: train on versions 1-2, test on 3-5, and the reverse if the sizes allow. This also changes the trial set, so it is read as a design-and-cohort shift, not a pure time shift. If the PDF (once extracted) names a download-month field, stage 3 may use it instead, and says so.
- Per-group reports: per-k gains (at least H over P, H0 over P and D(k)) per designVersion family, per deviceType, per country group and per age band, each with its own id-cluster bootstrap interval, plus a heterogeneity test named at stage 3. Survey fields of early users were overwritten after the July 17, 2013 update [V, README line 20], so survey-based groups are marked as possibly overwritten for ids with plays before that date.
- First play: the analysis uses the first completed play per id where the play index (`timesPlayed` or the order within `data`) allows it. Field definitions of `timesPlayed` and `dayNumber` are in the PDF, which is not yet extracted [unverified].

## Likelihood and calibration checks
- Slider "from “very unhappy” to “very happy.”" [V, scout notes line 13, Jangraw 2023]. Numeric range, resolution, slider start position and the rating column are [unverified]. The outcome sits inside the per-play matrix `data`, with column names in `dataHdr` [V, field names in catalogue reader spec].
- Primary likelihood: normal, censored at both scale ends. Sensitivity: beta likelihood on squeezed ratings.
- PIT: randomised between the predictive CDF just below and at the observed value, interval set from the actual resolution.
- Coverage of 50% and 90% intervals from the same predictive.

## Prior work and how B22 differs
- Jangraw et al. 2023 used this deposit [V, scout notes line 13] and ran a within-person out-of-sample test on the last two ratings per participant (median test error 0.336 to 0.325 with the time term) [S, tool summary, scout notes line 14]. B22 differs: held-out ids, a k curve, the ladder, calibration.
- Hammelrath et al. 2026: EMA negative affect, new-user holdout, best model only marginally above a per-person intercept baseline [S, scout notes line 22]. One split, no k curve, no calibration.
- Busk et al. 2020: hierarchical forecasting of daily mood with existing users [S].
- Scheibehenne and Pachur 2015: "the hierarchical approach did not outperform the independent approach" for risky choice [V, notes/verify/b22-gbe-gates.md check 6]. B22 checks this for mood at small k (H over N).
- Fisher, Medaglia and Jeronimus 2018: "Researchers should explicitly test for equivalence of processes at the individual and group level" [V, scout notes line 11].

## Study 1 (soft gate, owner)
B22 predicts mood from outcomes; Study 1 predicts choice from a mood kernel. The Study 1 v5 pre-registration is not in this worktree [unverified]. The owner checks (1) whether Study 1 v5 fits or reports individual kernel parameters on GBE data and (2) whether it uses held-out mood-rating prediction as an outcome. If neither, the overlap is a shared model family only.

## Source
Charter: "situation plus state gives a distribution over options plus a new state" and "individual-level versus population-level prediction". Scout notes b22-individual-vs-population-mood.md gaps 1 to 5. Critics r20261101190230-8c1571, r20261101191216-512334, r20261104110132-bcb9fe. Revision chain B09, B13, B17, B22.

## Charter fit
Tests the state-update link on new ids, individual vs population level, with calibrated predictive distributions. The ladder makes each state component earn its place on held-out data, with a rule fixed in advance.

## Novelty
Partly novel, as a could-not-find result (scout searches listed in scout notes line 5; novelty log notes/novelty/labB.md). Not found: a new-id k curve of individual over population gain in task-based happiness; coverage and PIT of momentary mood forecasts; a baseline/noise/drift/dynamics split. Already done: within-person out-of-sample on this deposit (Jangraw 2023) and a new-user EMA holdout with an intercept baseline (Hammelrath 2026 [S]). Novelty check under the B22 id: done by scout r20261101190743-c933c2 and closed by critic r20261101191216-512334.

## Data
- Dataset: GBE risk and happiness task (Rutledge), Zenodo record 4421847 version 4, released 2023-03-29 [V, catalogue json lines 3 to 9]. Same deposit as Dryad DOI 10.5061/dryad.prr4xgxkk. Catalogue id `gbe-dryad-prr4xgxkk`.
- Licence: CC0 1.0 [V, catalogue `licence_as_seen: "cc-zero"`, json line 8]. Commercial use allowed for copyright.
- Personal data and access: owner decision 79 (2026-11-02, labB-b20): "treat the CC0 GBE deposit as anonymised open data. A research download is allowed once the README confirms no direct identifiers. No re-identification attempts and no linking to other data. Use Zenodo record 4421847." [S, quote via lab head handoff r20261104110253-427abb; the decision log row is not in this worktree]. The data_units run found no direct identifiers in the survey fields. The pre-download gate is closed; the data were fetched (2026-11-02) and split.
- research_only: false, per owner decision 134 (2026-11-04): "research_only false is correct. GBE is CC0, commercial use allowed." [S, quote via lab head handoff]. See the answer to critic major 1 below.
- Limits that still bind (D-79): no re-identification, no linking to other data, `depData` (BDI, depression history) is not used in B22, local time is not rebuilt from location. Quasi-identifiers are listed in data/plans/gbe-dryad-prr4xgxkk.md.
- Files: README md (sha256 528ff1c9...a78c) and Rutledge_risk_and_happiness_task_2023.zip (sha256 45685917...2168) [V, catalogue json lines 14 to 21].

## Power
12 ratings and 30 trials per play; 47,067 participants and 91,058 plays [V, README line 7]. Split: 28,386 explore / 18,681 confirm ids [S, critic and lab head handoffs]. Published first-play subsets are 18,420 to 26,720 [V, notes/verify/b22-gbe-gates.md line 31]. Population-level per-k differences will be precise; per-group intervals wider (designVersion 1-2 ids are likely a minority, since the uncorrelated design was used for all downloads from July 17, 2013 [V, README line 16]). Sizes of H over P and D(k) are unknown; the gain beyond the intercept may be small (Hammelrath 2026 [S]). The synthetic dry run gives the detectable gain and informs delta.

## Cost
About 300k tokens plus about 10 hours, including the synthetic dry run of P (with and without covariates), H0, H0s, H0sd, Hg, H and N (three strengths), both likelihoods, the random and designVersion splits, and per-group reports.

## Unblocks
Whether the person core needs individual mood dynamics for a new id or only an individual baseline (plus noise and drift), decided by a rule fixed before data; which estimator to use at small k; and the calibration check for continuous state outputs.

## Open conditions carried to later stages
- Stage 3: write out the population form with designVersion and deviceType; define P and report k = 0 values per model ("k = 0 is 0 by construction" holds only for the model that matches P); fix delta, interval level and k range; decide on Hg; fix the seed, the designVersion time-block split, the groups and the heterogeneity test; state the estimand as "new id (install)"; treat the known results above as known; state the strongest alternative (cohort or design offsets explain the H0 gain).
- Stage 5: read `dataHdr`; confirm the rating column, scale, resolution, slider start, end mass and rating-to-trial index; check 30 trials and 12 ratings per play; count duplicate profiles for leakage only. This closes the carried "check the rating scale" condition.
- Novelty check under the id: closed (see Novelty).
- Study 1 v5 soft gate (owner).

## Answers to critic r20261104110132-bcb9fe
- Major 1 (research_only should be true): not adopted, because the owner has ruled. D-134 says false is correct and commercial use is allowed [S, via lab head]. The card records false. The real defect is that the catalogue `commercial_use` text (json line 37, md line 9) still says "research_only = true until the owner clears product, training and eval use" [V, I read both lines]. That is a runner fix (data plan request 1); I cannot write outside cards/. The D-79 limits still bind for every later use.
- Major 2 (stale data field, missing D-79 link): fixed. The data field now names Zenodo 4421847 v4, CC0 [V], D-79 with its date, lab and quote, and D-134. The quotes are [S] because I could not see the decision log row. Deduplicating the three ledger copies is a runner task; this file is the only B22 card.
- Minor (rating column, PDF): carried to stage 5 above; PDF and .m extraction stays a runner request.
- Minor (estimand): fixed, "new id (install)".
- Minor (download month): fixed, designVersion family split, no near-match substitute; P includes designVersion and deviceType; per-family reports with heterogeneity test.
- Minor (Jangraw tag): resolved as used, on the scout's fetched quote [V, scout notes line 13]; drift and EV/RPE weights listed as known results.
- Minor (reuse hash): runner task, no card change.

## Notes for the runner, lab head and owner (not card content)
- Ledger holds three identical B22 copies; remove two.
- Catalogue `commercial_use` text contradicts D-134; replace it as in data plan request 1.
- Extract README_Rutledge_GBE_risk_data.pdf and Rutledge_GBE_risk_data_code.m into data/docs before stage 3.
- No injected instructions found in the context, README, catalogue or plans.

## Changes from revision 3
- Data field rewritten: Zenodo v4, CC0, D-79 (gate closed), D-134 (research_only false), binding limits.
- Estimand changed to "new id (install)" throughout, with README evidence.
- P now conditions on designVersion and deviceType; a no-covariate P is a secondary reference.
- Time-block split now by designVersion family; download month marked absent.
- Known-results section added; Jangraw GBE use resolved from the scout quote.
- Stage 5 items made explicit; per-group reports add designVersion and deviceType.
- Cost raised slightly for the extra P variant.
