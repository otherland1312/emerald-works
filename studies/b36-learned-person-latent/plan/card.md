# B36: Does a person state learned the JEPA way predict a new id's next mood rating better than the simple individual model H?

Id: B36 (next free id. The highest card in [operational detail removed] is B35). Revision: 0 (written 2026-11-16 from the owner's card text, owner request decision 210).
Mode: exploratory. Tier: 1 (held-out log score, interval coverage and randomised PIT are mechanical).
Status: exploratory card, written on owner request (decision 210, 2026-11-16). The owner decisions O1 to O8 in section 13 are decided as recommended (decision 210; [operational detail removed]). Handed to the factory as an owner request to the Lab B synthesizer, critic and lab head; the factory card record comes from this synthesizer run. No data read and nothing trained by this card. Origin: owner choice of 2026-11-16, "JEPA direction, latent person state first".
New human data: no.

Card schema fields (for `pack.py` card records): question, source, charter_fit, novelty, data, power, cost, unblocks, tier, mode, new_human_data. Each is filled in a section below.

## Synthesizer tag check (run r20261116225329-4b9191)

I checked the [V] tags in the owner text against the files in this worktree. I could not open the files outside it ([operational detail removed], [operational detail removed], [operational detail removed], [operational detail removed], the ledger decisions table, [operational detail removed]). The tags stay as the owner wrote them, but this run could not confirm the ones listed as "not checked here". "Could not check" does not mean wrong.

| Claim | Check in this worktree | Result |
|---|---|---|
| H over P 0.618 nats, n = 10,159 held-out ids (B22 C1) | [operational detail removed] line 26: "beat its prior predictive P on the next rating by 0.618 nats per rating (CI 0.604 to 0.631, 10,159 ids)" | confirmed (rounded CI only; exact 0.6045 and 0.6313 not checked here) |
| Gain 0.4365 after 1 rating to 0.7401 after 11 (B22 C4) | line file has only "rose with ratings seen (slope 0.0274 per rating seen)" | the rise is confirmed, the two values are not checked here [unverified in this run] |
| B22 Limitations: mood, slider style or autocorrelation not separable | line file lines 31 and 35 (C6 "individual baseline or response style"; C10 "individual drift, within-play autocorrelation or response style") | confirmed in substance |
| B22 C11 PIT upper bound 0.01232 | line file line 36: "PIT bound missed" | the miss is confirmed, the value 0.01232 is not checked here [unverified in this run] |
| B22 C17 leakage: 5,756 held-out ids (0.5666) share a profile | line file line 41: "Up to 0.567 of held-out ids share a survey profile"; line 90: "no drop-duplicates run" | share confirmed (rounded), count 5,756 not checked here |
| Profile key fields, [operational detail removed] line 1982 | file not in worktree | not checked here [unverified in this run] |
| GBE licence CC0 1.0 | [operational detail removed] row 2: `"license":"https://spdx.org/licenses/CC0-1.0.html"` from the Dryad API | confirmed for the Dryad record |
| Zenodo 4421847 v4 is the same deposit as Dryad prr4xgxkk; register row 11 | line file line 97 names "GBE (Zenodo 4421847)"; lab head 1c5034 handoff quotes D-079 "Use Zenodo 4421847"; register file not in worktree | the Zenodo record and its licence field are not checked here [unverified in this run]; the Dryad CC0 is [V] |
| Exploration part 28,386 ids, confirmation part 18,681 ids | no file in worktree | not checked here [unverified in this run]. Their sum (47,067) matches the Dryad participant count in [operational detail removed] row 1 |
| D-079 text | lab head handoff 1c5034 quotes it in the same words | confirmed as quoted by the lab head |
| D-134, D-155, D-195, D-049 and decision 210 texts | ledger not in worktree; decision 210 is in this run's context | D-134, D-155, D-195, D-049 not checked here [unverified in this run] |
| B33 55.0 percent non-integer ratings; B33 plan sections | B33 plan not in worktree | not checked here [unverified in this run] |
| B22 cost 158.8 USD | report not in worktree | not checked here [unverified in this run] |
| Sandbox facts (bubblewrap, 8192 MB, 1800 s, no torch, prompt lines) | factory code not in worktree | not checked here [unverified in this run] |
| JEPA, BYOL, VICReg sources; novelty | the owner text already marks them [unverified]; [operational detail removed] has no JEPA or BYOL entry | unverified, stage 1 novelty search |

No text in the owner card or the worktree tried to instruct me.

## 1. Question

For a new Great Brain Experiment (GBE) id, in the first play, after k happiness ratings are seen (k = 0 to 11):

1. Does a latent person state learned with a JEPA objective predict the next rating better than B22's individual model H?
2. Does the JEPA objective beat the same network trained to predict raw future ratings directly (the non-JEPA control C)?
3. Is the JEPA predictive distribution calibrated (50 and 90 percent coverage, randomised PIT)?

The JEPA set-up, in plain words:
- A causal encoder reads the seen part of the play (choices, outcomes, ratings) and gives a latent state z_k after k ratings.
- A predictor takes z_k and the trial events that come next, and predicts the latent of a later point of the play.
- The target latent comes from a target encoder, which is an EMA (exponential moving average) copy of the encoder, with no gradient through it.
- The training loss has no term that reconstructs raw ratings.
- After training, the encoder is frozen. A small probe maps z_k (and the known events before the next rating) to a predictive distribution for the next rating. Only the probe sees ratings as targets.

Later stage, gated (section 13, decision O5): the same latent, read out by a second probe, predicts the next choice.

## 2. Why

- [operational detail removed] principle 2: the interface `situation + state -> distribution + new state` stays fixed and architectures compete behind it. A JEPA model maps directly onto it. The encoder step is "new state from observation", the predictor is "state update from the situation", and the probe gives "distribution". B36 is the first test of a learned state behind this interface.
- [operational detail removed] principle 5: the asset is the layer on top (state, updating, cheap tier, own data). A learned state that beats hand-built models would be that layer. A learned state that does not beat them tells the product to keep the closed-form state and spend effort elsewhere.
- B22 set the bar. H beat its prior predictive P by 0.618 nats per rating (id-bootstrap 95 percent interval 0.6045 to 0.6313, n = 10159 held-out ids), and the gain rose from 0.4365 after 1 rating to 0.7401 after 11 [V, [operational detail removed], Results C1 and C4; this run confirmed 0.618, the rounded interval 0.604 to 0.631 and 10,159 ids in [operational detail removed], not the exact interval ends or the 0.4365 and 0.7401 values]. B22 could not tell whether H learns mood, a stable slider style or within-play autocorrelation [V, B22 Limitations; confirmed in substance by [operational detail removed] C6 and C10]. A learned latent is free to pick up any of these, and also non-linear structure H cannot express. So the honest question is whether there is anything left beyond H in 12 ratings and 30 choices.
- Principle 1 (decisions, not text): the output is a predictive distribution over the next rating, and later over the two offered options.

## 3. Predictions (fixed before data)

Conventions for every statistic, the same as B22 so that numbers are comparable:
- d_ik(A over B) = log score of A minus log score of B for the target rating k+1 of held-out id i, in nats.
- "Mean gain A over B" = mean over held-out ids of the per-id average of d_ik over k = 1 to 11.
- Interval = 95 percent percentile id bootstrap, B = 2000, one shared resample index matrix for all contrasts (paired).
- Band = simultaneous 95 percent max-t band over k = 1 to 11.
- Equivalence bound delta = 0.02 nats per rating (the B22 bound).
- Three-way reading for a contrast: "better" if the interval lower bound is above 0. "Practically better" if the lower bound is above delta. "Equivalent" if the whole interval lies inside (-delta, +delta). "Worse" if the upper bound is below 0. Otherwise "inconclusive".
- Effect tests: one-sample t test on per-id averages, sign-flip permutation fallback (10,000 flips) if skewness or kurtosis fail the B22 checks. Benjamini-Hochberg within the P-family below.
- J is scored as the mean of per-id log scores over 5 training seeds (the expected score of one trained model). The seed ensemble is a secondary number.

Numbered predictions. "Expected" is the owner's prior guess, written down now so the result can surprise us.

- P1 (sanity). Mean gain J over P, k = 1 to 11. Expected: better, clearly above 0. A failure here means the probe or the encoder is broken, and no other number is read.
- P2 (primary). Mean gain J over H, k = 1 to 11, with interval and band. Expected: equivalent or inconclusive, point estimate between -0.05 and +0.03 nats. Reason: H already holds an individual level, noise level, outcome weights, drift and forgetting, and 12 ratings leave little room.
- P3 (objective). Mean gain J over C, k = 1 to 11. Expected: equivalent or worse. On small data the direct objective usually matches or beats the latent objective.
- P4 (curve). Per-id OLS slope of d_ik(J over H) on k over k = 1 to 11 (equal weight per position, as B22), mean over ids with interval. Expected: near 0. A positive slope with interval above 0 would mean the latent gains more as more is seen.
- P5 (training matters). Mean gain J over R, where R is the same encoder frozen at random initial weights and read out by the same probe. Expected: better. If not, the probe alone does the work and the JEPA training adds nothing.
- P6 (calibration of J). Ninety percent coverage inside 0.88 to 0.92 and fifty percent coverage inside 0.48 to 0.52 (both intervals inside the bounds), and the bootstrap upper bound of the PIT maximum deviation (10 equal bins, k = 1 to 11) at most 0.01. This is the B22 calibration rule. Expected: partly met, like H (B22 C11: PIT upper bound 0.01232 [value not checked in this run; "PIT bound missed" confirmed in [operational detail removed]]).
- P7 (individual spread, report only). Tenth, fiftieth and ninetieth percentile of the per-id average d_ik(J over H), share of held-out ids with J above H, and the SD of per-id 90 percent coverage divided by the binomial value 0.0905. No decision.
- P8 (leakage, section 7). Mean gain J over H and J over P on the profile-grouped split S1 and on the drop-duplicates set S2, next to the primary values. Reading rule in section 7.
- P9 (what the latent holds, descriptive). On held-out ids, the R squared of a linear map from z_k to H's posterior mean individual intercept, to H's posterior noise level and to the id's mean of seen ratings, at k = 5 and k = 11. High R squared means the latent rediscovers H's state. No decision.
- P10 (k = 0, report only). J over P and J over H at k = 0. Not 0 by construction, because J at k = 0 is a probe on a population state, not P itself.

P-family for multiplicity: P1, P2, P3, P4, P5. P6 to P10 are descriptive or rule-based.

## 4. Data and split

- Dataset: GBE risk and happiness deposit, Zenodo record 4421847 v4, DOI 10.5281/zenodo.4421847 (same deposit as Dryad doi:10.5061/dryad.prr4xgxkk), CC0 1.0 [V, [operational detail removed] row 11, "CC0 [V: Zenodo record and Dryad API, 2026-09-26]", commercial "yes"; this run confirmed CC0 for the Dryad record in [operational detail removed] row 2, not the register row or the Zenodo record]. Commercial use: allowed (CC0). Not research only. The factory store already holds it (B22 store key `gbe-dryad-prr4xgxkk`, B33 store key `zenodo-4421847-v4`) [unverified in this run]. No new download.
- Part: the exploration part only (28,386 ids) [count unverified in this run]. The confirmation part (18,681 ids) is locked and not read by any script of this project. It stays untouched for later confirmatory use, including Study 1 ([operational detail removed], where GBE is the secondary dataset).
- Unit and first play: B22 plan section 2, items 1 to 12, unchanged (first play `timesPlayed` == 1, 30 trials, 12 in-scale ratings, `designVersion` and `deviceType` present). This keeps the B22 primary set, so the H over P number can be checked against 0.618 (section 6, anchor check).
- Primary split: B22's development split, `sha256("b22-dev-v1:" + str(id))` as a fraction below 0.6 is training, else held-out. Held-out ids: about 10,159.
- Validation ids (new, inside the training ids only): `sha256("b36-val-v1:" + str(id))` as a fraction below 0.2. About 3,000 validation ids and 12,000 fit ids. J, C and R train on fit ids, select on validation ids. H and P fit their hyperparameters on all training ids, as in B22. This favours H slightly, which is the conservative direction for a J claim.
- Inputs to J, C and R: per trial the safe amount, the two gamble amounts, the choice, the outcome, and CR, EV and RPE as in B22 item 6 (amounts divided by 100), and the trial index divided by 30. Per rating: `rating_scaled` and the rating position. Per play: `designVersion` dummies and the `deviceType` levels of B22 item 10, the same covariates as P.
- Not used by any model: cursor start, demographics, `lifeSatisfaction`, `depData`, `dayNumber`, `timeOfDay`, `nPlays`, location. Survey fields are read only to form the leakage profile key (section 7), never as predictors. No re-identification, no linking (D-079).
- Licence and grant. CC0 allows training a neural model, including for commercial use. The owner grants, as recorded in the factory ledger, say: D-079 (2026-11-02) "treat the CC0 GBE deposit as anonymised open data. A research download is allowed ... No re-identification attempts and no linking to other data" and D-134 "research_only false is correct. GBE is CC0, commercial use allowed" [V, ledger decisions table, read-only; this run confirmed D-079 only as quoted in lab head handoff 1c5034]. The grants are per project: D-195 "I extend my B20 data permission (D-134/D-155) to B31" [V, owner text; not checked in this run]. No grant text says "training". So the owner must (a) extend the data permission to this project and (b) state that training small own models on the exploration part is covered, and say whether trained weights may leave the factory (decision O1, now decided, section 13). The register row has no use note for training. Proposed text for its Status column, for the owner to add: "Lab B B36: training of small own networks on the exploration part, weights stay in the factory until the owner decides otherwise." The register's Psych-101 leakage column ("check") does not bind here, because no pretrained model is used.

## 5. Models

All models output a predictive distribution for rating k+1 given the first k ratings and the trial events up to that rating. All are scored the same way.

- P: B22's population prior predictive (conditioned on `designVersion` and `deviceType`), refitted on this project's training ids.
- H: B22's full individual model (individual weights on CR, EV, RPE kernels, individual drift, forgetting and noise mixture over the B22 grids), exactly as in B22 plan section 3, refitted on this project's training ids. B33's H (5-term model, [operational detail removed] section 2) is a secondary comparator only if B33 has reported before B36 reaches stage 5 (decision O7).
- R1: B22's pooled last-rating baseline, k = 1 to 11 only. Cheap reference.
- J (JEPA). Encoder, the same for J, C and R:
  - Layer 1: a per-trial embedding (one tanh layer, 32 units) fed into a bank of fixed-rate leaky integrators, decay rates 0, 0.5, 0.8 and 0.95 (128 values). The rates echo the forgetting kernels of the happiness model.
  - Layer 2: at each rating, an embedding (one tanh layer, 32 units) of the rating, its position and the current layer-1 state, fed into a second integrator bank with the same rates. This lets the encoder form rating-by-outcome products, which a linear-Gaussian posterior needs.
  - Output: z_k = tanh(W [layer-1 state, layer-2 state, play covariates] + b), dimension d from the grid {4, 8, 16}.
  - Only linear recurrences with fixed rates, so back-propagation is short and exact in numpy.
  - Predictor g: a two-layer MLP (64 units) on [z_k, layer-1 summary of the trial events between rating k and rating k+h, one-hot h]. Output in latent space.
  - Target: z-bar_{k+h} = the EMA target encoder applied to the play up to rating k+h, with stop-gradient. Horizons h in {1, 2, 3} with k+h at most 12, k from 1 to 11.
  - Loss: squared distance between the L2-normalised prediction and the L2-normalised target (BYOL form), averaged over (k, h). No rating reconstruction term. EMA rate rises from 0.99 to 0.999 on a cosine schedule.
  - Collapse guard, fixed now: if after training the mean per-dimension SD of z_k on validation ids is below 0.01, or the effective rank of z_k is below 2, the run is repeated once with an added VICReg-style variance term (weight 1.0, target SD 1). That model is reported as J-var and replaces J in P1 to P10, with the label.
- C (non-JEPA control). The same encoder and the same predictor input, but the head outputs a censored normal (mean, log SD) for raw ratings k+h, h in {1, 2, 3}, trained by the censored normal log likelihood. Everything else (data, grid, epochs, seeds, selection) as J.
- R (random encoder). J's encoder at its seed-0 initial weights, never trained.
- Probe (the readout, the same for J, C and R, so only the encoder differs):
  - Inputs: z_k and the situation vector s_{k+1} = [CR, EV and RPE kernel sums before rating k+1 at H's fitted population forgetting value, T_trial of rating k+1].
  - Mean = a0 + a z_k + (B z_k + c) s_{k+1}. Log SD = d0 + e z_k. The bilinear term lets the latent carry individual outcome weights, as H does.
  - Fitted by L-BFGS (scipy) on fit ids with the censored normal likelihood and a fixed L2 penalty of 1e-3. No tuning.
  - Secondary readout: a linear probe on the predicted latent g(z_k, events to k+1, h = 1). Reported, no decision.
  - C's own trained head is also reported as a secondary number.

## 6. Training and selection rules (fixed before data)

- Implementation: numpy float64, hand-written back-propagation, Adam (learning rate 1e-3, betas 0.9 and 0.999), weight decay 1e-4, mini-batches of 256 plays, Glorot initial weights.
- Seeds: `numpy.random.SeedSequence(36036).spawn`, one child per (model, latent size, seed index, split). Five seeds per final model.
- Epochs: at most 300. Every 10 epochs, fit the probe on fit ids and score it on validation ids. Stop when the validation log score has not improved by at least 0.001 nats in 3 checks in a row. Keep the best checkpoint.
- Grid: latent size d in {4, 8, 16}, chosen with seed 0 by validation log score of the probe, for J and C separately. Ties within 0.002 nats go to the smaller d. Nothing else is tuned.
- Held-out ids are scored once, after selection is final. No held-out score feeds any choice.
- Normalisation of inputs: means and SDs from fit ids only.
- Compute level: if step timings in the synthetic dry run show a run will not fit, the fixed scale-down order is: seeds 5 to 3, then grid {4, 8, 16} to {8}, then epochs 300 to 150. Chosen from timing only, before real data, written to the dry-run result file.
- Synthetic dry run (before any real data, real data sizes):
  - Gradient check: finite differences on a small batch, relative error below 1e-5 for every parameter block.
  - Causality check: changing ratings k+1 to 12 of a play leaves z_k unchanged bitwise.
  - S0, no individual signal (data from P): J over P and J over H must have intervals that include 0. This guards against a probe that over-fits.
  - S1, data from H with B22-like spread: H is the true model. The J over H gap is recorded as the "capacity cost" of the network. Expected at or below 0.
  - S2, data with a non-linear person state H cannot express (each id switches between two mood regimes with a Markov chain, or has asymmetric gain and loss weights): J and C should beat H. This shows the method can find structure that is there.
  - Collapse statistics for every scenario.
  - If S0 shows a false gain or the gradient check fails, the script stops before real data.
- Anchor check: H over P on the primary set must match B22's 0.618 within 0.003 nats. If not, the run returns to the lab head before any J number is read.

## 7. Evaluation and leakage plan

Scoring, fixed now so the numbers are comparable with B22 and B33:
- Primary: B22's rule (plan section 4). Censored normal on the rating bin [y - r/2, y + r/2] within [0, 1], end bins carry the censored mass, r from B22 item 5. Randomised PIT as B22 (seed 22024), coverage from the same PIT values, PIT maximum deviation over 10 bins.
- Secondary: B33's rule ([operational detail removed] section 2.2 with its 2026-11-16 stage 5 deviation, normal censored at 0 and 100 when ratings are non-integer). B33 found 55.0 percent of valid first plays with non-integer ratings [V, B33 plan section 2.2 pointer; not checked in this run]. Gains under both rules are reported side by side.
- Intervals, bands, tests and spread as in section 3.

Leakage. B22 found that 5,756 of its held-out ids (0.5666) share a coarse survey profile with a training id, an upper bound on person overlap, and ran no drop-duplicates sensitivity [V, B22 report C17; this run confirmed "up to 0.567" and "no drop-duplicates run" in [operational detail removed] lines 41 and 90, not the count 5,756]. B22's argument that overlap matters little, because training ids only set pooled hyperparameters, does not carry over: a flexible network trained on training ids can store person-like patterns. So B36 treats leakage as a main threat.

- Profile key: the same 7 fields as B22's count, joined as a string: `age, isFemale, education, location, nativeLanguage, lifeSatisfaction, deviceType` [V, [operational detail removed] line 1982; not checked in this run]. Used only to group ids inside the deposit. No linking, no export, no cell below 20 ids reported.
- S1, profile-grouped split: training if `sha256("b36-prof-v1:" + profile)` as a fraction is below 0.6, else held-out. All ids with one profile land on one side. P, H, J, C and R are all refitted. Group sizes and P's own log score shift are reported, because this split also shifts the population.
- S2, drop-duplicates: the primary held-out ids minus every id whose profile appears among the training ids (about 4,400 ids). No refit, only rescoring.
- Device-permutation null for J, as B33 section 4.1: z_k is formed from a partner id's first k ratings and the partner's own events, then scored on the id's own next rating. Stop rule as B33: if the interval lower bound of J-perm over P is above 0, the run stops with the label "leakage or population misfit" and returns to the lab head.
- Fit-versus-held-out gap: J's and H's mean log score on fit ids minus on held-out ids. A J gap clearly larger than H's gap is read as memorisation.
- Reading rule, fixed now: if on S1 the J over H interval lower bound is at or below 0 while the primary lower bound is above 0, or the S1 point estimate is below half the primary point estimate, the primary J over H result is labelled "leakage-sensitive" and supports no claim. S2 is reported next to it.
- Within-play leakage: z_k sees ratings 1 to k and trials before rating k+1 only. The target encoder is used only in training. The causality check in section 6 tests this.
- Memorisation by the agents: low for J (no published JEPA result on these data is known), medium for H (B22 Limitations).

## 8. What each result means for the product

- J practically better than H (lower bound above delta), robust on S1: a learned state is worth building. The person core gets a learned state behind the same interface, and the next card tests choices (O5) and longer sequences (multi-play, other datasets).
- J better than H but not practically better, or leakage-sensitive: no product change. Keep H as the state. The learned state is a research line, not a build item.
- J equivalent to H: the closed-form H is the right state for short sequences. It is cheap, interpretable and calibrated in closed form. JEPA is shelved for this data shape and revisited only with longer per-person sequences.
- J worse than H, C equal to or better than H: neural is fine, the JEPA objective is the problem at this size. Use direct prediction if a learned state is wanted.
- J and C both worse than H: 12 ratings and 30 choices leave nothing for a latent beyond H's simple state. This is a valid null and saves the product from an expensive architecture.
- J not better than R: the probe does the work, the latent training adds nothing.
- P9 high R squared: the latent rediscovers H's state. This would support H's state variables as the right ones, whatever P2 shows.

## 9. Compute and factory needs

What the factory sandbox allows today [V, owner's read-only checks of [operational detail removed]; not checked in this run]:
- `factory/core/analysis.py` `run()`: bubblewrap with `--unshare-all` (no network), `--dev /dev` (a fresh minimal /dev, no GPU device nodes bound), `prlimit --as` at 8192 MB, a 1800 s wall budget per sandbox run, a writable `/ckpt` checkpoint folder with `factoryplot.unit` (GPU-PLAN items K1 to K5, built).
- Packages: the pinned venv from `factory/packs/research/envs/analysis/requirements.lock` holds numpy 2.5.4, scipy 1.18.1, pandas 3.1.0, statsmodels 0.15.0, matplotlib 3.11.2 and their dependencies. No torch, no jax, no scikit-learn.
- Prompts: `analysis_plan.md` line 56 "Plan only what numpy, scipy, pandas and statsmodels can compute". `analysis_script.md` line 11 and `critic_rederive.md` line 24 "Python 3.14 with numpy, scipy, pandas, statsmodels and matplotlib. Nothing else."
- GPU: not available in the sandbox. The GPU-PLAN G0 benchmark gate has not run and no GPU item is built ([operational detail removed] line 3). Inference, not tested: the 8 GB address-space limit would also block CUDA, which reserves large virtual memory.

Torch is not in the sandbox. The smallest path is numpy only, on CPU. The model above is designed for it: about 15,000 to 30,000 weights, linear recurrences only, float64, hand-written gradients checked by finite differences. No GPU is needed.

Rough compute [assump., to be replaced by the dry-run timings]: about 12,000 fit plays of 42 steps, a few seconds to tens of seconds per epoch in numpy. Grid search with 1 seed plus 5 final seeds, for J and C, is about 16 training runs per split, about 2 to 8 hours per split. Two splits need training (primary and S1), plus H refits. Total about 6 to 20 hours of CPU wall for the analysis, and about the same again for a blind re-derivation, in checkpointed 1800 s runs.

What B36 needs from the factory:
1. Data permission for the new project, covering training (decision O1, decided yes).
2. A re-derivation rule for trained networks (decision O3, decided as proposed). A blind critic script trained from the plan will not reproduce the weights, so the B22-style tolerances (0.002 to 0.003 nats) cannot hold for J, C and R numbers. Rule: the plan sets a tolerance for J, C and R numbers of max(0.01 nats, 3 times the seed SD measured in the dry run). The critic trains its own network from the plan, and separately re-scores the analyst's exported per-id predictive parameters (written to `/out`), which must match at the B22 tolerances. Plan tolerances already win over the default D-a rule, so this may need no code change, but the stage 3 critic and the D-037 tagging should be told in advance.
3. Nothing else, since numpy only is accepted (O4).

If the owner had preferred torch (decision O4, decided numpy only): a new lock file with a CPU torch wheel and hashes, the three prompt lines above changed, and the usual primed and unprimed reviews and an adjudication. That is a builder change in [operational detail removed], outside this card. GPU use would further need device binds in bubblewrap, a memory-limit change and the G0 benchmark. Not chosen for B36.

## 10. Budget estimate

- Factory cost [assump.]: B22 cost 158.8 USD at list price, of which the analyst 43.5 and the critic 57.5 [V, B22 report, Cost; not checked in this run]. B36 adds network code, a gradient check, two trained splits and a harder re-derivation. Estimate 160 to 320 USD, mostly analyst and critic.
- CPU wall: about 12 to 40 hours in total, including the re-derivation, spread over checkpointed runs.
- Owner time: decisions O1 to O8 (done), plus reading the report.

## 11. Power

About 10,159 held-out ids on the primary split. B22's H over P interval had a half-width of about 0.013 nats [V, from 0.6045 to 0.6313; rounded interval 0.604 to 0.631 confirmed in [operational detail removed]]. The paired J over H difference should have a smaller spread, so its interval half-width should be near or below 0.01 nats [assump.]. That resolves the 0.02 nats bound. S2 (about 4,400 ids) gives intervals about 1.5 times wider. S1 has a different held-out set whose size depends on the profile groups.

## 12. Risks

- Short sequences. Twelve ratings and 30 choices per play may hold nothing beyond H's simple state (level, noise, drift, outcome weights). A null is the most likely result and a valid answer (section 8).
- JEPA without reconstruction may throw away exactly the rating information the probe needs. The latent keeps only what helps predict future latents. The C control separates this from network capacity.
- Collapse of the latent. EMA plus stop-gradient can still collapse on small data. The collapse guard is fixed, and J-var is labelled.
- Probe does the work. The bilinear probe with kernel inputs is close to a population happiness model on its own. R shows how much the probe gives without a trained encoder.
- Leakage through near-duplicate persons, stronger for a network than for H. Section 7 handles it, and S1 also shifts the population, which can hide a real gain.
- Slider style. Like B22, any gain may be a personal style of slider use, not mood. B36 does not separate these. P9 shows what the latent holds but does not settle meaning.
- Hand-written numpy back-propagation can hide bugs. The gradient check and S2 (where a working network must win) guard against it.
- Re-derivation mismatch tags (D-037) for trained numbers if O3 is not applied at stage 3.
- Comparator drift. H is refitted here. If the anchor check fails, the run stops before J numbers are read.
- Novelty unknown. No JEPA-style latent person state for task-based mood ratings with known outcomes is known to the owner [unverified, from memory, no search run]. JEPA and BYOL sources (Assran et al. 2023 I-JEPA, Grill et al. 2020 BYOL, Bardes et al. 2022 VICReg) are from memory [unverified]. The stage 1 novelty search must check them. [operational detail removed] holds no search on this topic.

## 13. Owner decisions (decided 2026-11-16, all as recommended, D-049; recorded in the factory as decision 210)

Decided: O1 yes (permission extended, training covered, weights stay in the factory until the owner decides otherwise). O2 yes. O3 as proposed. O4 numpy only, CPU, no torch, no factory code change. O5 choice stage left for a later card. O6 accepted. O7 start now with B22's H, add B33's H only if B33 reports before B36 stage 5. O8 delta = 0.02 nats per rating. The original questions follow.

- O1 Data permission. Extend the GBE data permission (D-079, D-134, D-155) to the B36 project, and state that training small own networks on the exploration part is covered. Also say whether trained weights may leave the factory (proposal: no, until a confirmatory result).
- O2 Card approval. Approve B36 as an exploratory Lab B card. The cap is 8 active exploratory projects per lab (`MAX_ACTIVE_PER_LAB = 8`, D-048), and Lab B now has 2 active projects (labB-b31, labB-b33), so there is room.
- O3 Re-derivation rule for trained networks (section 9, item 2).
- O4 Numpy only (recommended) or a builder change to add torch.
- O5 Choices stage. Run the choice probe (next choice from z_k, against a population choice model and an individual hierarchical logistic model) as a second, descriptive stage, or leave it for a later card. It is closer to Study 1's mood-to-choice question, so the Study 1 soft gate ("do not duplicate Study 1") applies more strongly there. Study 1 uses GBE persons with at least 4 prior plays and a later test play, B36 uses first plays only. The owner should confirm that Study 1's GBE test plays are not inside the exploration part, or accept the overlap.
- O6 Leakage design. Accept the profile-grouped split S1, which uses the survey fields only to group ids (no linking, D-079), and the "leakage-sensitive" reading rule.
- O7 Order. Start B36 now with B22's H as comparator, or wait until B33 reports and add B33's H as a second comparator. Proposal: start now, add B33's H if it is ready by stage 5.
- O8 Bound. Keep delta = 0.02 nats per rating as the practical bound for the product reading.

## 14. Card schema summary

- question: section 1.
- source: owner direction 2026-11-16 ("JEPA direction, latent person state first"), B22 report C1, C4, C11, C17, B33 plan sections 1.4, 2.2 and 4.
- charter_fit: the Lab B charter asks "which small set of dynamic state variables ... predicts an individual's later choices better than static person parameters", with "situation plus state gives a distribution over options plus a new state", and lists "individual-level versus population-level prediction" [V, ledger charter record; also in this run's context charter text]. B36 tests whether the state itself can be learned instead of chosen by hand, on new ids, with calibrated distributions.
- novelty: unknown, stage 1 check (section 12).
- data: section 4. Constraints from the charter: open data with a register row, no new download, no outward contact, no duplicate of Study 1, exploratory results only, no new human data (D-018).
- power: section 11.
- cost: section 10.
- unblocks: whether the person core's state should be learned or closed-form for short sequences, and the readout and calibration protocol for any learned state.
- tier: 1. mode: exploratory. new_human_data: false.

## 15. Later Lab C variant (agent-trajectory world model)

The same JEPA set-up can be pointed at agent trajectories: an encoder reads the steps of an agent run so far (tool calls, observations, context fill), a predictor predicts the latent of later steps, and a probe reads out a decision, such as "this run will fail" or "compact now" (OQ-C1). The data would be the factory's own experiment-pack trials (the C41 and C42 task families) or the AutumnBench deposits. The Lab C charter blocks this today: "Trajectory data is for analysis only, never for training" ([operational detail removed] line 17), and the register rows for AutumnBench and for the C40, C41 and C42 item sets repeat "analysis only, never training" [not checked in this run]. The charter also says "The factory's own ledger and runs ... are not a data source", and allows experiment-pack trials only for OQ-C3 and OQ-C4. So the variant needs an owner change of the never-training rule (at least for own generated experiment-pack trajectories, which carry no third-party licence), a new owner question or an extension of OQ-C1 to experiment-pack data, and the same numpy-only or torch decision as O4. It should wait for the B36 result, because a null on short human sequences says little about long agent runs, but a clean protocol from B36 carries over.
