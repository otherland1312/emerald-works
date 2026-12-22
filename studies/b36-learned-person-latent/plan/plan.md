# B36 analysis plan (stage 3, revision 2)

Run r20261116232939-e7a132, analyst (statistician), 2026-11-16. Project labB-b36, card B36, dataset gbe (store key zenodo-4421847-v4). This revision replaces revision 1 (run r20261116232059-44f8fd). It answers the second stage 3 critic REVISE (run r20261116232706-1f71a0: one major finding and six minor ones) as the lab head ruled (run r20261116232915-8b917b), and closes the carried stage 3 condition on the fallback test. Section 14 lists what changed and how each condition is closed.

**Status: exploratory.** All data used here is the exploration part of the deposit (28,386 ids under the factory split rule `sha256(seed:unit) < 0.6`, explore_sha256 5a855ade...e41967). Nothing in this project is a confirmatory result. The confirmation part (18,681 ids) is never read by any script of this project.

This plan fixes every analysis choice before any outcome data is seen. Later runs execute it. Where the card or a source is ambiguous I name my default (section 15).

Tags: [V] read in a file or fetched page and quoted, [S] snippet only, [unverified] not checked.

## 0. Sources read for this plan

- `cards/B36.md` (whole card) [V, read in revision 1; not re-read here].
- `notes/verify/b36-stage3-gates.md` (18 checks) [V, read in revision 1].
- `data/plans/gbe-units.md`, `data/plans/gbe.md`, `data/catalogue/gbe.json` [V, read in an earlier plan run].
- Column names come from the split record's reader: `_file, _record, id, age, data, dataHdr, dayNumber, designVersion, deviceType, education, isFemale, lifeSatisfaction, location, nPlays, nativeLanguage, timeOfDay, timesPlayed` [V, context split record]. This plan uses only these names, plus derived quantities defined from `data` columns in `analysis/vocabulary.csv`.
- Codebook facts are taken from the verify notes, which read the runner's codebook copy [V, verify rows 5, 7, 8, 9, 10].
- Not readable in this run: `lines/character-model.md`, the B22 report and plan, the B33 plan, any Study 1 pre-registration file (outside the worktree; the lab head confirmed none is in the worktree).

## 1. Question and scope

For a new GBE id in the first play, after k happiness ratings are seen (k = 0 to 11), predict rating k+1.
1. Does J (JEPA latent, frozen encoder, bilinear censored-normal probe) beat B22's individual model H?
2. Does the JEPA objective beat the same network trained by direct prediction (C)?
3. Is J's predictive distribution calibrated?

**B36 tests the rating link only** (person representation to next mood rating). It predicts no choice. The choice stage is a later card (owner decision O5). So B36 does not duplicate Study 1. Study 1 is cited only as "the frozen pre-registration v5 (charter)" (lab head ruling, run r20261116231715-ff5890). The card's reference to `study1/docs/STUDY1-PREREG-v7.md` is withdrawn for this plan; the card text is fixed at the next lab synthesize. Whether a v7 file exists is open [unverified, verify row 13]. The analysis does not depend on it.

## 2. Data, units and derived variables

### 2.1 Unit
- Unit: `id` (codebook p.3, "Sequential participant number"; 47,067 participants in the deposit [V, verify row 5]). One id is one independent unit for every test.
- Play: the element of the `data` cell array whose `timesPlayed` value is 1. If `timesPlayed` is a scalar, the record has one play.
- Inclusion (card section 4, "B22 plan section 2, items 1 to 12, unchanged"): first play present, 30 trial rows, exactly 12 non-NaN ratings, all within 0 to 100, `designVersion` and `deviceType` present. Ids that fail are excluded and counted (`n_ids_excluded`). The B22 item list itself is unread; the anchor gate (section 6.1) catches a mismatch.
- Rating position: ratings in trial order are ratings 1 to 12. Rating 1 is made before trial 1 ("the happiness rating for trial 1 was actually made before the first trial of the task" [V, verify row 8]). "k ratings seen" means ratings 1 to k are known; the target is rating k+1.

### 2.2 Derived variables (all from `data`, defined in `analysis/vocabulary.csv`)
- `rating_raw` = `data` column 10 (1-based), "Integer, 0-100", NaN if not asked [V, verify row 8]. `rating_scaled` = `rating_raw` / 100.
- `offer_safe`, `offer_gamble_a`, `offer_gamble_b` = `data` columns 3, 4, 5. `choice` = column 7, coded "1 (gambled), 0 (safe choice)" [V, verify row 7]. `outcome` = column 8. `cursor_start` = column 11, "always 50 for task versions 1 and 2 ... a random integer 25-75 for task versions 3-5" [V, verify row 9]. The script reads `dataHdr` and asserts that columns 3, 4, 5, 7, 8, 10 and 11 carry these meanings and that `choice` takes only the values 0 and 1, before any use. If an assertion fails, the script stops and reports.
- CR, EV, RPE per trial (amounts divided by 100): CR = `offer_safe` if `choice` = 0, else 0; EV = mean of `offer_gamble_a` and `offer_gamble_b` if `choice` = 1, else 0; RPE = `outcome` minus EV if `choice` = 1, else 0. Rutledge 2014 definition [unverified, from memory; known result]. If B22 item 6 differs, the anchor gate catches it.
- Kernel sums: for forgetting value g, CR_sum before rating k+1 = sum over trials t before rating k+1 of g^(t_last - t) CR_t; the same for EV and RPE.
- `rater_noninteger`: 1 if any of the id's 12 first-play ratings has `abs(rating_raw - round(rating_raw)) > 1e-9`, else 0. Stratifier only, never a model input.
- `end_bin`: a target is an end-bin target if `rating_scaled` <= 0.005 or >= 0.995.
- `hurdle_class` of a target: `lo` if `rating_scaled` <= 0.005; else `hi` if >= 0.995; else `cs` if `abs(rating_raw - cursor_start) < 0.5` (slider not moved); else `int`.
- `design_stratum`: `dv12` if `designVersion` in {1, 2}, `dv345` if in {3, 4, 5}. If `designVersion` is an array, the value of the first play is used.

### 2.3 Blinding (stage 5 item)
The runner or analyst builds a derived table from exploration ids only, with `data` column 10 masked, and records its hash next to explore_sha256. The synthetic scenarios (section 6.2) use its inputs and shapes, with simulated ratings.

### 2.4 Splits (all inside the exploration part)
- Primary split: training if `int(sha256("b22-dev-v1:" + str(id)).hexdigest(), 16) / 16**64 < 0.6`, else held-out. B22 had 10,159 held-out ids [unverified in this run; card line 16 quotes `lines/character-model.md` line 26, read by synthesizer r20261116225329-4b9191]. `n_ids_heldout` must equal 10,159 (gate, section 6.1).
- Validation (inside training ids): `sha256("b36-val-v1:" + str(id))` fraction < 0.2 is validation, else fit.
- S1 (profile-grouped): training if `sha256("b36-prof-v1:" + profile_key)` fraction < 0.6, else held-out. Validation inside S1 training as above.
- `profile_key`: join with "|" of `age, isFemale, education, location, nativeLanguage, lifeSatisfaction, deviceType`, each formatted with `repr` of the raw value, missing as "NA". Grouping inside the deposit only. No linking, no export, no cell below 20 ids reported (D-079). `lifeSatisfaction` is undefined on the readable codebook pages [verify row 11]; it is used only as a string.
- S2 (drop-duplicates): primary held-out ids whose `profile_key` does not occur among primary training ids. No refit.

## 3. Models

All models give a predictive distribution for `rating_scaled` of rating k+1. All are scored by the same rule (section 4).

### 3.1 Closed-form models (reference values; H-only and P-only numbers are known results, not findings)
- **P** (my default, B22 plan section 3 is unread): the population prior predictive of H. H's model with individual parameters integrated over the population distribution fitted on primary training ids (B22 grids), with population means conditioned on `designVersion` and `deviceType`. P uses the id's own CR, EV and RPE kernel sums (trial events before rating k+1) and no rating of the id. The anchor gate checks this choice.
- **H**: B22's full individual model (individual weights on CR, EV and RPE kernels, individual drift, forgetting and noise mixture over the B22 grids), refitted on primary training ids, posterior predictive after the k seen ratings.
- **F** (format comparator, hurdle on top of H). Four classes per target: `lo`, `hi`, `cs`, `int`. Class probabilities per id: Dirichlet-multinomial posterior predictive. Population concentrations (a_lo, a_hi, a_cs, a_int) are fitted by maximum marginal likelihood (scipy L-BFGS on log concentrations) on all 12 ratings of training ids, separately for dv12 and dv345. After k seen ratings, P(class c) = (a_c + n_c) / (sum of a + k), with n_c the count of seen ratings in class c. Interior: H's predictive censored normal restricted to the interior region and renormalised (section 4). F uses `cursor_start`; J, C and R never get it.
- **R1**: B22 pooled last-rating baseline, k = 1 to 11, reference only.

### 3.2 Networks
- **J**: as card section 5. Two fixed-rate integrator banks (rates 0, 0.5, 0.8, 0.95); z_k = tanh(W [states, covariates] + b), d in {4, 8, 16}; predictor MLP 64 units on [z_k, event summary, one-hot h], h in {1, 2, 3}; target = EMA copy of the encoder with stop-gradient, EMA rate 0.99 rising to 0.999 on a cosine schedule; loss = squared distance of the L2-normalised prediction and the L2-normalised target, averaged over (k, h); no rating reconstruction term. Collapse guard: mean per-dimension SD of validation z_11 below 0.01, or effective rank below 2 (exp of the entropy of the normalised singular values of the centred validation z_11 matrix), triggers one rerun with a VICReg-style variance term (weight 1.0, target SD 1), labelled J-var, which then replaces J everywhere with the label.
- **C** (control): a supervised prefix-embedding model. Same encoder, same predictor input, same z_k. The head outputs (mean, log SD) of a censored normal for raw `rating_scaled` at k+h, h in {1, 2, 3}, trained by censored normal log likelihood. After training the encoder is frozen and read out by the same probe as J. J and C differ only in the training objective. C is the Dezfouli 2019 / EIDT type supervised person embedding [V for Dezfouli abstract, S for EIDT, `notes/novelty/labB.md`].
- **R**: J's encoder at seed-0 initial weights, never trained, same probe.
- **J-ssl** (secondary): J with latent size fixed at d = 8 (grid middle, set now) and early stopping on the validation JEPA loss only. 5 seeds.
- **Probe** (same for J, C, R, J-ssl): mean = a0 + a z_k + (B z_k + c) s_{k+1}; log SD = d0 + e z_k; s_{k+1} = [CR_sum, EV_sum, RPE_sum before rating k+1 at H's fitted population forgetting value, trial index of rating k+1 / 30]. Censored normal likelihood, L2 penalty 1e-3, L-BFGS, fit ids only.

### 3.3 Format-matched network models
- **JF**: F's hurdle (same class probabilities, same Dirichlet-multinomial fit) with J's probe as the interior: J's censored normal restricted to the interior region and renormalised. The probe is not refitted.
- **CF**: the same with C's probe as the interior.
- **OF** (synthetic only, section 6.2): the same with the S2syn oracle's predictive as the interior.
- On a `lo`, `hi` or `cs` target, JF, CF, OF and F give the same log score (log class probability), so d_ik(JF over F) = 0 there. JF over F compares only interior distributions given the same format classes. J over F is descriptive only (`desc_gain_JF`), because J lacks F's point masses.
- Decomposition used in section 13: J over H on a target = (difference in log mass of the target's region: lo, hi, cs or interior) + (on `int` targets only, difference in log density within the interior). JF over F isolates the second term. So if JF is clearly worse than F while J beats H, J's gain must come from the first term, the mass J and H put on the end and no-move regions relative to the interior. That first term is a response-format channel.

### 3.4 Null-model constructions
- **J-perm**: for held-out id i, only z_k comes from a partner id: the partner's encoder state after the partner's first k ratings and the partner's own trial events up to its rating k. The situation vector s_{k+1} uses id i's own events before i's rating k+1. Scored on i's own rating k+1. Partner: one fixed derangement of held-out ids within `designVersion` x `deviceType` cells, drawn with `numpy.random.default_rng(36099)`, used with all 5 J seeds. Cells with one id are merged with the nearest cell of the same `designVersion` in order of `deviceType` level name.
- **Q** (z-free stop reference, revised; closes minor finding 1): the mixture predictive over the cell. For held-out id i, target k+1 and seed s, the bin probability of Q is the mean, over a fixed set M_cell of fit ids j in the same `designVersion` x `deviceType` cell, of the bin probability of J's probe at (z_jk for seed s, id i's own s_{k+1}). M_cell holds all fit ids of the cell if there are at most 500, else 500 drawn once without replacement with `numpy.random.default_rng(36098)`; the same set is used for all k and seeds. Cells with fewer than 20 fit ids are merged by the J-perm merge rule. Q and J-perm get exactly the same event terms; Q is the cell's marginal predictive over z, J-perm is one draw of z. A J-perm gain over Q cannot come from i's own event terms, nor from the probe's nonlinearity (by Jensen's inequality, a random z draw cannot beat the mixture in expectation when z holds no information about i).
- **Qplug** (descriptive): the old plug-in, z_k set to the fit-id cell mean of z_k. Reported as `ref_gain_QplugP`.

### 3.5 Dropped
- Centaur / Psych-101 is dropped as a B36 comparator. Its contents and per-experiment licences are unverified, and no pretrained model enters B36.

### 3.6 Training rules
As card section 6: numpy float64, Adam lr 1e-3 (betas 0.9, 0.999), weight decay 1e-4, batch 256, at most 300 epochs, probe check every 10 epochs, stop after 3 checks without a 0.001 nats gain, keep the best checkpoint; d chosen with seed 0 by validation probe log score, ties within 0.002 nats to the smaller d; 5 seeds from `numpy.random.SeedSequence(36036).spawn`; input normalisation from fit ids. Held-out ids are scored once, after all selection.

### 3.7 Sources and what J adds
- I-JEPA predicts "the representations of various target blocks" from "a single context block", without "hand-crafted data-augmentations" [V, arXiv 2301.08243, verify row 14]. J borrows only the idea of predicting latents instead of inputs; I-JEPA works on image blocks, not sequences.
- BYOL uses "online and target networks", the target being "a slow-moving average of the online network", with no negative pairs [V, arXiv 2006.07733, verify row 15]. J's EMA target and normalised squared-distance loss follow this form.
- VICReg: "A trivial solution is obtained when the encoder outputs constant vectors", prevented by "a simple regularization term on the variance of the embeddings along each dimension individually" [V, arXiv 2105.04906, verify row 16]. This is J-var's term.
- Mendelson et al. (arXiv 2302.11023) use "a multi-scale latent prediction objective" with "sg[.] denoting the stop gradient operator", plus a next-action cross-entropy weighted by "α" [V, verify row 18]. Their latent term has the same form as J's loss. **B36 claims no method novelty.** J differs by (a) the domain (momentary happiness ratings with known task outcomes), (b) no supervised behaviour term in J's loss, (c) an EMA target encoder (the fetched Mendelson methods name none; not verified absent), (d) the comparators H, F, JF and the same-network control C, and (e) calibration.

## 4. Scoring and statistics

- Score: log probability of the observed rating bin. Bin = [y - r/2, y + r/2] clipped to [0, 1], r = 0.01 on the `rating_scaled` scale. Low end bin: latent normal mass below 0.005; high end bin: mass above 0.995 (censored).
- Interior renormalisation (F, JF, CF, OF): interior region = [0.005, 0.995] minus the `cs` bin [cursor_start/100 - 0.005, cursor_start/100 + 0.005]. For an `int` target, score = log P(int) + log(mass of [y - 0.005, y + 0.005] intersected with the interior region / mass of the interior region). For a `lo`, `hi` or `cs` target, score = log P(class).
- d_ik(A over B) = log score A minus log score B for target k+1 of held-out id i, nats. Per-id gain g_i = mean of d_ik over k = 1 to 11 (unless a number names other k). Mean gain = sample mean of g_i over held-out ids.
- J, C, R, J-ssl, JF, CF, Q and J-perm log scores per target are the mean over 5 seeds of the per-seed log score. The seed ensemble is secondary.
- Interval: 95 percent percentile id bootstrap, B = 2000, one resample index matrix for all contrasts on an id set (`numpy.random.default_rng(22024)`). For two disjoint or overlapping id sets (S1 against primary, fit against held-out), resampling is over the union of ids and each mean uses the resampled ids in its own set.
- Band over k = 1 to 11: simultaneous 95 percent max-t band from the same bootstrap.
- Test: one-sample two-sided t test of g_i against 0 (scipy.stats.ttest_1samp), with the assumption rule and fallback of section 10.
- **Reading code** (delta = 0.02 nats per rating, owner decision O8), from the 95 percent CI (lo, hi), first match wins:
  - 2 "practically better": lo > delta.
  - 1 "better": lo > 0 and hi >= delta.
  - 0 "equivalent": lo > -delta and hi < delta (whatever the sign).
  - -2 "worse": hi < 0 and lo <= -delta.
  - -1 "inconclusive": every other case.
  An equivalence claim counts only if the whole CI lies inside the bound (TOST at 0.025 per side).
- Near-boundary flag: 1 if any CI end lies within its tolerance (section 16) of a threshold it was compared with (-delta, 0, delta), else 0.
- **Boundary-case rule (re-derivation).** A mismatch between the analyst's and the critic's value of a reading code or a 0/1 flag (reading codes, `s2syn_recovered_*`, `leak_reading_*`, `cal_J_reading`, `state_word_allowed`) is a boundary case, not a failed re-derivation, if every number the code or flag is computed from (CI ends, shares) agrees within its tolerance. In a boundary case the more conservative value is used for every reading: for recovery flags and `state_word_allowed` the value 0; for reading codes the code with the weaker claim (order of preference -1, 0, 1, 2 for positive claims; -1 before 0 for equivalence claims); for leakage readings the lower value.
- Calibration: randomised PIT, u = F(lower bin edge) + V (F(upper) - F(lower)), V uniform from a `default_rng(22024)` stream reserved for PIT. 90 percent coverage = share of targets with u in [0.05, 0.95]; 50 percent coverage = share with u in [0.25, 0.75]. PIT maximum deviation = max over 10 equal bins of |share - 0.1|; upper bound = 97.5th, lower bound = 2.5th bootstrap percentile.
- Per-id spread: 10th, 50th and 90th percentile of g_i, share of ids with g_i > 0, SD of per-id 90 percent coverage over 11 targets divided by 0.0905 (binomial SD for 11 targets at 0.9).

## 5. Hypotheses

Primary number: `h2_gain_JH`. Expected values are the owner prior from the card (J over H: -0.05 to +0.03 nats).

- H1 (effect, sanity, P1): J beats P. g(J over P) > 0.
- H2 (effect, main, question 1, P2): J beats H. g(J over H) > 0.
- H2e (null, P2 expected reading): J and H equivalent within plus or minus 0.02 nats per rating.
- H3 (effect, objective test, question 2, P3): J beats C. g(J over C) > 0.
- H3e (null): J and C equivalent within plus or minus 0.02 nats per rating.
- H4 (effect): C beats H. g(C over H) > 0.
- H5 (effect, format-matched interior test): JF beats F. g(JF over F) > 0.
- H6 (effect, P4): mean over ids of the per-id OLS slope of d_ik(J over H) on k (k = 1 to 11) > 0.
- H7 (effect, P5): J beats R. g(J over R) > 0.
- H8 (null, P6): J is calibrated: 90 percent coverage CI inside [0.88, 0.92], 50 percent coverage CI inside [0.48, 0.52], PIT maximum deviation upper bound at most 0.01.
- H9 (effect, format-matched learned versus closed form): CF beats F. g(CF over F) > 0.

## 6. Order of work

### 6.1 Gates (stop rules), in this order
1. Code checks on synthetic data: gradient check (relative error < 1e-5 per parameter block), causality check (changing ratings k+1 to 12 leaves z_k bitwise unchanged). Failure stops the script.
2. P and H (and F's concentrations) are fitted on primary training ids. No held-out score is computed yet.
3. Synthetic scenarios S0, S1syn, S2syn (section 6.2). S0 stop rule: the script stops if `s0_gain_JP_ci_low` > 0 and `s0_gain_JP_ci_high` > 0.005 (J beats the true generating model P). J over H on S0 is the capacity-cost number and has no stop.
4. Anchor gate on real held-out data, before any J, C, R, F, JF or CF number is read: `n_ids_heldout` must equal 10,159 exactly and `anchor_HP_gain` must lie within 0.003 nats of 0.618. Source: B22 C1, "0.618 nats per rating (CI 0.604 to 0.631, 10,159 ids)" [unverified in this run; second-hand quote of `lines/character-model.md` line 26 in `cards/B36.md:16`, synthesizer r20261116225329-4b9191]. If either fails, the run returns to the lab head.
   Secondary anchors (closes minor finding 6, report only, no stop): `anchor_HP_gain_ci_low` against 0.604 and `anchor_HP_gain_ci_high` against 0.631, each within 0.003, giving `anchor_secondary_ok`. Same source and same tag [unverified in this run]. B22's excluded-id count is not quoted in any file I can read, so `n_ids_excluded` is reported but is not an anchor until a task with read access to the B22 report supplies the value. A secondary mismatch is reported to the lab head next to the result. B22's bootstrap method is unread, so a CI-end mismatch is weaker evidence than a point mismatch.
   Before stage 5 a task needs read access to `lines/character-model.md` or the B22 report so that 0.618 (CI 0.604 to 0.631, 10,159 ids) can be quoted [V] (lab head note to the runner).
5. Null model (section 7), before any J over H number is read.

### 6.2 Synthetic scenarios (sensitivity of a null)
Inputs (events, covariates, `cursor_start`) are the real masked-table inputs; ratings are simulated from the named model by drawing from its predictive distribution and rounding to the nearest integer slider point, clipped to 0 to 100. Simulated held-out sets have the same ids and sizes as the real primary split. In every scenario P, H and F's concentrations are refitted on the simulated training ids before J and C are scored.
- S0: ratings from P. Stop rule above. `s0_gain_JH` is the capacity cost.
- S1syn: ratings from H with individual parameters drawn from H's fitted population distribution. `s1syn_gain_JH` is the capacity cost when H is true.
- S2syn: ratings from H plus a per-id two-regime Markov mood state (start regime 50:50, switch probability 0.1 per trial, regime offset +a or -a added to H's mean). Amplitude a is set by bisection (scipy.optimize.brentq on a in [0, 0.5], 2,000 simulated calibration ids, seed 36201) so that the oracle (the true generative model, forward filtering over the two regimes) beats H by 0.02 nats (level d1) and by 0.04 nats (level d2), each within 0.003 nats on the calibration ids. A full-size dataset per level (seed 36202 for d1, 36203 for d2) is then trained and scored exactly as the real run (J and C, grid selection, 3 seeds; scale-down in section 17).
- **Format-matched scoring on S2syn (closes major finding (b)).** On each level, F's hurdle is fitted on the simulated training ids, and JF, CF and OF are built as in section 3.3 from the J, C and oracle predictives already computed. No extra network is trained. Numbers: g(JF over F), g(CF over F) and the oracle gap g(OF over F) on simulated held-out ids, with CIs and reading codes. The amplitude stays the one calibrated against H; g(OF over F) is reported and may be below delta, because part of the planted effect falls on end and no-move mass. That makes JF recovery harder, the conservative direction for a format reading.
- **Recovery rule.** For a pair (M over B) in {J over H, C over H, JF over F, CF over F} and level L in {d1, d2}: recovered share = g(M over B) / oracle gap on L, where the oracle gap is g(oracle over H) for the H pairs and g(OF over F) for the F pairs. M recovers L if and only if both hold: (a) the reading code of g(M over B) on L is 1 or 2, and (b) the recovered share is at least 0.5. If the oracle gap is at most 0, the share is NaN and the flag is 0. Flags follow the boundary-case rule of section 4.
- **Reading of a real-data null on H2** (code 0, -1 or -2), fixed now:
  - J over H recovers d1: "no structure of the planted type (a two-regime offset on the mean) at or above delta that this network finds".
  - recovers d2 but not d1: "none of the planted type at or above 2 delta; inconclusive between delta and 2 delta".
  - does not recover d2: "inconclusive about structure"; the card's "nothing beyond H" sentence is not allowed.
  - The same rule with C over H applies to H4. The recovery claim covers only the planted structure type.
- The H5 and H9 null readings use JF over F and CF over F recovery the same way (section 13).

### 6.3 Main analysis
All numbers in section 18 on the primary split, then S1, S2 and robustness.

## 7. Null model

If nothing interesting is going on, J's latent holds no individual information: a latent built from another person's ratings and events predicts an id's next rating no better than the cell's marginal predictive over latents. The script builds J-perm and Q (section 3.4).
- Stop rule: if `null_gain_JpermQ_ci_low` > 0, the run stops with the label "leakage or population misfit" and returns to the lab head.
- Reported: `null_gain_JpermQ`, `null_gain_JJperm` (own z over partner z, the individual signal), `null_gain_JpermP` (descriptive), `ref_gain_QP` (Q mixture over P), `ref_gain_QplugP` (plug-in over P, descriptive).
- Note: J-perm partners are held-out ids and Q's mixture is over fit ids. If J's z distribution on fit ids differs from that on held-out ids, the stop can fire; that is the "population misfit" half of the label, and `gap_diff_JH` (section 11) helps tell it apart.

## 8. Falsification test

H2 (J beats H) is shown wrong if `h2_gain_JH_ci_high` < 0. Its practical form ("J better than H by at least delta") is shown wrong if `h2_gain_JH_ci_high` < 0.02 nats per rating. `falsification_stat` = `h2_gain_JH_ci_high`. This test runs whatever the null model shows, unless a stop rule fires.

## 9. Format, strata and group mandate

The main predictor is the model, a within-id contrast, so it does not correlate with any grouping. But design version is a likely confounder of response format (cursor start fixed at 50 in dv12, random 25 to 75 in dv345 [V, verify row 9]), and rater resolution is a second format channel. So each is planned with full-sample, per-stratum and heterogeneity numbers.
- Format-matched: JF over F (H5), CF over F (H9), F over H (`fmt_gain_FH`), J over F descriptive.
- By `design_stratum`: g(J over H) and g(JF over F) in dv12 and dv345, each with CI. Heterogeneity: z = (est_dv12 - est_dv345) / sqrt(se_dv12^2 + se_dv345^2), se = bootstrap SD, two-sided normal p.
- By `rater_noninteger`: g(J over H) in integer and non-integer raters, CIs, heterogeneity z as above. Rule: if `n_ids_rnonint` < 200 or `n_ids_rint` < 200, the stratum is "not estimable", its gain and CI are NaN, and `het_rater_JH` is dropped from family B (2 tests). The codebook says ratings are integers [V, verify row 8]; the card cites B33's 55.0 percent non-integer first plays [unverified]. The observed share is reported at stage 5 next to the codebook statement.
- Interior against end bins: per id, mean of d_ik(J over H) over end-bin targets and over interior targets; ids with no target in a class are left out of that class, counts reported. Conditional on the observed bin, so descriptive, CIs, no test.
- End and no-move mass: observed end-bin share and `cs` share; mean predicted end-bin probability of J, H and F (JF and CF share F's).
- Group differences are judged by the per-stratum CIs and the heterogeneity test, never by significance in one stratum and not the other.
- Limit: JF over F separates interior structure from the end and no-move classes only. Other format channels (rounding to multiples of 5 or 10, a personal interior SD) are not separated. A JF over F gain reads as "interior predictive structure beyond the format classes", not as "mood" (critic causal verdict: plausible, not tested).

## 10. Assumption rule and fallback (closes the carried fallback condition and minor finding 2)

Before each one-sample t test on per-id values (gains g_i or slopes), including stratum tests:
- Shape of the per-id values: |skew| <= 2 (scipy.stats.skew, bias=False) and excess kurtosis <= 7 (scipy.stats.kurtosis, fisher=True, bias=False). No normality p-value test (with n near 10,000 any such test rejects).
- Independence: by design, one first play per id, ids are units. Not tested. Person duplicates are handled by the leakage analysis (section 11).
- Homogeneity of variance: not applicable to one-sample tests. The heterogeneity z tests use bootstrap SEs, which do not assume equal variance.
- No transform is ever applied.
- **Fallback (chosen option: studentised bootstrap).** If either cut-off fails, that test switches to a two-sided bootstrap-t test of the mean on the shared resample matrix (B = 2000, `default_rng(22024)`): for each resample b, t*_b = (mean*_b - mean_obs) / (sd*_b / sqrt(n)); t_obs = mean_obs / (sd_obs / sqrt(n)); p = (1 + count(|t*_b| >= |t_obs|)) / 2001. This test does not assume symmetry of the per-id values, which is exactly what fails when |skew| > 2. The sign-flip test is dropped. The CI stays the 95 percent percentile id bootstrap in both cases. Which test ran is written per contrast in `test_used_<name>` (0 = t, 1 = bootstrap-t) in the result file.

## 11. Leakage rule (not tied to point estimates)

- `diff_prim_s1_JH` = g(J over H) on primary held-out minus on S1 held-out (all models refitted on S1), CI by the union bootstrap. `diff_prim_s2_JH` = g(J over H) on all primary held-out minus on S2 ids, paired bootstrap. The same for JF over F (`diff_prim_s1_JFF`, `diff_prim_s2_JFF`).
- Reading per contrast (`leak_reading_JH`, `leak_reading_JFF`): -1 "sensitive" if either difference has CI low > 0; 1 "robust" if both difference CIs lie inside (-delta, +delta); else 0 "unresolved".
- Population shift: `s1_P_shift` = mean per-id log score of P on S1 held-out minus on primary held-out, with union-bootstrap CI.
- S2 demographic selection: `s2w_gain_JH`, post-stratified to the primary held-out distribution over `design_stratum` x `deviceType` x `isFemale` x age tertile (cut points from primary training ids; cells with fewer than 20 S2 ids pooled into one "other" cell), CI with weights recomputed in each resample.
- **Fit against held-out gap (revised, closes minor finding 3).** Both gaps use the same id sets: fit ids against primary held-out ids. `gap_fit_held_J` = mean per-id log score of J on fit ids minus on held-out ids; `gap_fit_held_H` = the same for H (H refitted on training ids as everywhere; fit ids are a subset of them). `gap_diff_JH` = their difference, union-bootstrap CI over fit plus held-out ids. CI low > 0 reads as memorisation by J beyond H's.
- Stage 5 item: count suspected duplicate profile groups that cross the explore/confirm boundary, runner-side tally of `profile_key` only; otherwise "not computed". Confirmation-side ids are never read by an agent.

## 12. Multiplicity

- Family A (main contrasts, Benjamini-Hochberg, FDR 0.05), eight p values: h1 J over P, h2 J over H, h3 J over C, h4 C over H, h5 JF over F, h6 slope J over H, h7 J over R, h9 CF over F.
- Family B (heterogeneity, Benjamini-Hochberg, FDR 0.05): het_dv_JH, het_dv_JFF, het_rater_JH (dropped by the rule in section 9 if a rater stratum has fewer than 200 ids).
- Equivalence and calibration readings (H2e, H3e, H8) use the 95 percent CI against the bound and get no correction. Leakage, spread, P9, P10, stale-z, synthetic and secondary numbers are rule-based or descriptive, no p values.

## 13. Reading of P3, P9, static against dynamic, and the product table

- P3 (J over C): J's early stopping and d use the probe's rating log score on validation ids. "No rating reconstruction" holds for the loss, not for selection. J over C tests the objective plus rating-based selection. J-ssl (d fixed at 8, stopping on JEPA loss) is reported next to it, no decision.
- P9 (descriptive): held-out R squared of an OLS map (fit on fit ids) from z_k to H's posterior mean individual intercept and to H's posterior noise level, at k = 5 and k = 11, for J and for R. A high R squared shows that z contains what H contains. It does not show that H's variables are sufficient or correct.
- **Static against dynamic (closes minor finding 5).** J's gain could be better amortised estimation of static person parameters, not a changing state. Stale-z check on targets k+1 = 8 to 12 (k = 7 to 11): J-stale uses z_6 (encoder state after rating 6) with the id's own current s_{k+1}; H-stale uses H's posterior over individual parameters after ratings 1 to 6, with the id's own current kernel sums. Numbers: `fresh_gain_JH_k7` (J over H on these targets, both up to date), `stale_gain_JH` (J-stale over H-stale), `stale_change_JH` = fresh minus stale with paired id bootstrap CI, and `stale_loss_J` (J over J-stale), `stale_loss_H` (H over H-stale). `state_word_allowed` = 1 if `stale_change_JH_ci_low` > 0 (J's advantage shrinks clearly when both are frozen), else 0. Descriptive, no p value.
- **Product table (card section 8), revised (closes the major finding).** The product sentence says "learned person representation". It says "learned person state" only if `state_word_allowed` = 1.
  1. "A learned person representation is worth building" needs all of: `h2_reading` = 2, `h5_reading` in {1, 2}, `leak_reading_JH` = 1, `leak_reading_JFF` = 1, and `gain_JFF_dv345_ci_low` > 0 (the gain is not carried only by dv12).
  2. J beats H (`h2_reading` in {1, 2}) and `h5_reading` = 0, and `s2syn_recovered_JFF_d1` = 1: "the J over H gain is response format (end and no-move classes), not interior structure of the planted type at or above delta".
  3. J beats H and `h5_reading` = -2, and `s2syn_recovered_JFF_d1` = 1: the same format reading. Why -2 may read as format: by the decomposition in section 3.3, JF over F is the within-interior term of J over H. If that term is clearly negative while J over H is positive, J's gain comes from the region-mass term, which is format. The recovery condition is still required so that a JF that cannot find interior structure is not read as evidence.
  4. `h5_reading` = -1: "unresolved between interior state and format". Never read as format.
  5. `h5_reading` in {0, -2} but `s2syn_recovered_JFF_d1` = 0: the H5 result reads "inconclusive between interior state and format". If `s2syn_recovered_JFF_d2` = 1, add "interior structure of the planted type at or above 2 delta is absent; between delta and 2 delta unresolved". If neither level is recovered, nothing about interior structure is said.
  6. H9 (CF over F) is read the same way with `h9_reading` and `s2syn_recovered_CFF_d1/d2`.
  7. "Nothing beyond H" (J and C not better than H) is allowed only under the S2syn recovery rule for J over H and C over H (section 6.2).
  8. J over F is descriptive and never enters the product reading.
- H-only and P-only numbers (`anchor_HP_gain` and its CI ends, `cal_H_*`, `endmass_H`, `gap_fit_held_H`, `stale_loss_H`) are anchor or reference values and known results (Rutledge-type model, B22), not findings.

## 14. Carried conditions and critic findings: how each is closed

Round 2 critic (run 1f71a0) as ruled by the lab head (run 8b917b):
- Major (a), product reading: format read only at `h5_reading` = 0, or -2 with the stated reason (section 13 items 2 to 4); -1 reads "unresolved". Closed.
- Major (b), H5 null without sensitivity: JF over F and CF over F scored on S2syn d1 and d2 with the same recovery rule, oracle gap from OF (section 6.2); the format reading requires JF recovering d1, else the plan says which level is recovered and the null reads inconclusive (section 13 item 5). Closed.
- Minor 1, Q nonlinearity: Q is the mixture predictive over the cell's fit-id z_k; plug-in kept as `ref_gain_QplugP` (section 3.4). Closed.
- Minor 2 and the carried stage 3 fallback condition: fallback switched to a studentised bootstrap (bootstrap-t) on the shared resample matrix; sign-flip dropped (section 10). Closed.
- Minor 3, gap ids: both gaps on fit ids against held-out ids (section 11). Closed.
- Minor 4, recovery flag boundary: general boundary-case rule with conservative values (section 4). Closed.
- Minor 5, static against dynamic: stale-z numbers and the "representation" wording (section 13). Closed.
- Minor 6, anchor: kept as gate, tagged unverified; CI ends added as secondary anchors; `n_ids_excluded` not an anchor because no readable B22 value (section 6.1). Open for [V] until a task can read the line file or B22 report (runner note).

Earlier carried conditions (closed in revision 1, unchanged unless noted):
- Charter fit, rating link only: section 1.
- Study 1 v5 / v7: section 1 (v5 per charter); card text at next synthesize.
- P9 descriptive: section 13.
- JEPA / BYOL / VICReg sources and Mendelson methods, no method novelty: section 3.7.
- Psych-101 / Centaur dropped: section 3.5.
- C as supervised prefix embedding, J over C as the objective test: sections 3.2, 5.
- Selection uses ratings: section 13, J-ssl.
- S2syn sized at delta and 2 delta with the recovery rule: section 6.2 (now also for the F pairs).
- Response format: sections 3.3, 9, 13.
- P inputs and J-perm: sections 3.1, 3.4 (Q revised).
- Leakage rule, P shift, reweighted S2: section 11.
- S0 stop on J over P only, J over H as capacity cost: section 6.1 item 3.
- Duplicates: sections 2.4, 11; crossing count at stage 5.
- For stage 5 (named, rules fixed now): masked derived table and hash (2.3); ratings per first play by `designVersion`, rating 1 before trial 1, share of incomplete first plays, counted in units (2.1); choice coding asserted against `dataHdr` (2.2); `n_ids_rnonint` minimum rule (9); boundary-case rule (4); duplicate groups crossing the lock (11); [V] quote of the anchor (6.1).

## 15. Defaults where the card or sources are ambiguous

- Bin width r = 0.01, end bins at 0.005 / 0.995 (card defers to B22 item 5, unread).
- CR, EV, RPE as in 2.2 (B22 item 6, unread).
- First-play inclusion as in 2.1 (B22 plan section 2, unread).
- P's definition as in 3.1 (B22 plan section 3, unread).
- The anchor gate (0.618 within 0.003 and 10,159 ids exactly) guards all four.
- Shape cut-offs |skew| <= 2, excess kurtosis <= 7 (usual West, Finch and Curran 1995 guide values [unverified, from memory]).
- J-ssl latent size fixed at 8.
- Recovery share minimum 0.5 (lab head's value).
- Q mixture size cap 500 fit ids per cell (compute bound; Monte Carlo error is far below the 0.01 tolerance [assump.]).
- Stale-z freeze point after rating 6 and targets 8 to 12 (lab head's values).

## 16. Tolerances (for the blind re-derivation), fixed before data

- Counts and set sizes: 0 (deterministic from hashes and inclusion).
- Numbers from P, H, F only: 0.003 nats for gains and CI ends (deterministic fits; only bootstrap and optimiser noise), 0.003 for coverages and masses.
- Numbers involving a trained network (J, C, R, J-ssl, JF, CF, Q, Qplug, J-perm, stale J, synthetic): 0.01 nats for gains and CI ends (owner decision O3 floor; a critic retrains from the plan and cannot match weights; 5-seed means over about 10,000 ids keep run-to-run differences below this in expectation [assump.]), 0.002 for per-k slopes, 0.01 for coverages, 0.005 for PIT deviations, 0.02 for R squared, 0.05 for p values, 0.3 for heterogeneity z. If 3 times the dry-run seed SD exceeds 0.01, that is reported as a finding; tolerances do not change after data.
- Synthetic recovered shares: 0.5 at d1 (0.01 / 0.02) and 0.25 at d2 (0.01 / 0.04), for all four pairs. Oracle gaps against H: 0.003 (target set by bisection). Oracle gaps against F (OF over F): 0.005 (not calibrated by bisection, a derived closed-form score on simulated data).
- Reading codes and 0/1 flags: 0, with the boundary-case rule of section 4.
- Network selection integers (`sel_d_J`, `sel_d_C`): 0; a mismatch is reported, not read as an error in the gains.

## 17. Compute and scale-down

Sandbox wall per run: 1800 s, checkpointed. Training runs: primary J and C (3 grid points plus 4 more seeds each, 14), J-ssl (5), S1 J and C (14), S2syn J and C at 2 levels (grid seed 0 plus 3 seeds: 4 runs each, 16), S0 and S1syn J (seed 0 plus 2 seeds at the selected d, 6). New in revision 2, no extra training: F refits on S2syn (closed form), Q mixture scoring (about 10,159 x 11 x 500 x 5 bin probabilities), stale-z rescoring. Fixed scale-down order, decided from dry-run timings only, before real data, written to the dry-run result file: (1) S0, S1syn and S2syn seeds 3 to 1; (2) main seeds 5 to 3; (3) grid {4, 8, 16} to {8}; (4) epochs 300 to 150; (5) Q mixture cap 500 to 200. Effect on rules: scores are means over fewer seeds; reading rules, delta, the recovery rule and tolerances do not change; `seed_sd_JH` is reported so the extra noise is visible. With one synthetic seed the recovery rule is harder to pass, the conservative direction for reading a null. Bootstrap B = 2000 is never scaled down.

## 18. Key numbers

The full list with meanings is in the structured output of this run and is the binding list. Names are written by scripts exactly as given. Each gain is on the primary held-out ids, k = 1 to 11, unless the name says otherwise. New in revision 2: `anchor_HP_gain_ci_low`, `anchor_HP_gain_ci_high`, `anchor_secondary_ok`, `ref_gain_QplugP`, `h9_reading`, the `s2syn_*_JFF_*`, `s2syn_*_CFF_*` and `s2syn_oracle_gap_OFF_*` numbers, `s2syn_reading_CH_d1/d2`, and the stale-z numbers. Changed meanings: `null_gain_JpermQ` (Q is the mixture), the `h*_p_adj` fallback (bootstrap-t), `gap_fit_held_H` and `gap_diff_JH` (same ids).
