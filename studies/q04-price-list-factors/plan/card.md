# Q04: How many cross-family person factors predict a person's switch rows on a held-out family of price-list screens, beyond demographics and ability, and do they follow option content or row position?

Mode: exploratory. Tier: 1. New human data: no.
Revision round 8 (project labQ-q04, stage 2-data). Same id and file as before, because this is a project card. The question is unchanged.
Answers critic verdict REVISE r20261026104746-02b906 (stage 2, round 3), the lab head plan r20261026104900-b46496 and the screenshot read in verify r20261026144756-0e2a90 (`notes/verify/Q04-stage2-screenshots-round5.md`). Also uses `notes/verify/Q04-stage2-gates-round3.md`, `round4.md`, `notes/verify/Q04-survey-document-gates.md`, the register row `data/catalogue/econographics.md`, the column list `data/catalogue/econographics.columns.json`, `data/plans/econographics.md` and `data/plans/econographics-units.md`.
Rank: secondary card for the charter (see Charter fit). It does not test a dynamic state.

## Tag convention in this card

- [V] = I read the file in this run and quote it.
- [V-note] = a verify or novelty run read the source and its note quotes it; I did not re-read the source.
- [V-ledger] = the critic or lab head quotes the ledger record; the record itself is not a file in this worktree.
- [S-note] = the note has only a snippet, a tool summary or an inference.
- [unverified] = nobody has checked it.
- "my arithmetic" / "my reasoning" = my own calculation or argument from tagged facts.

## What changed since round 7

1. Critic major 1 (sample plan), fixed. "Which persons the analysis uses" now restricts every fit, CI and label at stages 3 to 5 to exploration units, starting with the 200-person pilot named in the charter. No value of the 380 confirmation units is read before the owner approves a confirmatory phase. The line "the pilot carries no rule" is removed. Power is restated for n = 200 (SD limit about 0.24 nats) and for bands of about 67 (about 0.14). Using more than the pilot is written as an owner question, not a recommendation.
2. Critic major 3 (screen pages unread), closed at screenshot level by verify round 5 [V-note]. All 26 screens were read (PDF pages 15 to 103). WTP is not reversed. No screen changes group. The orientation table is relabelled "screenshot-level" and carries the walk-through date caveat.
3. Critic major 2 (Gate 1), not closable by this role. It needs the `split` and `data_units` tasks (both in the project's allowed tasks). Status re-checked in this run: `data/plans/econographics-units.md` line 3 still reads "No data values were read" [V], and the glob in this run finds no split, pilot or manifest file [V]. Gate 1 now names the two tasks and adds the sentinel check from verify round 5.
4. Minor (records): the split counts now cite the ledger split record (r20261026103746, 620/380, units = rows in all four tables, per-table explore sha256 values) [V-ledger]. The card's two-part memorisation label is stated to override the memorisation run's single "medium" and the data plan's "High for published summaries".
5. Minor (stage 3): a pre-specified response-quality screen-out sensitivity is added (see Sensitivities).
6. New from the screenshots: second-row dominated choices trigger an overridable "Are you sure?" warning, so c2 measures a confirmed choice; row direction is the same on all 26 screens; D has no pre-ticked corners. These are written into Control set C, Orientation and Outcome coding.

## Question

A person representation with k cross-family latent factors (k = 0, 1, 2, ...) is estimated from a person's screens outside one screen family. How well does it predict that person's switch rows on the held-out family, for persons whose data did not train the model, compared with a population model that already knows the person's demographics, ability and response-style indices? Are the predicted probabilities over the offered rows calibrated? Does the cross-family signal follow option content (which side holds the risky against the sure or safer option) or a tendency to switch early or late in a list, possibly stronger in one list layout?

## Data facts the design rests on

- 26 MPL screens, one wave, one id `caseid`, no wave variable [V-note]. Rows per table 1,000; the UNF on caseid is identical across the four tables [V, `data/plans/econographics-units.md` line 20].
- Split: 620 exploration and 380 confirmation persons by `caseid`, split record r20261026103746; units_explore = rows_explore = 620 in all four tables, so caseid is unique; the record holds a per-table explore sha256 [V-ledger, critic r20261026104746-02b906]. I could not read the hash values themselves; they are not in the worktree.
- Outcome columns, exactly 26 [V-note, columns JSON lines 165-268 as read in round 7]:
  - `probWeightMPL1FirstRHSRow` to `probWeightMPL4FirstRHSRow`
  - `timeDiscountMPL1FirstRHSRow`, `timeDiscountMPL2FirstRHSRow`
  - `riskAversionMPL1FirstRHSRow` to `riskAversionMPL4FirstRHSRow`
  - `lossAversionMPL1FirstRHSRow` to `lossAversionMPL4FirstRHSRow`
  - `compoundUrnsMPL1FirstRHSRow`, `compoundUrnsMPL2FirstRHSRow`
  - `distPreferenceMPL1FirstRHSRow` to `distPreferenceMPL4FirstRHSRow`
  - `ambAversion1FirstRHSRow`, `ambAversion2FirstRHSRow`
  - `WTA1FirstRHSRow`, `WTA2FirstRHSRow`, `WTP1FirstRHSRow`, `WTP2FirstRHSRow`
- Withheld-derived columns: every `*Min` and `*Max` column and every derived measure. Naming differs from the outcomes: `ambAversionMPL1Min` against `ambAversion1FirstRHSRow`, `WTACertaintyMPL1Min` against `WTA1FirstRHSRow`, `WTPCertaintyMPL1Min` against `WTP1FirstRHSRow` [V-note, columns JSON lines 177-188, 263-268]. Stage 3 writes `vocabulary.csv` with two lists, "outcome" and "withheld-derived", with these exact names.
- Base of `FirstRHSRow` (0 or 1) and the never-switch code: unknown. Every document route is closed (DDI has no value labels, the transform do-file never uses these columns, Aguiar 2026 does not state them) [V-note, rounds 3 and 4]. Only the Gate 1 tabulation is left.
- How the authors code never-switch in Min/Max terms [V-note, round 4, do-file lines 101-104, 137-138, 312-313]: on D a missing Min or Max; on T a sentinel in Min; on standard screens values such as `Min == -1000`, `Max == 12000`. Verify round 5 notes that -1,000 and 12,000 are the first and last row amounts of the blue/brown risk urn (PDF p. 84), so these look like the pre-ticked corner rows, not values outside the ladder [unverified reading; Gate 1 checks it].
- The interface enforces a single crossover: pop-up "Error: too many cross-overs" [V-note, screenshots p. 40].
- Rows per screen: 13 to 20 [V-note]. Never switching is possible only on T and D [V-note, screenshots p. 15, 19, 93-103].
- Dominance warning: a dominated second-row choice gives an "Are you sure this is what you want?" pop-up with "Yes. Continue" [V-note, screenshots p. 27-28, 36, 79-80]. So a second-row switch in the data was confirmed by the respondent.
- Not in the deposit: dominated-choice flags, screen order, response times [V-note].
- Demographics: `birthyr`, `gender`, `educ` (1 to 6, 8 "Skipped", 9 "Not Asked"), `faminc` (1 to 16 plus 97), `pew_churatd_pdl`, `weight` [V-note]. Ability: ICAR scores and a three-item `CRT` [V-note].
- Fielding: the do-file uses 2016 as the survey year (`gen age = 2016 - birthyr`); fielded by YouGov [V-note, round 4]. Survey length "approximately 60 minutes" [V-note, screenshots p. 3, read in round 7].
- Screen order: randomised among 24 orders, not recorded; T always first, D always after the risk modules, other families in fixed slot sets [V-note, `notes/verify/Q04-survey-document-gates.md`]. The walk-through agrees for its one path (T "Section 1 of 16", D "Section 12 of 16") [V-note, screenshots p. 14, 90].

## Orientation of the screens (basis of R2): screenshot-level

Source: one tester walk-through in the Screenshots PDF, pages 15 to 103 [V-note, verify round 5, section 3]. Caveat: the walk-through is probably dated April 2017 (T screen "45 days (May 21)", menu bar "Thu", URL "Expires=1491758004"), while the do-file uses 2016 as survey year. That the screenshots show the fielded instrument, and that sides and order were not randomised per respondent, could not be verified.

General fact: on all 26 screens the left option is fixed and the right option improves down the list ("The options on the left are always the same, while those on the right change — getting better and better", p. 6) [V-note]. So row direction is the same on all screens; plus and minus screens differ only in what sits on the left.

| Group | Screens | n | Left (fixed) option | Right option down the list | Later switch means | Prefill (walk-through) |
|---|---|---|---|---|---|---|
| plus | U (6), M (4), X (2), WTA (2) | 14 | lottery | sure amount rises | less risk averse or higher valuation | both corners pre-ticked where both ends are on the page; ambiguity and X cut off at the bottom |
| minus, sure left | P1-2 (2), WTP (2) | 4 | sure amount ("Keep 10,000 points" on WTP1, p. 33-35) | lottery improves, or purchase price falls | more risk averse or lower valuation | both corners pre-ticked |
| minus, safer lottery left | P3-4 (2) | 2 | higher-probability lottery | lower-probability lottery, prize rises | more risk averse | both corners pre-ticked |
| not oriented | T (2), D (4) | 6 | | | not in any plus or minus group | T: first row only; D: none |

Mapping of on-screen urn and gain/loss screens to column names is verify's reading from content [unverified]; it changes no group, since those screens share one layout.

Consequences:
- No screen changes group against round 7, so the model L identification note stands: F- rests on 6 screens in 2 families (P and WTP).
- On the 18 screens with a sure option, "content" cannot be told apart from a certainty or simplicity preference. P3-4 separate a certainty preference from risk, not a safer-side preference from risk. The card says "option content", never "risk tolerance" or "valuation".
- Layout is confounded with group: all 14 plus screens share the lottery-left layout. Only the 6 minus screens break this.
- D gets no group for a content reason: it has no risky or sure side. Per-respondent reversal of D could not be verified.
- T: no orientation fact. T gets no group.

## Primary partition: leave-one-screen-family-out

| Family | Outcome columns | n | Why grouped | Specific factor |
|---|---|---|---|---|
| U, urn | `ambAversion1-2`, `riskAversionMPL1-2`, `compoundUrnsMPL1-2` | 6 | identical ladders across the three urn types [V-note] | free-sign loadings |
| P, probability weighting | `probWeightMPL1-4` | 4 | MPL1 and 3, MPL2 and 4 share ladders [V-note] | free-sign loadings |
| V, valuation | `WTA1-2`, `WTP1-2` | 4 | same lotteries, opposite content side [V-note] | free-sign loadings |
| D, distributional | `distPreferenceMPL1-4` | 4 | MPL1 and 2, MPL3 and 4 share ladders [V-note] | free-sign loadings |
| M, mirrored gains and losses | `riskAversionMPL3-4`, `lossAversionMPL3-4` | 4 | sign mirrors, same on-screen orientation [V-note] | free-sign loadings |
| T, time | `timeDiscountMPL1-2` | 2 | same domain | +1 testlet |
| X, mixed gambles | `lossAversionMPL1-2` | 2 | same section, same orientation [V-note] | +1 testlet |

(Each name stands for the `...FirstRHSRow` column.) Total 26, 7 families. Aguiar 2026 uses different domains [S-note], so its urn domains differ from this U family (carried condition).

## Which persons the analysis uses

- Confirmation units: the 380 confirmation persons of split r20261026103746 are not read at stages 3 to 5. No outcome, covariate summary, fit, CI, label, timing run or convergence check uses them. They stay untouched until the owner approves a confirmatory phase with a frozen pre-registration.
- Exploration units: every fit, CI and label at stages 3 to 5 uses exploration units only.
- Analysis sample: the 200-person pilot inside the 620 exploration persons, fixed by Gate 1 (sort by sha256(caseid + "labQ-q04-pilot"), first 200), as the charter states ("analyse the 200-person pilot subsample of the exploration part").
- The 420 exploration persons outside the pilot are not used either, unless the owner decides otherwise (Owner questions). Timing and the model L recovery check use simulated data, not these persons.
- Stage 2 (now): pilot only, and only the Gate 1 tabulation. No outcome summary, no model fit.

## Procedure

- Folds: for each of Rp = 5 repeats, the 200 pilot `caseid` values are split into K = 5 folds of 40 (grouped by person, stratified by education band). Fold assignment is drawn once per repeat with a seed fixed in the stage-3 plan, and shared by all models and all 7 family splits, so model contrasts are paired.
- In each family split f and fold: the model is fitted on training persons (160) using all 26 screens. Test persons contribute only part A (the other six families); their cross-family scores are estimated from part A with part-A specific factors integrated out, and they are scored on part B (family f) with family f's specific factor integrated out.
- Per-person gain: for each person i, model pair and family f, the out-of-fold log-likelihood difference per held-out screen, averaged over the 5 repeats.
- Primary aggregate: mean over the 7 families of the mean per-screen gain within the family. Per-family gains are reported.
- Sign alignment: in each fold fit, the sign of theta_1 and of each eta_f is set to correlate positively with the full-pilot fit. No content sign is imposed.

## Uncertainty (F2 and F3)

Held-out gains:
- Primary CI: B = 2,000 bootstrap replicates resampling pilot persons with replacement over the fixed per-person gains (each person's 7-family vector moves as one unit). Percentile 90 percent CIs. No refit inside.
- Known limit: this CI ignores refit variance. The repeat-to-repeat spread is reported beside every CI.
- Refit check (F3), descriptive only, never in a label: Bf = 100 replicates, persons resampled, folds assigned by unique `caseid` (all copies of a person in one fold), models refit, for the R1 contrast only, K = 5, one repeat. Reported: the ratio of refit CI width to primary CI width, with its 5th and 95th percentiles from a person bootstrap over the 100 replicates. No threshold, no flag in any label.

Loading and correlation quantities (F2):
- From full-pilot fits of model L and of E + R, not from held-out folds.
- Primary CI: refit person bootstrap, Bb = 200 replicates (pilot persons resampled, model L refit on each). Percentile 90 percent CI for corr(F+, F-) and for each reported loading.
- Parameterisation: corr(F+, F-) = tanh(z) with z free; loadings constrained positive are estimated on the log scale.
- Boundary handling: a replicate is "at boundary" if |corr| > 0.99, a constrained loading is below 0.01, or a specific-factor variance is below 0.01. Boundary replicates stay in the percentile CI with their values. Non-converged replicates are refit once with new starting values; if they fail again they are dropped and counted. If more than 10 percent of replicates are at boundary or dropped, condition (i) of R2 is "undetermined (boundary)".
- Check: a profile-likelihood 90 percent CI for corr(F+, F-) on the full pilot (about 20 profile points). If its upper end and the bootstrap upper end fall on different sides of 0, condition (i) is "undetermined (CI method)".
- Least favourable rotation of E + R: description only (both ends of the admissible interval and its width), bootstrap CI from the same 200 replicates. In no rule.

## Outcome coding

- Each screen is one ordered categorical item: normalised row position p = (j - 1) / (J - 1) of the first right-hand choice among the J free (not pre-ticked) rows. On T and D, "never switch" is an extra end category. On D, which has no pre-ticked corners, both all-left and all-right are possible [V-note, screenshots p. 93-103]; the coding of both comes from Gate 1.
- Row base and codes come from Gate 1. A screen whose `FirstRHSRow` does not map onto Min/Max and the ladder is dropped before any outcome is seen. If a family, the plus group or the minus group loses all its screens, the card returns to the critic.
- D: a missing Min or Max is the authors' never-switch signal [V-note]. Gate 1 records whether `FirstRHSRow` is missing or a sentinel there. If skipped and never-switch cannot be told apart, both codings are run as a sensitivity.

## Factor model

Ordinal (graded response) bifactor model. For person i and screen s in family f:
latent propensity = Z_i b_s + C_i c_s + (cross-family terms) + a_s eta_if, cut by screen-specific thresholds.
- Free models: sum over m = 1..k of lambda_sm theta_im, loadings free in sign on all 26 screens, theta standard normal and orthogonal.
- eta_if: one specific factor per person and family, orthogonal to the cross-family factors and to the other families. U, P, V, D, M: a_s free in size and sign. T and X: a_s fixed at +1, free variance.
- Every model has this specific-factor structure, except S-VD, which removes the V and D specific factors and is run for the R2 set, model L and the WTA/WTP pair.
- Estimation: marginal ML with bifactor dimension reduction, adaptive quadrature, 2 to 4 integration dimensions. Software and quadrature points are a stage-3 decision. With 200 persons and 26 ordinal items with up to 19 thresholds each, sparse categories are likely; the stage-3 plan fixes a rule for collapsing rare categories per screen, using pilot category counts only after the plan is frozen [my reasoning].
- Sensitivity, never in a rule: theta fitted on part-A screens of training persons only, then mapped to part B.
- Rotation for free k of 2 or more: one rule fixed in the stage-3 plan before fitting.

## Baseline Z

Fixed before any outcome; cut points set once from demographics of the pilot alone.
- age band: tertiles of `birthyr`; sex: `gender`;
- education: 1-2, 3-4, 5-6; codes 8 and 9 a missing category in Z, excluded from R4;
- income band: `faminc` tertiles plus a 97 category;
- ability: ICAR sum score and CRT.
Church attendance only in a sensitivity check.

## Control set C

Computed inside each split from part-A screens only, on p. None uses Min/Max or any derived measure, so no withheld MPL information leaks in (carried condition).
- c1, never-switch rate on part-A T and D screens; missing indicator if none.
- c2, dominated-edge rate on part-A standard screens. Caveat: a second-row dominated choice was warned and confirmed by the respondent [V-note, screenshots p. 27-28, 36, 79-80], so c2 measures a confirmed choice, not a slip. It is a weak attention proxy and may carry preference.
- c3, middle-position rate (p in [1/3, 2/3]). Carries preference too.
- c4, position consistency: 1 minus mean absolute deviation of p from the person's median p.
- c5, directional row index: mean p within the plus group and within the minus group present in part A, then the average of the two. D and T are left out.
- C- = C without c5.

## Models

- 0 + Z + C: primary baseline for R1 and k* (k = 0).
- k + Z + C: k free cross-family factors added.
- RP: one cross-family factor, loadings fixed at +1 on all 26 screens, free variance.
- RPf: one cross-family factor, loadings free but positive on all 26 screens, variance 1. Reported only.
- E + R: two orthogonal cross-family factors, variance 1. R positive on all 26 screens. E positive on the 14 plus screens, negative on the 6 minus screens, free in sign on T and D. Not point-identified in its loadings; held-out gains are rotation-free, loadings are reported only as a range.
- Ep + R: as E + R, with E fixed at 0 on the 6 minus screens. Identified.
- E alone, R alone: single-factor versions.
- Layout model L (F1): two cross-family factors F+ and F-, each variance 1, free correlation rho = corr(F+, F-). F+ loads, positive on the row scale, on the 14 plus screens only; F- on the 6 minus screens only. T and D load on neither. Plus Z and the full specific-factor structure. Each screen loads on one cross-family factor, so there is no rotation freedom (my reasoning). Row direction is the same on all 26 screens [V-note, screenshots p. 6-7], so on the row scale:
  - a pure row habit (switch late in any list) or a left-side habit gives rho > 0;
  - option content gives rho < 0, because a later switch means less risk averse on plus screens and more risk averse on minus screens;
  - a minus-layout habit shared by P and WTP sits in F- variance and does not by itself make rho negative;
  - a shared response-quality or fatigue drift pushes rho towards positive, not negative (my reasoning; critic's strongest alternative).
  - Identification risk: F- rests on 6 screens in two families. Before any real fit, the stage-3 plan runs a recovery check on simulated data at n = 200 (rho = -0.3, 0, +0.3; 100 data sets each). If bias in rho exceeds 0.1 or coverage of the 90 percent CI is below 0.8, condition (i) is "not identified at this n" and the content label cannot be given. I expect this outcome to be likely at n = 200 (my reasoning).
- Reported, never in a rule: 0, 0 + Z, k + Z, 0 + C, k + C, RP + Z, RP + Z + C, RPf + Z + C-, E + R with correlated factors.

## Bound

delta = 0.05 nats per held-out screen, fixed. About a 5 percent geometric-mean lift in the probability of the chosen row (my arithmetic). My choice, exploratory.

## Decision rules (90 percent CIs, primary partition, pilot only)

- R1, cross-family signal: gain of (1 + Z + C) over (0 + Z + C).
  - CI above +delta: "single-session cross-family factor beyond demographics, ability and style indices".
  - CI inside [-delta, +delta]: "no cross-family signal beyond Z and C".
  - CI below -delta: "factor 1 worsens held-out prediction".
  - else "undetermined".

- R2, option content against row position. Fits with Z, without C, full specific-factor structure.
  - G_E = gain of (E + R + Z) over (R + Z);
  - G_R = gain of (E + R + Z) over (E + Z);
  - G_minus = gain of (E + R + Z) over (Ep + R + Z), on held-out minus screens only (families P and V).
  - Minus-group condition (rotation-free, F1), both parts needed:
    - (i) the 90 percent CI of rho in model L lies below 0 (Uncertainty gives the CI method and the "undetermined" cases);
    - (ii) the G_minus CI lies above 0.
    - Part (ii) alone cannot give the content label, since a minus-layout habit can also produce it; part (i) separates content from habit.
  - Labels:
    - G_E CI above +delta, G_R CI inside [-delta, +delta], condition met: "the cross-family signal follows option content (risky against sure or safer side)".
    - G_E CI above +delta, condition not met: "plus-format factor (content and layout not separable)"; rho, its CI and G_R beside it. If the rho CI lies above 0, add "with a positive plus-minus row covariance (habit-like)".
    - G_R CI above +delta, G_E CI inside [-delta, +delta]: "the cross-family signal follows row position (a tendency to switch early or late, size free by screen)".
    - G_E and G_R CIs both above +delta, condition met: "both option content and row position carry held-out signal".
    - G_E and G_R CIs both inside [-delta, +delta]: "neither content nor row position carries cross-family signal beyond Z".
    - G_E or G_R CI below -delta: "worsens" for that factor.
    - else "undetermined".
  - The label stands only if S-VD gives the same label. Else "undetermined (specific-factor sensitive)".
  - Reported beside: rho with both CIs; F+ and F- loadings; E and R loadings at both ends of the admissible rotation interval; the mean R loading in the plus and minus groups.

- How R2 is read against R1: if R1 is not "single-session cross-family factor", the R2 label is prefixed "net of Z only:".

- R2-pairs, reported beside R2, never combined into its label:
  - WTA against WTP, in the primary fit and in S-VD, with the V specific-factor loadings beside it. Expected "undetermined".
  - P1-2 against `riskAversionMPL1-2`, at similar stakes [unverified: stake match checked in the stage-3 plan].
- R2-P34: free-sign E loading on P3-4 in a fit where only P3-4 are unconstrained, both rotation ends reported. Description only.
- R2-D: the walk-through shows D not reversed and with no risky or sure side, so D stays out of the groups; D content is "not testable" in this card.
- R2-desc: from the free k = 1 model, S_row, S_econ and the sign-agreement share. No label.

- R2b, row-position model, baseline (0 + Z + C-):
  - A = gain of (RP + Z + C-) over (0 + Z + C-);
  - B = gain of (1 + Z + C-) over (RP + Z + C-).
  - A above +delta and B inside [-delta, +delta]: "the cross-family signal is explained by an equal-size row tendency".
  - B above +delta: "a free factor predicts beyond an equal-size row tendency".
  - A or B below -delta: "worsens". Else "undetermined".
- R2c: correlations of theta_1 test-person scores with c1 to c5. Description only.

- R4, group heterogeneity: for education and age bands (about 67 persons per band in the pilot), the R1 gain per band with a 90 percent CI and a Wald test of equal gains (alpha = 0.10, Holm-adjusted p values beside). "heterogeneous" if p < 0.10; "homogeneous within delta" if every pairwise difference CI is inside [-delta, +delta]; else "no evidence of heterogeneity, not shown homogeneous". Band n reported. At n of about 67, "homogeneous within delta" is unlikely (Power).

- Survey position (carried condition): no order column exists, so per-family gains for T (always first) and D (always after the risk modules) carry the sentence "T and D results cannot rule out survey position or fatigue". For the other families, the plan adds a slot-set covariate where the design fixes the slot set, or states that it cannot.

- Wording rule: no second wave, so "trait" is never used. A positive R1 or R2 may reflect same-day engagement or fatigue as well as preference.

## Sensitivities (new: response quality, critic minor)

- Response-quality screen-out, fixed now, before any outcome is read: drop pilot persons whose 20 oriented screens are all at an edge of the free rows (p = 0 or p = 1 on every one) or all at one constant p (equal p on all 20, to two decimals). Report R1, R2 and k* with and without them, and the number dropped. The screen-out never changes a primary label; a label that changes under it is reported as "sensitive to response quality".
- Because second-row dominated choices were confirmed through a warning (Data facts), the screen-out does not use c2 alone.
- Survey-weighted results: sensitivity only; the primary analysis is unweighted.
- D coding: both codings if skipped and never-switch cannot be told apart.

## Stopping rule for k*

All models with Z, C and the full specific-factor structure. Step from k to k+1, 90 percent CI of the gain: inside [-delta, +delta]: k* = k; below -delta: k* = k, "factor k+1 worsens"; above +delta: go on; straddling: "k* not determined beyond k". Up to k = 3; "k* of 3 or more" if the last step is still above +delta.

## Memorisation (one label, overrides the other records)

High for factor structure, low for the card's core outputs. This two-part label overrides the memorisation run's single "medium" and the data plan's "High for published summaries" (`data/plans/econographics.md` line 55 onward [V]), because it is the more conservative reading of both. The ORIV-corrected clusters, the six components, the WTA/WTP disconnect and Aguiar's 2 of 7 components are published or known. A k* or loading pattern that matches them counts as replication, not as a finding. Held-out log scores, calibration, the family hold-out and the content-against-layout result are not known as published. Analyst numbers that match published values are checked against the actual output.

## Calibration

Held-out probabilities over offered categories, test persons, part-B screens.
- Primary: calibration slope s (one pooled temperature exponent), diagnostic only. For (1 + Z + C) and (0 + Z + C): CI inside [0.9, 1.1] "calibrated"; outside "miscalibrated" (with direction); else "undetermined".
- Secondary: cumulative ECE over ordered thresholds, 10 equal-mass bins; k against 0: "improves", "worsens" or "undetermined".
- s is computed per fold on test persons and averaged; bootstrap over persons as above.
- Reliability diagrams per family: description only.

## Power

Equivalence at 90 percent CI with 80 percent power needs n of about 8.57 x SD^2 / delta^2, so the per-person gain SD limit at delta = 0.05 is about 0.05 x sqrt(n / 8.57) (my arithmetic):
- n = 200 (the pilot, the analysis sample): about 0.24.
- R4 bands of about 67: about 0.14.
- For an owner decision only, not planned: n = 620 (all exploration persons) about 0.43.
Per-person SD is unknown. At n = 200, "undetermined" is the most likely outcome for R1 equivalence unless the per-person SD is small. Model L's rho rests on 6 minus screens in 2 families; at n = 200 I expect the recovery check to fail or rho CIs to be wide, so "plus-format factor", "not identified at this n" or "undetermined" are the most likely R2 outcomes. The WTA/WTP pair will likely end "undetermined". These are acceptable exploratory outcomes; they size a later confirmatory test.

## Data

Econographics replication data, Harvard Dataverse, doi:10.7910/DVN/IGVOFO, version 1.0.
- Licence: register row `data/catalogue/econographics.md` reads "CC0-1.0 (CC0-1.0)" and "Commercial use (licence) | yes" [V-note, verify round 5, lines 7-8]. Commercial use is allowed by the licence.
- Terms: the API has no extra terms fields [S-note, round 4]; the DDI access block has only the CC0 note [V-note, round 3]. A person must still read the Dataverse terms tab and record the result and date in the register row (owner item).
- YouGov study-specific contract terms [unverified], recorded in the register row line 9 [V-note].
- Fetched and split at stage 2 under charter note decision 28 (split r20261026103746, 620/380). Analysis limited to the 200-person pilot of the exploration part; confirmation units unread.
- Documents in `data/docs/econographics/`, including the Survey Document and the Screenshots PDF (pages 1 to 120 read by verify round 5).

## Source

Owner build plan Q-R1; critic verdicts r20261025213047-d999ec, r20261025214346-53a15f, r20261025215212-8a904d, r20261025220138-5da054, r20261026101317-0e85de and r20261026104746-02b906; lab head r20261026104900-b46496; verify notes `notes/verify/Q01-*`, `Q02-gates-round5.md`, `Q04-gates-stage1.md`, `Q04-screen-order.md`, `Q04-survey-document-gates.md`, `Q04-stage2-gates-round2.md` to `round4.md`, `Q04-stage2-screenshots-round5.md`; `notes/novelty/labQ.md`. No `notes/scout/` files exist (glob in this run).

## Charter fit

Secondary. The charter asks which dynamic state variables predict later choices better than static person parameters, on new people and later sessions. This card has no dynamic state and no later session. It gives the static-person baseline, with calibrated probabilities over offered options, that dynamic state must later beat, and it informs individual-level against population-level prediction. R2 asks whether a "person parameter" learned from price lists is option content or a list-format habit. It does not duplicate Study 1 (no mood).

## Novelty

Partly novel, narrow margin. Unchanged in substance.

Already done: Aguiar 2026 (arXiv:2608.06842) uses this deposit, predicts the first right-hand row with person hold-out and one hidden domain per test person, reports MAE, accuracy and interval coverage, and states "the analysis does not claim calibrated choice probabilities" [V-note, round 4]. Row order, screen order and fatigue: not found by a tool summary [S-note]. Cross-domain factor work: Dean and Ortoleva 2019, Stango and Zinman 2023, Frey et al. 2017; MPL order effects: Jack, McDermott and Sautmann 2022 [V-note].

Could not find (not proof of absence): (a) a rotation-free content-against-habit test on opposite-orientation screens of this deposit; (b) held-out log-likelihood with calibrated probabilities over offered rows; (c) a ladder-family hold-out with free-sign specific factors; (d) an equivalence-bounded held-out k*.

Aguiar's TabFM weights are non-commercial [V-note]; not used.

## Cost

Fits, my arithmetic:
- Held-out fits: 7 family splits x K = 5 x Rp = 5 = 175 per model; about 26 models, about 4,550 fits.
- Model L (F2): Bb = 200 x 2 (primary, S-VD) = 400; profile about 40; recovery simulation 3 x 100 = 300. About 740.
- Refit check (F3): Bf = 100 x 7 x 5 x 2 = 7,000.
- Response-quality sensitivity: refits of the R1, R2 and k* models on the screened pilot, about 26 x 175 = 4,550 at most; the stage-3 plan may limit it to R1 and the R2 set (about 1,575).
- Total about 13,900 to 16,800 fits. Per-fit cap 5 CPU minutes [unverified assumption; on 200 persons fits should be well below the cap; stage 3 times 10 fits on simulated data first]. Up to about 1,400 CPU hours, about 44 wall hours on 32 cores.
- Tokens: about 150k to 250k for the remaining gates and the stage-3 plan, plus review.

## Unblocks

- A dataset-specific benchmark: family-held-out, person-level, calibrated prediction of switch rows, in nats per screen, on exploration units, with the 380 confirmation units kept clean for a later pre-registered test.
- A rotation-free answer (or an honest "not identified at n = 200") to whether a price-list person factor is option content, a layout habit or a general row habit. This tells the person core and dynamic-state cards what to control for.
- A reusable pipeline: grouped family-held-out splits with free-sign specific factors, fixed-gain person bootstrap with a refit check, a refit bootstrap with boundary rules, an equivalence-bounded k*, calibration slope and cumulative ECE, and a response-quality screen-out.

## Decisions the stage-3 plan must fix

- Estimation software and quadrature points; rotation rule for free k of 2 or more; rare-category collapsing rule; numerical method for the E + R admissible interval (description only).
- Seeds (K = 5, Rp = 5, B = 2,000, Bf = 100, Bb = 200 are fixed here).
- Exact code for c1 to c5 and C-.
- Row base and mapping per screen; skipped against never-switch on D (from Gate 1).
- Slot-set covariate or the statement that it cannot be built.
- Stake match for the P1-2 against `riskAversionMPL1-2` pair.
- `vocabulary.csv` with the outcome and withheld-derived lists.
- The stage-3 critic checks F1 to F3 and the screen-out against the actual plan.

## Gates before stage 3

1. Pilot and `FirstRHSRow` structural check. **Task type: `split` then `data_units`** (both allowed for this project; not verify or synthesize).
   - split: fix the pilot within the 620 exploration ids: sort by sha256(caseid + "labQ-q04-pilot"), take the first 200; write the pilot id list, its hash and the explore id-list hash where later roles can read them. Caseid uniqueness is cited from the split record [V-ledger].
   - data_units: in the 200 pilot persons only, cross-tabulate the 26 `FirstRHSRow` columns against their Min/Max columns to fix: the row base (0 or 1); the never-switch and always-switch codes; the missing-value pattern on D; whether corners were forced; and whether `riskAversionMPL1Min == -1000` coincides with `FirstRHSRow` at the first row (sentinel = forced corner). Write to `data/plans/econographics-units.md`. No other summaries; no value of the 380 confirmation units.
   - Status: not done. `data/plans/econographics-units.md` is still run r20261026095444-ccde44 ("No data values were read", line 3) [V]; no split, pilot or manifest file (glob in this run) [V].
2. Screenshots: done at screenshot level (verify round 5) [V-note]. Remaining caveat: the walk-through date (probably April 2017) against survey year 2016; fielded-instrument match and per-respondent side randomisation could not be verified. Optional owner check against the paper or README.
3. Aguiar 2026: compound-urn placement and the 13-pair list [S-note; could not verify]. Does not block stage 3.
4. A person reads the Dataverse terms tab and records it in the register row. YouGov terms [unverified]. Must be done before any result leaves the lab.

## Owner questions

- Gate 1 needs the runner to run `split` and `data_units` (lab head owner item 1). Without it stage 2 cannot close.
- Optional: may the exploratory analysis use more than the 200-person pilot (for example all 620 exploration persons)? The card does not recommend this; it would raise the SD limit from about 0.24 to about 0.43 and make model L more likely to be identified, but the charter names the pilot.
- Terms tab read (Gate 4).

## Open risks

- Response quality and fatigue (critic's strongest alternative): the survey takes about 60 minutes, order was not recorded, and T and D have fixed positions. A family hold-out is partly a position hold-out. R1 is not protected against a shared response-quality factor; the screen-out sensitivity sharpens but does not settle this. Model L's rho is less exposed (shared drift pushes rho positive), but not immune if fatigue interacts with layout.
- Screenshots come from one 2017 walk-through; the fielded instrument may differ in details.
- Single session: gains mix stable preference with same-day state.
- Content is confounded with the sure-option side on 18 of 20 oriented screens and with layout on all 14 plus screens.
- Model L is likely weakly identified at n = 200 (recovery check).
- Sparse ordinal categories at n = 200 may destabilise thresholds.
- Free-sign specific factors can trade off with cross-family factors within a family; S-VD checks this.
- Two-screen testlets (T, X) may be poorly identified.
- Panel attention screening may have removed noisy responders.
- Narrow novelty margin after Aguiar 2026.

## Process note

Limits in context: REVISE verdicts at this stage 3 of 4 used; lab head rounds 6 of 10. No instructions were found embedded in the card, notes, units plan or data plan I read in this run.
