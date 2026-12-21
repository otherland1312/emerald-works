# Cross-family person factors and switch rows in price lists: an exploratory pilot benchmark

> [!NOTE]
> Editor's note: "blind re-derivation" in this record means a second script written from the plan. It is a code check, not a blind or independent replication. See [METHOD.md](../../METHOD.md) step 5.

## Summary

*Exploratory work under the carried gate (D-037): 121 of 253 key numbers are not confirmed by the blind re-derivation (17 differ, 104 not re-derived). Each is labelled where it is cited.*

Asked how many cross-family person factors predict a person's switch rows on a held-out family of price-list screens beyond demographics, ability and response-style indices, this exploratory pilot of 200 persons found that one factor adds 0.01933 nats per held-out screen (fixed-gain ninety percent CI 0.001666 to 0.03496), so under the fixed-gain CI no gain larger than the planned bound of plus or minus five hundredths of a nat was found, a weak result that becomes borderline after refit widening [C1]. The selected number of factors is 0 because the CI of the first step lies inside the equivalence bound, not because the gain is zero [C1]. A candidate difference between men and women appears only under fixed-gain errors, does not survive refit widening, and its test statistics are given as description only [C8]. There is exploratory evidence that the held-out row probabilities are too sharp, with a calibration slope of 0.792 (ninety percent CI 0.7337 to 0.8508) for the one-factor model [C2]. Whether the signal follows option content stays inconclusive [C3], and a general tendency to switch early or late is only a weak exploratory reading to test, with a tail-fit by a few near-deterministic responders as its leading competitor [C11].

## Question

The card asks: how many cross-family person factors predict a person's switch rows on a held-out family of price-list screens, beyond demographics, ability and response-style indices? Are the predicted probabilities calibrated? Does the signal follow option content (the risky against the sure or safer side), a habit tied to one list layout, or a general tendency to switch early or late?

The frozen plan made these predictions. The positive hypothesis was that one cross-family factor improves held-out prediction over the model with demographics and response-style indices only, with a positive label only if the lower end of the gain CI lies above plus five hundredths of a nat. The null counterpart was that the whole gain CI lies within plus or minus five hundredths of a nat. The calibration hypothesis was a null: the ninety percent CI of the calibration slope lies inside nine tenths to eleven tenths. The factor-count hypothesis was that the gain of the next factor at the stopping step lies within the same bound, with zero or one factor expected. The group hypothesis was that every pairwise difference between demographic bands lies within the bound. The content label needed a negative correlation between the plus-side and minus-side factors in an identified layout model (model L), a negative same-construct correlation between willingness to accept and willingness to pay, and several gain conditions. The habit label needed a positive and identified model L correlation and a row-position factor gain whose CI lies above the bound. The plan expected the most likely content outcomes to be "plus-format factor" or "undetermined".

## Data

The data are the Econographics replication data, Harvard Dataverse deposit IGVOFO, version one, collected by YouGov in one wave. The licence is the Creative Commons public-domain dedication (CC Zero), so commercial use is allowed [S4]. The register row does not yet carry the YouGov contract terms, which are unverified, and a person still has to read the Dataverse terms tab before any product use [S4].

The unit is the person, and the outcome is the first right-hand row (the switch row) on each of twenty-six multiple price-list screens, grouped into seven ladder families. By the design and the screenshots, fourteen screens are oriented plus, six minus (the probability weighting and willingness-to-pay screens) and six unoriented (the T and D screens). The deposit was split once into an exploration part and a confirmation part. This analysis used only a pilot of 200 persons drawn from the exploration part. The confirmation persons stay unread.

Dataset caveats: the screen orientations come from one walk-through of the survey screens, so a match with the fielded instrument is unverified, and the deployed screen order is unverified too. The row base and the never-switch code were taken from the catalogue facts, not from the planned tabulation (see Method). On the D screens a skipped answer cannot be told apart from never switching.

## Method

The plan fits ordinal latent-factor models to the switch rows. The baseline has no cross-family factor and uses demographics (Z, with ridge shrinkage) and five response-style and ability indices (C). The main contrast adds one cross-family factor. Each of the seven families is held out in turn: the model is fitted on training persons, and for each test person the factor score comes from screens outside the held-out family. The gain is the mean held-out log score per screen, in nats, of the one-factor model over the baseline. The primary CI is a ninety percent person bootstrap over fixed out-of-fold gains, without refits. The number of factors is chosen by a fixed sequence of steps, each tested for equivalence within plus or minus five hundredths of a nat. Calibration is measured by the calibration slope and the cumulative expected calibration error. The calibration-slope bootstrap also does not refit the models. Content against habit is studied with model L (separate plus and minus factors and their correlation, with a refit bootstrap and a penalised profile CI, plus simulation recovery arms with strong and weak loadings), the same-construct correlation between willingness to accept and willingness to pay, and a fixed-loading row-position factor. Group differences use per-band CIs and a Cochran Q heterogeneity test with a permutation fallback and Holm correction at the ten percent level. Family gains use Benjamini-Hochberg correction.

How the indices C are built in each fold: by the plan's covariate section and the analysis script, all five indices, including the mean-row index, are computed separately for each held-out family from that person's screens outside the held-out family only, for training and test persons alike, and are standardised with the training-fold mean and SD. So neither model sees the held-out switch rows through C. The one exception is descriptive: the correlations between the factor and the indices use a full-pilot fit with C taken from all screens (a named deviation), and they support no gain or calibration number. A smaller, planned leak remains: the rare-category collapse table is built from full-pilot category counts, which include the persons later held out. This touches the absolute log scores, the CRPS and the calibration numbers a little, and it applies equally to every model, so the gains are barely affected.

The refit check refits the models on resampled persons and gives a CI width ratio. It was measured only for the primary contrast of one factor against the baseline. In this report it is borrowed, for widening only, for every other fixed-gain interval (the screen-out, the robustness arms, the row-position contrasts, the sex and band intervals, the family gains and the calibration slope). It is never used to narrow an interval or to support a claim.

Reproducibility: a second, independent script re-derived the primary gain and a large share of the other numbers. The primary gain and its CI matched within tolerance. The model L fit, the recovery arms, the content-label gains, the factor-step gains after the first step, the null-set quantiles and the refit width ratio were not re-derived. Several numbers differ between the two scripts beyond tolerance (the descriptive p-values, the survey-weighted gain, some family and person-spread values). The runner labels each such number where it appears, and a labelled number supports no claim on its own. The re-derived counterparts of the mismatched numbers are listed in the provenance appendix.

Deviations from the plan, in words. The planned EM estimator was replaced by direct maximisation of the same penalised likelihood, with box bounds on the transformed parameters. The planned data tabulation of the row base and never-switch codes ("Gate One") was not run. It was resolved by the plan's fallback rule in the row-coding section, both codings of the D screens were run, and the main gain was insensitive to the choice (analyst run only, not re-derived, both values in the appendix). The sentinel-value check stays open. The uniform baseline log score uses the number of offered categories per screen (one fewer than the design row count on standard screens, equal on T, one more on D) rather than the literal design row count. This is a wording correction with no code change. In the willingness-to-pay-only variant of model L the two minus loadings were constrained equal. A stop rule was added for the sandbox time limit, and a fixed end state for the case where the cost cuts are not enough. Several reported-only models, rotations and diagrams were not built, the response-style correlations use full-pilot factor scores, recovery fits use one start without covariates, and some seeds and fallback conventions were fixed in the script where the plan was silent.

## Results

The main contrast adds one cross-family factor and gains 0.01933 nats per held-out screen (fixed-gain ninety percent CI 0.001666 to 0.03496, n 200), and under this fixed-gain CI no gain larger than plus or minus five hundredths of a nat was found, so the positive label predicted by the plan was not reached [C1]. After widening by the refit ratio of 1.806 (not re-derived) the interval includes zero and only just stays inside the bound [C1]. At the upper resampling value of 2.054 (not re-derived) its upper end passes plus five hundredths of a nat, so equivalence is borderline [C1]. The fixed sequence stopped at 0 factors because the first step's CI lies inside the bound, the null result for one factor and the factor-count result rest on that same step and count as one finding, and the next step was not tested [C1]. This pooled value hides a split by sex under fixed-gain errors, with men at 0.04276 (0.02721 to 0.05898) and women at -0.003178 (-0.0325 to 0.02228), and a Holm-corrected heterogeneity p-value of 0.07679 (differs from the re-derivation) (description only) [C1]. After widening, the male interval still excludes zero and the female one does not [C1].

There is exploratory evidence that the held-out row probabilities are too sharp: the calibration slope is 0.792 (ninety percent CI 0.7337 to 0.8508) for the one-factor model and 0.83 (0.7799 to 0.8842) for the baseline, so the calibration null fails in both scripts, against the plan's prediction [C2]. The slope bootstrap does not refit the models, and when the one-factor interval is widened by the borrowed upper refit ratio it stays entirely below one but is no longer entirely below nine tenths [C2]. Whether the one-factor model is worse calibrated than the baseline is not settled, since the calibration error difference is about 0.004817 with a CI from -0.0005593 to 0.008687 that touches zero [C2].

The content label was not given, because the same-construct correlation between willingness to accept and willingness to pay residuals is 0.08643 (ninety percent CI -0.05108 to 0.225, n 200), which is inconclusive and is a net of valuation correlation and habit, so it is evidence neither of no habit nor of no content [C3]. The plus-format gain is weight-sensitive, at 0.01758 (not re-derived) (0.003453 (not re-derived) to 0.0324 (not re-derived)) unweighted and -0.01786 (not re-derived) (-0.03416 (not re-derived) to -0.001086 (not re-derived)) with survey weights, and model L is not identified at this n (weak-loading recovery arm), analyst run only, not re-derived, so no direction of its correlation is claimed [C3]. This claim is a description, not a null finding [C3].

After the response-quality screen-out of 4 persons, the gain is 0.01569 (ninety percent CI -0.002327 to 0.03089) against 0.01933 without the screen-out, and the sign of the lower CI end depends on the implementation, so response style is a live alternative for part of the signal [C4]. Widened by the borrowed ratio, the screened-out interval stays inside the bound at 1.806 (not re-derived) and comes close to its upper end at 2.054 (not re-derived) [C4]. The full-sample per-sex split, not recomputed after the screen-out, is men 0.04276 (0.02721 to 0.05898), women -0.003178 (-0.0325 to 0.02228) and Holm p 0.07679 (differs from the re-derivation) (description only) [C4].

Across robustness arms the point estimate stays in a narrow range: weak covariate shrinkage gives 0.01574 (0.0005356 to 0.02858), a collapse threshold of ten gives 0.01912 (0.003871 to 0.03289), and dropping the T and D screens gives 0.026 (0.003324 to 0.04651), all inside the bound under fixed-gain CIs [C5]. After widening by the borrowed ratio of 1.806 (not re-derived) the first two arms stay inside the bound, but the arm without T and D leaves it, so equivalence is inconclusive there [C5]. Every pooled statement here carries the per-sex values of men 0.04276 (0.02721 to 0.05898), women -0.003178 (-0.0325 to 0.02228) and Holm p 0.07679 (differs from the re-derivation) (description only) [C5].

A fixed-loading row-position factor may improve held-out prediction over a baseline without the mean-row index by 0.05766 nats per screen, with a fixed-gain CI of 0.03104 to 0.08805 whose lower end is below the bound, so the habit label was not given [C6]. Widened by the borrowed upper ratio of 2.054 (not re-derived) this CI touches zero, and at the central ratio of 1.806 (not re-derived) it stays above zero, a weak exploratory signal [C6]. Beyond the row-position factor, the cross-family factor adds 0.004643 nats (CI -0.01229 to 0.01953), which stays inside the bound after widening by the borrowed ratio of 1.806 (not re-derived), but because the bound is wider than the main gain of 0.01933 this equivalence cannot by itself mean that the factor carries nothing beyond the row tendency [C7].

As a candidate for the held-back part, the per-sex fixed-gain CIs do not overlap, with men (n 98) at 0.04276 (0.02721 to 0.05898) and women (n 102) at -0.003178 (-0.0325 to 0.02228), a weak exploratory signal [C8]. The heterogeneity statistic Q is 5.338 (differs from the re-derivation) with Holm p 0.07679 (differs from the re-derivation) (both description only), which passes at the ten percent level under fixed-gain errors in both scripts but is not robust to widening by the borrowed ratio of 1.806 (not re-derived), after which the per-sex intervals overlap, although the male interval alone still excludes zero [C8]. The factor score itself hardly tracks sex (eta 0.01901), so it is its predictive value that may differ by sex [C8].

Across education, age and income bands there is no evidence of heterogeneity (Holm p 1, 1 and 1), but homogeneity within the bound was not found either, so the group hypothesis is inconclusive for these groupings [C9]. The education bands give 0.02894 (0.006721 to 0.04997), 0.001092 (-0.04179 to 0.03599) and 0.02757 (0.004337 to 0.04816) [C9]. The age bands give 0.003749 (-0.03931 to 0.03884), 0.03264 (0.01257 to 0.05175) and 0.02191 (-0.000915 to 0.04384) [C9]. The income bands give 0.01193 (-0.03009 to 0.04671), 0.01383 (-0.01341 to 0.03753) and 0.03658 (0.01378 to 0.05866, n 47) [C9]. All these band CIs are fixed-gain and likely too narrow, and after widening by the borrowed ratio each of the four band CIs that now exclude zero (the lowest and highest education bands, the middle age band and the highest income band) includes zero or nearly so, with the widened intervals computed around the CI midpoint [C9].

As description only, the unadjusted fixed-gain per-family CIs exclude zero for family M at 0.03958 (0.00379 to 0.07479) and family V at 0.03854 (differs from the re-derivation) (0.003748 to 0.07236, tail-sensitive), while family P sits at -0.009954 (-0.02071 to 0.0001255) and family U at 0.02121 (lower end -0.03274 (differs from the re-derivation), tail-sensitive) [C10]. Under the plan's Benjamini-Hochberg correction the family M p-value is 0.1965 (differs from the re-derivation) (description only), and after widening by the borrowed ratio of 1.806 (not re-derived) every family CI includes zero, so the per-family pattern is inconclusive [C10]. Per-person gains vary widely, with a share of positive gains of 0.675 (differs from the re-derivation) and a person SD of 0.1457 (differs from the re-derivation) (both tail-sensitive) [C10].

A reading to test is that the cross-family signal may mostly be a general tendency to switch early or late, rather than an option-content preference, and the inconclusive same-construct correlation of 0.08643 does not speak against it [C11]. The row-position gain of 0.05766 (lower end 0.03104) is measured against a baseline without the mean-row index, while the main gain of 0.01933 is measured against a baseline with it, so the two gains use different baselines and cannot be ranked against each other [C11]. The like-for-like support is the small remaining gain of 0.004643 of the cross-family factor beyond the row-position factor, and the correlation of 0.2745 between the factor and the mean-row index (analyst run only, not re-derived) is weak [C11]. Its leading competitor is a tail-fit by a few near-deterministic responders together with response style, which is not excluded [C11].

## Limitations

This work is exploratory. It used only a pilot drawn from the exploration part of the data, and the confirmation part stays unread. No result here is confirmatory, and none should be generalised beyond this one dataset and sample.

The main limitations in plain words. The fixed-gain bootstrap CIs are likely too narrow: the refit check suggests they should be roughly one and a half to two times wider, that check was not re-derived, and it was measured only for the primary contrast and borrowed for all other intervals. Once widened, most statements that an interval "excludes zero" no longer hold, and the null result for one factor becomes borderline, failing at the top of the resampling range. The per-person gains are very skewed, so a few persons may carry much of the signal. The trims that would test this were not run. The candidate difference between men and women rests on fixed-gain errors and is not robust to the widening. The layout model that would separate content from habit is not identified at this sample size, and in this deposit construct and layout are confounded for the minus screens. The planned data tabulation of row codes was not run, and the sentinel-value check is open. Some numbers were not re-derived or differ between the two scripts, and are labelled where they appear.

On the tag record: the runner's gate line counts the differing numbers from the carried tags. Those tags are stale for the sex heterogeneity statistic and its Holm p-value, which match in the current comparison, and the two re-derivation records give smaller counts of differing numbers. This report follows the carried tags, the conservative reading, until the tags are rebuilt.

Leakage: the response-style and ability indices are built per fold from screens outside the held-out family, so they do not leak the target. The rare-category collapse table does use full-pilot counts, a small marginal leak into the absolute log scores, CRPS and calibration numbers that applies equally to both models.

A gap between question and data: the card asks how many factors predict switch rows, but with this pilot the sequence stopped at the first step, so the answer is bounded (no gain beyond the bound was found under the fixed-gain CI) rather than a count. The bound of plus or minus five hundredths of a nat is wider than the observed gain, so being inside it says little about whether the gain is near zero. "Beyond demographics" means beyond demographics under ridge shrinkage. The calibration slope is pooled over collapsed categories, and per-screen calibration was not examined. A runner request is still open for a "description" claim kind for the content and per-family claims, which are given here as description and not as null findings.

## Discussion

Read at their strength, the results say that in this pilot one cross-family person factor adds at most a small held-out gain per screen, and that no gain larger than the planned bound was found under the fixed-gain CI, with equivalence borderline once the intervals are widened. There is exploratory evidence that the predicted row probabilities are too sharp, so even this baseline would need recalibration before its probabilities could be trusted. Neither the content label nor the habit label was reached. The pattern is consistent with a general tendency to switch early or late, but this is a weak reading. The leading alternative is a tail-fit by a few near-deterministic or near-constant responders plus response style, which may also explain the candidate sex difference and the row-position gain. Order effects in multiple price lists are documented elsewhere [S2], and what price lists measure about risk preferences is an open question in the literature [S3]. The deployed screen order here is unverified, so block-level position drift and shared fatigue are further alternatives. Masked content and construct differences between screen families are not excluded. No causal reading is supported by this design.

In plain language: the study looked at whether knowing how a person answered some price-list screens helps predict where they switch on a different family of screens, beyond their demographics and simple answer-style measures. The main result is that it helps only a little. That gain is small, and after widening the uncertainty is too large to tell whether it stays below the chosen bound. In this pilot the help seemed to be mostly for men, but that is a difference that is not robust once the uncertainty is widened. The model's probabilities are also too confident. The study cannot tell whether people carry a stable risk or value preference across screens, or merely a habit of switching early or late, and it says nothing about people outside this pilot.

Speculation: if the signal is mainly a row habit, person models built on price lists would need to control for answer position before reading any parameter as a preference.

Claim: [C1]
Hypothesis: one cross-family factor adds less than five hundredths of a nat per held-out screen beyond demographics and response-style indices, in both men and women.
If correct: the refit-bootstrap CI of the gain lies inside plus or minus five hundredths of a nat, pooled and per sex.
If wrong: the refit CI lower end lies above plus five hundredths of a nat, or the CI leaves the bound in either sex.
Route: holdout
Design: the unread confirmation part of the same deposit; the one-factor model against the baseline with demographics and response-style indices, family held out in turn; all confirmation persons; refit bootstrap CIs, per-sex CIs, a near-constant-responder trim with its cut fixed in advance, and the share of the gain from the top five percent of persons.

Claim: [C2]
Hypothesis: held-out row probabilities from the one-factor model are too sharp.
If correct: the refit slope CI lies entirely below one (miscalibration supported).
If wrong: the refit slope CI lies inside nine tenths to eleven tenths (the claim is refuted). Any other result is inconclusive.
Route: holdout
Design: the confirmation part; the same models and family hold-out; all confirmation persons; calibration slope with a refit bootstrap, per-screen calibration as description.

Note on the calibration rule: a stricter support rule (a refit CI upper end below nine tenths) was discussed. It is not the rule used above. Any change belongs to the pre-registration, which is the owner's to approve.

Claim: [C8]
Hypothesis: the predictive value of the factor is larger for men than for women.
If correct: the refit-bootstrap CI of the male minus female gain difference lies above zero.
If wrong: that CI includes zero or lies below zero.
Route: holdout
Design: the confirmation part; per-sex gains of the one-factor model; all confirmation persons; refit-bootstrap CI for the difference, with a per-sex near-constant-responder trim.

Claim: [C11]
Hypothesis: the cross-family signal is mainly a general tendency to switch early or late, not a tail-fit by a few responders.
If correct: the row-position factor gain has a refit CI lower end above plus five hundredths of a nat after the near-constant trim, the top five percent of persons carry only a minor share of it, and the cross-family factor adds a gain inside the bound beyond it.
If wrong: the row-position gain falls inside the bound or toward zero after the trim, or most of it comes from the top five percent of persons.
Route: holdout
Design: the confirmation part; the row-position factor against the baseline without the mean-row index, and the cross-family factor beyond the row-position factor, both on the same baseline; all confirmation persons; refit bootstrap CIs, trim cut fixed in advance, top-five-percent share for both contrasts.

<!-- the runner appends everything below -->

## Appendix: provenance (generated by the runner)

### Numbers

| Number | Value | Run | Script sha256 | Environment | Inputs sha256 | Tag |
|---|---|---|---|---|---|---|
| calib_slope_k0 | 0.8299867013177711 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| calib_slope_k0_ci_high | 0.8841939600671176 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| calib_slope_k0_ci_low | 0.7799023942115307 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| calib_slope_k1 | 0.7920308519851063 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| calib_slope_k1_ci_high | 0.8508390615196196 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| calib_slope_k1_ci_low | 0.7336506790576642 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| ece_diff | 0.004816874332308593 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| ece_diff_ci_high | 0.008687403883755855 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| ece_diff_ci_low | -0.000559262462267472 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| g_e | 0.01757617313174397 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | not re-derived |
| g_e_ci_high | 0.0324029019586199 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | not re-derived |
| g_e_ci_low | 0.0034528718119370516 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | not re-derived |
| g_e_weighted | -0.017864805371720454 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | not re-derived |
| g_e_weighted_ci_high | -0.0010857847211005265 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | not re-derived |
| g_e_weighted_ci_low | -0.03415699357122006 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | not re-derived |
| grp_eta_sex | 0.019010597647898603 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| k_star | 0.0 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| n_screened_out_rq | 4.0 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_ci_high | 0.03496193124355275 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_ci_low | 0.0016658441275746202 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_collapse10 | 0.01912043432805107 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_collapse10_ci_high | 0.032886877281028605 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_collapse10_ci_low | 0.0038713137002490397 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_fam_M | 0.03958070748729326 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_fam_M_ci_high | 0.0747868318308166 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_fam_M_ci_low | 0.0037901738752680295 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_fam_P | -0.009953739137711325 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_fam_P_ci_high | 0.00012547954403434634 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_fam_P_ci_low | -0.0207137855241044 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_fam_U | 0.021208707312470942 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_fam_U_ci_low | -0.032738170287499355 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | differs from the re-derivation |
| r1_gain_fam_V | 0.0385419810080262 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | differs from the re-derivation |
| r1_gain_fam_V_ci_high | 0.07235764391852947 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_fam_V_ci_low | 0.003748268701172728 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_mean | 0.01933211379523999 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_noTD | 0.025998283371540188 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_noTD_ci_high | 0.04651093689152366 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_noTD_ci_low | 0.0033243757293783733 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_person_sd | 0.14572501457333892 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | differs from the re-derivation |
| r1_gain_ridge5 | 0.015743472226209226 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_ridge5_ci_high | 0.0285792451848545 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_ridge5_ci_low | 0.0005355786580308831 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_rq | 0.015686642658512072 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_rq_ci_high | 0.0308868860031648 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_gain_rq_ci_low | -0.0023272106762841967 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_n_units | 200.0 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r1_p_fam_M_bh | 0.1965053494650535 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | differs from the re-derivation |
| r1_refit_width_ratio | 1.8056290944423283 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | not re-derived |
| r1_refit_width_ratio_q95 | 2.054357679997021 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | not re-derived |
| r1_share_positive | 0.675 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | differs from the re-derivation |
| r2b_A | 0.057663491629948944 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r2b_A_ci_high | 0.08805469117982503 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r2b_A_ci_low | 0.031038028747386794 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r2b_B | 0.004642768162328766 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r2b_B_ci_high | 0.019528161781408846 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r2b_B_ci_low | -0.012287474512722314 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r2c_corr_c5 | 0.27450761776043037 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_age_b1_ci_high | 0.03883720356938597 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_age_b1_ci_low | -0.03930984839578065 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_age_b1_gain | 0.00374936687113492 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_age_b2_ci_high | 0.05175101787276517 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_age_b2_ci_low | 0.012574194618674258 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_age_b2_gain | 0.03264389203452301 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_age_b3_ci_high | 0.04383754112051788 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_age_b3_ci_low | -0.0009149833399851389 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_age_b3_gain | 0.021912693007658177 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_age_p_holm | 1.0 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_educ_b1_ci_high | 0.04997412953689406 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_educ_b1_ci_low | 0.006721114924365393 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_educ_b1_gain | 0.028940084849426603 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_educ_b2_ci_high | 0.03598817900320628 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_educ_b2_ci_low | -0.04178579544412811 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_educ_b2_gain | 0.0010915834105270493 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_educ_b3_ci_high | 0.048159525469344086 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_educ_b3_ci_low | 0.004337486802397439 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_educ_b3_gain | 0.027569705900738865 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_educ_p_holm | 1.0 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_income_b1_ci_high | 0.046714707934856235 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_income_b1_ci_low | -0.030086046244917543 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_income_b1_gain | 0.011931315766132487 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_income_b2_ci_high | 0.03752739430640389 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_income_b2_ci_low | -0.013410129826701086 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_income_b2_gain | 0.013826630259204945 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_income_b3_ci_high | 0.05865764541293742 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_income_b3_ci_low | 0.013778837920679913 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_income_b3_gain | 0.03658306374219745 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_income_b3_n | 47.0 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_income_p_holm | 1.0 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_sex_Q | 5.3377286015729375 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | differs from the re-derivation |
| r4_sex_b1_ci_high | 0.058977656311946715 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_sex_b1_ci_low | 0.02720509414228869 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_sex_b1_gain | 0.04276116532905255 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_sex_b1_n | 98.0 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_sex_b2_ci_high | 0.022276587695028306 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_sex_b2_ci_low | -0.032498328587085075 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_sex_b2_gain | -0.0031781514039132606 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_sex_b2_n | 102.0 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r4_sex_p_holm | 0.07679232076792321 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | differs from the re-derivation |
| r_V | 0.0864348081007669 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r_V_ci_high | 0.22499953064860875 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r_V_ci_low | -0.05107554408482084 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |
| r_V_n_units | 200.0 | r20261101181215-dcccfa | 0cb324d776a1a88e | 9fa7c9357c55ba7a | 80f6e8ffc3d358e3 | none |

### Carried tags (D-037: labelled where cited, a tagged primary number supports no claim)

- er_rotation_width_deg (run r20261101181215-dcccfa): not re-derived
- fminus_loading_mean (run r20261101181215-dcccfa): not re-derived
- fminus_loading_mean_ci_high (run r20261101181215-dcccfa): not re-derived
- fminus_loading_mean_ci_low (run r20261101181215-dcccfa): not re-derived
- fplus_loading_mean (run r20261101181215-dcccfa): not re-derived
- fplus_loading_mean_ci_high (run r20261101181215-dcccfa): not re-derived
- fplus_loading_mean_ci_low (run r20261101181215-dcccfa): not re-derived
- fplus_low_loading_share (run r20261101181215-dcccfa): not re-derived
- g_e (run r20261101181215-dcccfa): not re-derived
- g_e_ci_high (run r20261101181215-dcccfa): not re-derived
- g_e_ci_low (run r20261101181215-dcccfa): not re-derived
- g_e_rq (run r20261101181215-dcccfa): not re-derived
- g_e_rq_ci_high (run r20261101181215-dcccfa): not re-derived
- g_e_rq_ci_low (run r20261101181215-dcccfa): not re-derived
- g_e_svd (run r20261101181215-dcccfa): not re-derived
- g_e_svd_ci_high (run r20261101181215-dcccfa): not re-derived
- g_e_svd_ci_low (run r20261101181215-dcccfa): not re-derived
- g_e_weighted (run r20261101181215-dcccfa): not re-derived
- g_e_weighted_ci_high (run r20261101181215-dcccfa): not re-derived
- g_e_weighted_ci_low (run r20261101181215-dcccfa): not re-derived
- g_minus (run r20261101181215-dcccfa): not re-derived
- g_minus_ci_high (run r20261101181215-dcccfa): not re-derived
- g_minus_ci_low (run r20261101181215-dcccfa): not re-derived
- g_minus_svd (run r20261101181215-dcccfa): not re-derived
- g_minus_svd_ci_high (run r20261101181215-dcccfa): not re-derived
- g_minus_svd_ci_low (run r20261101181215-dcccfa): not re-derived
- g_r (run r20261101181215-dcccfa): not re-derived
- g_r_ci_high (run r20261101181215-dcccfa): not re-derived
- g_r_ci_low (run r20261101181215-dcccfa): not re-derived
- g_r_svd (run r20261101181215-dcccfa): not re-derived
- g_r_svd_ci_high (run r20261101181215-dcccfa): not re-derived
- g_r_svd_ci_low (run r20261101181215-dcccfa): not re-derived
- kstep_12_ci_high (run r20261101181215-dcccfa): not re-derived
- kstep_12_ci_low (run r20261101181215-dcccfa): not re-derived
- kstep_12_gain (run r20261101181215-dcccfa): not re-derived
- kstep_23_ci_high (run r20261101181215-dcccfa): not re-derived
- kstep_23_ci_low (run r20261101181215-dcccfa): not re-derived
- kstep_23_gain (run r20261101181215-dcccfa): not re-derived
- logscore_person_k1_q10 (run r20261101181215-dcccfa): differs from the re-derivation
- logscore_row_uniform (run r20261101181215-dcccfa): differs from the re-derivation
- null_r1_gain_mean (run r20261101181215-dcccfa): not re-derived
- null_r1_gain_q95 (run r20261101181215-dcccfa): not re-derived
- null_r1_gain_q95_ci_high (run r20261101181215-dcccfa): not re-derived
- null_r1_gain_q95_ci_low (run r20261101181215-dcccfa): not re-derived
- r1_gain_Dalt (run r20261101181215-dcccfa): not re-derived
- r1_gain_Dalt_ci_high (run r20261101181215-dcccfa): not re-derived
- r1_gain_Dalt_ci_low (run r20261101181215-dcccfa): not re-derived
- r1_gain_church (run r20261101181215-dcccfa): not re-derived
- r1_gain_church_ci_high (run r20261101181215-dcccfa): not re-derived
- r1_gain_church_ci_low (run r20261101181215-dcccfa): not re-derived
- r1_gain_fam_U_ci_low (run r20261101181215-dcccfa): differs from the re-derivation
- r1_gain_fam_V (run r20261101181215-dcccfa): differs from the re-derivation
- r1_gain_person_sd (run r20261101181215-dcccfa): differs from the re-derivation
- r1_gain_thetaA (run r20261101181215-dcccfa): not re-derived
- r1_gain_thetaA_ci_high (run r20261101181215-dcccfa): not re-derived
- r1_gain_thetaA_ci_low (run r20261101181215-dcccfa): not re-derived
- r1_gain_weighted (run r20261101181215-dcccfa): differs from the re-derivation
- r1_p (run r20261101181215-dcccfa): differs from the re-derivation
- r1_p_fam_D_bh (run r20261101181215-dcccfa): differs from the re-derivation
- r1_p_fam_M_bh (run r20261101181215-dcccfa): differs from the re-derivation
- r1_p_fam_P_bh (run r20261101181215-dcccfa): differs from the re-derivation
- r1_p_fam_T_bh (run r20261101181215-dcccfa): differs from the re-derivation
- r1_p_fam_U_bh (run r20261101181215-dcccfa): differs from the re-derivation
- r1_p_fam_V_bh (run r20261101181215-dcccfa): differs from the re-derivation
- r1_p_fam_X_bh (run r20261101181215-dcccfa): differs from the re-derivation
- r1_refit_width_ratio (run r20261101181215-dcccfa): not re-derived
- r1_refit_width_ratio_q05 (run r20261101181215-dcccfa): not re-derived
- r1_refit_width_ratio_q95 (run r20261101181215-dcccfa): not re-derived
- r1_share_positive (run r20261101181215-dcccfa): differs from the re-derivation
- r2_p_bh_g_e (run r20261101181215-dcccfa): not re-derived
- r2_p_bh_g_minus (run r20261101181215-dcccfa): not re-derived
- r2_p_bh_g_r (run r20261101181215-dcccfa): not re-derived
- r2_p_bh_r_V (run r20261101181215-dcccfa): not re-derived
- r2_p_bh_rho (run r20261101181215-dcccfa): not re-derived
- r4_sex_Q (run r20261101181215-dcccfa): differs from the re-derivation
- r4_sex_p_holm (run r20261101181215-dcccfa): differs from the re-derivation
- recov_l04_bias_0 (run r20261101181215-dcccfa): not re-derived
- recov_l04_bias_m03 (run r20261101181215-dcccfa): not re-derived
- recov_l04_bias_p03 (run r20261101181215-dcccfa): not re-derived
- recov_l04_cover_0 (run r20261101181215-dcccfa): not re-derived
- recov_l04_cover_m03 (run r20261101181215-dcccfa): not re-derived
- recov_l04_cover_p03 (run r20261101181215-dcccfa): not re-derived
- recov_l04_rho0_est_q05 (run r20261101181215-dcccfa): not re-derived
- recov_l04_rho0_est_q95 (run r20261101181215-dcccfa): not re-derived
- recov_l08_bias_0 (run r20261101181215-dcccfa): not re-derived
- recov_l08_bias_m03 (run r20261101181215-dcccfa): not re-derived
- recov_l08_bias_p03 (run r20261101181215-dcccfa): not re-derived
- recov_l08_cover_0 (run r20261101181215-dcccfa): not re-derived
- recov_l08_cover_m03 (run r20261101181215-dcccfa): not re-derived
- recov_l08_cover_p03 (run r20261101181215-dcccfa): not re-derived
- recov_l08_rho0_est_q05 (run r20261101181215-dcccfa): not re-derived
- recov_l08_rho0_est_q95 (run r20261101181215-dcccfa): not re-derived
- recov_noP_l04_bias_0 (run r20261101181215-dcccfa): not re-derived
- recov_noP_l04_bias_m03 (run r20261101181215-dcccfa): not re-derived
- recov_noP_l04_cover_0 (run r20261101181215-dcccfa): not re-derived
- recov_noP_l04_cover_m03 (run r20261101181215-dcccfa): not re-derived
- recov_noWTP_l04_bias_0 (run r20261101181215-dcccfa): not re-derived
- recov_noWTP_l04_bias_m03 (run r20261101181215-dcccfa): not re-derived
- recov_noWTP_l04_cover_0 (run r20261101181215-dcccfa): not re-derived
- recov_noWTP_l04_cover_m03 (run r20261101181215-dcccfa): not re-derived
- rho_L (run r20261101181215-dcccfa): not re-derived
- rho_L_boundary_share (run r20261101181215-dcccfa): not re-derived
- rho_L_ci_high (run r20261101181215-dcccfa): not re-derived
- rho_L_ci_low (run r20261101181215-dcccfa): not re-derived
- rho_L_n_dropped (run r20261101181215-dcccfa): not re-derived
- rho_L_noP (run r20261101181215-dcccfa): not re-derived
- rho_L_noP_boundary_share (run r20261101181215-dcccfa): not re-derived
- rho_L_noP_ci_high (run r20261101181215-dcccfa): not re-derived
- rho_L_noP_ci_low (run r20261101181215-dcccfa): not re-derived
- rho_L_noWTP (run r20261101181215-dcccfa): not re-derived
- rho_L_noWTP_boundary_share (run r20261101181215-dcccfa): not re-derived
- rho_L_noWTP_ci_high (run r20261101181215-dcccfa): not re-derived
- rho_L_noWTP_ci_low (run r20261101181215-dcccfa): not re-derived
- rho_L_prof_ci_high (run r20261101181215-dcccfa): not re-derived
- rho_L_prof_ci_low (run r20261101181215-dcccfa): not re-derived
- rho_L_svd (run r20261101181215-dcccfa): not re-derived
- rho_L_svd_boundary_share (run r20261101181215-dcccfa): not re-derived
- rho_L_svd_ci_high (run r20261101181215-dcccfa): not re-derived
- rho_L_svd_ci_low (run r20261101181215-dcccfa): not re-derived
- rho_L_svd_prof_ci_high (run r20261101181215-dcccfa): not re-derived
- rho_L_svd_prof_ci_low (run r20261101181215-dcccfa): not re-derived

Re-derivation attempts:

- re-derivation record 782 of run r20261101181215-dcccfa: 14 differ, 97 not re-derived
- re-derivation record 827 of run r20261101181215-dcccfa: 13 differ, 104 not re-derived

### Claims

| Claim | Strength | Rule | Numbers | Not re-derived | Tagged numbers |
|---|---|---|---|---|---|
| C1 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261101181215-dcccfa:r1_gain_mean, r20261101181215-dcccfa:r1_gain_ci_low, r20261101181215-dcccfa:r1_gain_ci_high, r20261101181215-dcccfa:k_star, r20261101181215-dcccfa:r1_n_units, r20261101181215-dcccfa:r1_refit_width_ratio, r20261101181215-dcccfa:r1_refit_width_ratio_q95, r20261101181215-dcccfa:r4_sex_b1_gain, r20261101181215-dcccfa:r4_sex_b1_ci_low, r20261101181215-dcccfa:r4_sex_b1_ci_high, r20261101181215-dcccfa:r4_sex_b2_gain, r20261101181215-dcccfa:r4_sex_b2_ci_low, r20261101181215-dcccfa:r4_sex_b2_ci_high, r20261101181215-dcccfa:r4_sex_p_holm | r1_refit_width_ratio, r1_refit_width_ratio_q95, r4_sex_p_holm | r1_refit_width_ratio (not re-derived), r1_refit_width_ratio_q95 (not re-derived), r4_sex_p_holm (differs from the re-derivation) |
| C8 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261101181215-dcccfa:r4_sex_b1_gain, r20261101181215-dcccfa:r4_sex_b1_ci_low, r20261101181215-dcccfa:r4_sex_b1_ci_high, r20261101181215-dcccfa:r4_sex_b2_gain, r20261101181215-dcccfa:r4_sex_b2_ci_low, r20261101181215-dcccfa:r4_sex_b2_ci_high, r20261101181215-dcccfa:grp_eta_sex, r20261101181215-dcccfa:r1_refit_width_ratio, r20261101181215-dcccfa:r4_sex_Q, r20261101181215-dcccfa:r4_sex_p_holm, r20261101181215-dcccfa:r4_sex_b1_n, r20261101181215-dcccfa:r4_sex_b2_n | r1_refit_width_ratio, r4_sex_Q, r4_sex_p_holm | r1_refit_width_ratio (not re-derived), r4_sex_Q (differs from the re-derivation), r4_sex_p_holm (differs from the re-derivation) |
| C2 | moderate | min(proposed, moderate): exploratory, every cited number is a matched key number | r20261101181215-dcccfa:calib_slope_k1, r20261101181215-dcccfa:calib_slope_k1_ci_low, r20261101181215-dcccfa:calib_slope_k1_ci_high, r20261101181215-dcccfa:calib_slope_k0, r20261101181215-dcccfa:calib_slope_k0_ci_low, r20261101181215-dcccfa:calib_slope_k0_ci_high, r20261101181215-dcccfa:ece_diff, r20261101181215-dcccfa:ece_diff_ci_low, r20261101181215-dcccfa:ece_diff_ci_high | none | none |
| C3 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261101181215-dcccfa:r_V, r20261101181215-dcccfa:r_V_ci_low, r20261101181215-dcccfa:r_V_ci_high, r20261101181215-dcccfa:r_V_n_units, r20261101181215-dcccfa:g_e, r20261101181215-dcccfa:g_e_ci_low, r20261101181215-dcccfa:g_e_ci_high, r20261101181215-dcccfa:g_e_weighted, r20261101181215-dcccfa:g_e_weighted_ci_low, r20261101181215-dcccfa:g_e_weighted_ci_high | g_e, g_e_ci_low, g_e_ci_high, g_e_weighted, g_e_weighted_ci_low, g_e_weighted_ci_high | g_e (not re-derived), g_e_ci_low (not re-derived), g_e_ci_high (not re-derived), g_e_weighted (not re-derived), g_e_weighted_ci_low (not re-derived), g_e_weighted_ci_high (not re-derived) |
| C11 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261101181215-dcccfa:r2b_A, r20261101181215-dcccfa:r2b_A_ci_low, r20261101181215-dcccfa:r2b_B, r20261101181215-dcccfa:r_V, r20261101181215-dcccfa:r1_gain_mean, r20261101181215-dcccfa:r2c_corr_c5 | r2c_corr_c5 | none |
| C4 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261101181215-dcccfa:r1_gain_rq, r20261101181215-dcccfa:r1_gain_rq_ci_low, r20261101181215-dcccfa:r1_gain_rq_ci_high, r20261101181215-dcccfa:r1_gain_mean, r20261101181215-dcccfa:r1_refit_width_ratio, r20261101181215-dcccfa:r1_refit_width_ratio_q95, r20261101181215-dcccfa:n_screened_out_rq, r20261101181215-dcccfa:r4_sex_b1_gain, r20261101181215-dcccfa:r4_sex_b1_ci_low, r20261101181215-dcccfa:r4_sex_b1_ci_high, r20261101181215-dcccfa:r4_sex_b2_gain, r20261101181215-dcccfa:r4_sex_b2_ci_low, r20261101181215-dcccfa:r4_sex_b2_ci_high, r20261101181215-dcccfa:r4_sex_p_holm | r1_refit_width_ratio, r1_refit_width_ratio_q95, r4_sex_p_holm | r1_refit_width_ratio (not re-derived), r1_refit_width_ratio_q95 (not re-derived), r4_sex_p_holm (differs from the re-derivation) |
| C5 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261101181215-dcccfa:r1_gain_ridge5, r20261101181215-dcccfa:r1_gain_ridge5_ci_low, r20261101181215-dcccfa:r1_gain_ridge5_ci_high, r20261101181215-dcccfa:r1_gain_collapse10, r20261101181215-dcccfa:r1_gain_collapse10_ci_low, r20261101181215-dcccfa:r1_gain_collapse10_ci_high, r20261101181215-dcccfa:r1_gain_noTD, r20261101181215-dcccfa:r1_gain_noTD_ci_low, r20261101181215-dcccfa:r1_gain_noTD_ci_high, r20261101181215-dcccfa:r1_refit_width_ratio, r20261101181215-dcccfa:r4_sex_b1_gain, r20261101181215-dcccfa:r4_sex_b1_ci_low, r20261101181215-dcccfa:r4_sex_b1_ci_high, r20261101181215-dcccfa:r4_sex_b2_gain, r20261101181215-dcccfa:r4_sex_b2_ci_low, r20261101181215-dcccfa:r4_sex_b2_ci_high, r20261101181215-dcccfa:r4_sex_p_holm | r1_refit_width_ratio, r4_sex_p_holm | r1_refit_width_ratio (not re-derived), r4_sex_p_holm (differs from the re-derivation) |
| C6 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261101181215-dcccfa:r2b_A, r20261101181215-dcccfa:r2b_A_ci_low, r20261101181215-dcccfa:r2b_A_ci_high, r20261101181215-dcccfa:r1_refit_width_ratio, r20261101181215-dcccfa:r1_refit_width_ratio_q95 | r1_refit_width_ratio, r1_refit_width_ratio_q95 | r1_refit_width_ratio (not re-derived), r1_refit_width_ratio_q95 (not re-derived) |
| C7 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261101181215-dcccfa:r2b_B, r20261101181215-dcccfa:r2b_B_ci_low, r20261101181215-dcccfa:r2b_B_ci_high, r20261101181215-dcccfa:r1_gain_mean, r20261101181215-dcccfa:r1_refit_width_ratio | r1_refit_width_ratio | r1_refit_width_ratio (not re-derived) |
| C9 | weak | min(proposed, moderate): exploratory, every cited number is a matched key number | r20261101181215-dcccfa:r4_educ_p_holm, r20261101181215-dcccfa:r4_age_p_holm, r20261101181215-dcccfa:r4_income_p_holm, r20261101181215-dcccfa:r4_educ_b1_gain, r20261101181215-dcccfa:r4_educ_b1_ci_low, r20261101181215-dcccfa:r4_educ_b1_ci_high, r20261101181215-dcccfa:r4_educ_b2_gain, r20261101181215-dcccfa:r4_educ_b2_ci_low, r20261101181215-dcccfa:r4_educ_b2_ci_high, r20261101181215-dcccfa:r4_educ_b3_gain, r20261101181215-dcccfa:r4_educ_b3_ci_low, r20261101181215-dcccfa:r4_educ_b3_ci_high, r20261101181215-dcccfa:r4_age_b1_gain, r20261101181215-dcccfa:r4_age_b1_ci_low, r20261101181215-dcccfa:r4_age_b1_ci_high, r20261101181215-dcccfa:r4_age_b2_gain, r20261101181215-dcccfa:r4_age_b2_ci_low, r20261101181215-dcccfa:r4_age_b2_ci_high, r20261101181215-dcccfa:r4_age_b3_gain, r20261101181215-dcccfa:r4_age_b3_ci_low, r20261101181215-dcccfa:r4_age_b3_ci_high, r20261101181215-dcccfa:r4_income_b1_gain, r20261101181215-dcccfa:r4_income_b1_ci_low, r20261101181215-dcccfa:r4_income_b1_ci_high, r20261101181215-dcccfa:r4_income_b2_gain, r20261101181215-dcccfa:r4_income_b2_ci_low, r20261101181215-dcccfa:r4_income_b2_ci_high, r20261101181215-dcccfa:r4_income_b3_gain, r20261101181215-dcccfa:r4_income_b3_ci_low, r20261101181215-dcccfa:r4_income_b3_ci_high, r20261101181215-dcccfa:r4_income_b3_n | none | none |
| C10 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261101181215-dcccfa:r1_gain_fam_M, r20261101181215-dcccfa:r1_gain_fam_M_ci_low, r20261101181215-dcccfa:r1_gain_fam_M_ci_high, r20261101181215-dcccfa:r1_gain_fam_P, r20261101181215-dcccfa:r1_gain_fam_P_ci_low, r20261101181215-dcccfa:r1_gain_fam_P_ci_high, r20261101181215-dcccfa:r1_gain_fam_V, r20261101181215-dcccfa:r1_gain_fam_V_ci_low, r20261101181215-dcccfa:r1_gain_fam_V_ci_high, r20261101181215-dcccfa:r1_gain_fam_U, r20261101181215-dcccfa:r1_gain_fam_U_ci_low, r20261101181215-dcccfa:r1_share_positive, r20261101181215-dcccfa:r1_gain_person_sd, r20261101181215-dcccfa:r1_refit_width_ratio, r20261101181215-dcccfa:r1_p_fam_M_bh | r1_gain_fam_V, r1_gain_fam_U_ci_low, r1_share_positive, r1_gain_person_sd, r1_refit_width_ratio, r1_p_fam_M_bh | r1_gain_fam_V (differs from the re-derivation), r1_gain_fam_U_ci_low (differs from the re-derivation), r1_share_positive (differs from the re-derivation), r1_gain_person_sd (differs from the re-derivation), r1_refit_width_ratio (not re-derived), r1_p_fam_M_bh (differs from the re-derivation) |

### Sources (verified: fetched, with a quote)

- [S4] data/catalogue/econographics.md register row lacks YouGov and terms-tab caveat. data/catalogue/econographics.md. Quote: ""| Licence (as seen at fetch) | CC0-1.0 (CC0-1.0) |" / "| Commercial use | yes |" with no YouGov or terms line in the file"
- [S2] Jack, McDermott and Sautmann 2022 report MPL order effects. https://nber.org/papers/w30433. Quote: "significant order effects exist which, if uncorrected, would lead to distorted conclusions"
- [S3] Drichoutis and Lusk 2016 venue. https://ideas.repec.org/a/kap/jrisku/v53y2016i2d10.1007_s11166-016-9248-5.html. Quote: ""What can multiple price lists really tell us about risk preferences?" Andreas C. Drichoutis & Jayson L. Lusk, Journal of Risk and Uncertainty, Volume 53, Issue 2, Pages 89-106, 2016, DOI 10.1007/s11166-016-9248-5"

### Deviations from the plan

- Plan 7: 'Estimation: EM with fixed quadrature (Bock-Aitkin). M-step per screen by scipy.optimize.minimize (L-BFGS-B)': The same penalised marginal likelihood on the same quadrature is maximised directly with L-BFGS-B. The gradient comes from the Fisher identity, which equals the EM M-step gradient at the current point. The estimand is unchanged. Nested EM with per-screen inner optimisation is far too slow for about 40,600 fits in numpy. The convergence rule (change below 1e-6 x n_obs for 3 consecutive iterations, max 1000) is applied in a callback. A fit also counts as converged when L-BFGS-B reports success, or ends in a line-search stop with its last change below that rule.
- Plan 7: parameters unbounded except the transforms: Box bounds were added for numerical safety: log loadings in [-12, 3], log threshold gaps in [-12, 5], z = atanh(rho) in [-4, 4]. They keep exp() finite. The lower bound exp(-12) is below the 0.01 boundary cut, so the boundary rule still detects near-zero loadings.
- Plan 3.1 and section 0: row base and never codes come from Gate 1 (data_units cross-tab against Min/Max): Gate 1 never ran. The row base is 1, taken from the catalogue facts: all oriented screens range from 2 to J. The never-switch code is -1, observed on D and accepted on T. The plan's mapping rule (a screen with any unmapped value is dropped) is applied in the script. FirstRHSRow has no separate skipped code, so skipped cannot be told from never on D. Robustness 8 (D code -1 = missing) is therefore always computed.
- Plan 3.4: the fold-only rule merges an empty category with its inner neighbour: The same merge rule is applied to model L bootstrap replicates and refit-check replicates. Recovery and timing sets are collapsed with the threshold-5 rule on their own counts. The plan is silent on these cases, and empty categories make the thresholds diverge.
- Plan 7 / 9.4: L-noP 'F- on WTP1-2 only' with free positive loadings: Carried minor m1 (lab head and critic): the two WTP F- loadings are constrained equal, as one shared positive loading, in both the fit and the recovery simulation. The variant stays descriptive.
- Plan 17: timing rule with cuts (a) to (d), no end state: Carried minor m4: if the projection is still above 700 CPU hours after all cuts, the script raises before any real fit and the project returns to the lab head. The projection prices profile and recovery fits at the model L time, and a k = 3 fit at 6 times the model L time (the ratio of quadrature nodes, 1331 to 225).
- Plan 17 cuts (c) and (d) drop robustness items 9 and 10 and halve the null sets, while those are plan key numbers: factoryplot needs every key number and finite values. If cut (c) fires, r1_gain_ridge1* and r1_gain_collapse10* are written as -999 with robust_items_9_10_dropped = 1. If no order-statistic pair exists (n = 25), null_r1_gain_q95_ci_high (meaning +infinity) is written as 999 with null_q95_ci_high_infinite = 1.
- Plan 7: covariate and loading penalties: The testlet SD (T, X and the L-noP V testlet) and the common RP loading are penalised as loadings, with SD 2. All covariate columns, including dummies, are standardised with training-fold mean and SD, and zero-variance columns are dropped. Missing C values other than c1 are filled with the training mean and given a missing dummy.
- Plan 7 Models: reported-only models (0, 0 + Z, 1 + Z, 0 + C, 1 + C, RP + Z, RP + Z + C, RPf + Z + C-, correlated E + R), varimax rotation, fold sign alignment, reliability diagrams, R2-pairs, R2-P34, R2-desc, R loadings at the rotation ends, and k* under the screen-out: Not implemented. None has a key number, and all are description only. The screen-out and weighted arms cover the 6 models in the plan's cost line (R1 and the R2 set), not k*.
- Plan 9.6: R2c uses theta_1 test-person scores: R2c correlations (r2c_corr_*, description only) use the full-pilot EAP of 1 + Z + C, with C from all screens.
- Plan 9.4: each simulated set is fitted 'with the same model and estimator as the real data' (full-pilot fits use 3 starts): Recovery fits use 1 start (seed 7101) plus the 7104 retry, and no covariates. This matches the plan's cost line of 1 fit plus the profile per set.
- Plan 9.1: profile CI ends by linear interpolation on the 20-point grid: An end that never crosses the 2.706 cut inside the grid is reported as -1 or +1.
- Plan 8.2: row-level log score and uniform baseline use 'offered rows': The number of offered options is taken as the plan 3.1 category count: J - 1 on standard screens, J on T, J + 1 on D. A collapsed category's probability is split equally over its options.
- Plan 6: simulated null sets 'apply the frozen collapse table and recompute C': The simulation gives collapsed categories. To compute C, a row inside each collapsed category is drawn uniformly (seed 4404 stream). The pilot's missing pattern is kept.
- Plan 17: timing run seed not specified: Seed 4400 is used for the timing simulation only.
- Plan 5 / robustness 7: 'pew_churatd_pdl added to Z': Coded as a categorical variable, as vocabulary.csv says: one dummy per observed level except the lowest.
- Plan 9.1: model L bootstrap 'start at the full-pilot estimate': Thresholds are re-initialised from replicate marginals on screens where the empty-category merge changed the category count. All other parameters start at the full-pilot estimate.
- Plan 12: Cochran Q permutation fallback: The p-value is (1 + count of permuted Q >= observed Q) / 10,001. The sign-flip test uses the same +1 convention, with two-sided |mean|.
- Plan 8.4: refit check, persons resampled and folds assigned by unique caseid: Unique persons are assigned to folds with the plan 8.1 education-stratified rule, using the seed-4403 stream. Copies inherit their person's fold. The 1,000 resamples of the replicate values continue that stream.
- Plan 13 rule 1: non-finite gains counted: One running count over all contrasts (n_nonfinite_gains) instead of one count per contrast.
- Plan 17 timing rule: 'If the projected total exceeds 700 CPU hours, cut in this fixed order until under: (a) ... (d)', with end state m4 (stop before any real fit and return to the lab head if still above 700 CPU hours).: Attempt 1 was killed by the sandbox at 1800 s wall, a limit the plan did not know about. The plan's own estimate (about 106 wall hours on 32 cores) cannot fit in it. I kept the 700 CPU-hour cut order unchanged and added a second gate with the same m4 end state: the timing run gets 300 s, and the script stops before any real fit if the projected wall time is more than the sandbox budget left. Later batches also have a hard deadline. This is based on the sandbox limit, not on any result. No planned computation was removed or shortened; whether to shorten it is left to the lab head and owner.
- Script header lists seed 4400 for the timing run only (not in the plan): Carried from attempt 1 and unchanged. The plan names a timing run but no seed for it.
- Plan 0 step 2 and 3.1: "Gate 1 ... pilot list, row base, never-switch codes, D missing pattern, sentinel check" before the coding is fixed: Gate 1 not run; resolved by the plan 3.1 fallback (both D codings run), R1 insensitive (r1_gain_Dalt 0.0190 vs 0.0193); sentinel check (-1000/12000) stays open. main.py takes the row base (oriented screens 2..J) from the catalogue facts file and reads D code -1 as never-switch in the primary run (main.py:1338-1383); the alternative reads it as skipped. data_units is not in allowed_tasks, so the FirstRHSRow against Min/Max cross-tab cannot be run in this round.
- Number logscore_row_uniform: "mean over pilot person-screen cells of -log(number of offered rows on that screen, design J per plan 3.1)" (also plan 8.2 "Uniform baseline = mean of -log(number of offered rows)"): Wording correction, no code change. main.py:1942 uses -log(Kd), with Kd the offered categories of plan 3.1 (J-1 standard, J on T, J+1 on D). These are the possible outcomes and the same support over which logscore_row_k0/k1 spread probability (main.py:1683-1699). Literal J would count row 1, which a person cannot choose as the first right-hand row on standard screens. The plan text should read 'number of offered categories Kd of plan 3.1'. Value unchanged: -2.8091. This follows from the plan's own 3.1 definitions, not from any result.

### Attempts

- analysis_script runs failed: 1
- analysis_script runs passed: 7
- converge runs passed: 2
- critic runs failed: 7
- critic runs passed: 21
- critic_rederive runs passed: 2
- interpret runs failed: 1
- interpret runs passed: 6
- run_rederive runs passed: 2
- run_script runs failed: 9
- run_script runs passed: 1
- fix rounds: 12
- re-derivations (passed of all): 0 of 2

### Limitations found by the factory

- Exploratory work on the exploration part of the data only. No claim here is confirmatory.
- Thin pilot run: only 200 units of the exploration part of econographics were used.
- C1: The pooled R1 gain hides a sex difference under fixed-gain SEs: male 0.043 [0.027, 0.059], female -0.003 [-0.032, 0.022] / +0.002 [-0.025, 0.026]; Holm p 0.077 / 0.088 passes at 0.10 under fixed-gain SEs in both implementations but is not robust to the refit widening (see C8).
- C1: r4_sex_p_holm is description only (tagged mismatch in the stale carried_tags, matches in the current comparison).
- C1: H1n and H5 rest on the same step 0-1 CI and count as one finding.
- C1: kstep_12 was not tested (fixed sequence stopped at k* = 0) and was not re-derived.
- C1: r1_refit_width_ratio and its q95 were not re-derived and are used only to widen intervals.
- C1: r1_p 0.059 / 0.019 is a mismatch, given as description only, not as evidence.
- C1: Per-person gains are very skewed (analyst only); a few persons carry much of the signal.
- C1: Gate 1 not run; resolved by the plan 3.1 fallback, both D codings run, R1 insensitive; sentinel check open.
- C1: 'Beyond Z' means beyond shrunk demographics (ridge SD 0.5); the deployed screen order is unverified.
- C1: Pilot of 200 exploration persons only.
- C1 cites numbers that were not re-derived: r1_refit_width_ratio, r1_refit_width_ratio_q95, r4_sex_p_holm
- C2: The plan framed H4 as a null; the result is miscalibration, an unexpected direction.
- C2: The slope bootstrap does not refit the models and may be too narrow. Widened by the borrowed R1 ratio of 2.05 (widening only), the k1 interval is about 0.672 to 0.912 and still excludes 1 (my arithmetic).
- C2: The ece_diff CI lower end is close to 0 in both runs; no claim hinges on its sign.
- C2: The slope is pooled over collapsed categories; per-screen calibration was not examined.
- C2: Pilot of 200 persons.
- C3: No equivalence bound exists for r_V, so this is not a null finding; 'null' is a schema placeholder for 'description'.
- C3: G_E (both versions) was not re-derived and is weight-sensitive (the sign flips under survey weights); it supports no claim on its own.
- C3: Model L is 'not identified at this n (l04 arm), analyst run only, not re-derived'. No claim on the direction of rho; the profile CI is not evidence that rho > 0.
- C3: The F- loading bootstrap does not contain its point estimate (not re-derived).
- C3: All minus screens are P or WTP, so outside the WTA/WTP pair construct and layout are confounded.
- C3: Screen orientation comes from one 2017 walk-through; the match with the fielded instrument is unverified.
- C3 cites numbers that were not re-derived: g_e, g_e_ci_low, g_e_ci_high, g_e_weighted, g_e_weighted_ci_low, g_e_weighted_ci_high
- C4: The pooled R1 gain hides a sex difference under fixed-gain SEs: male 0.043 [0.027, 0.059], female -0.003 [-0.032, 0.022] / +0.002 [-0.025, 0.026]; Holm p 0.077 / 0.088 passes at 0.10 under fixed-gain SEs in both implementations but is not robust to the refit widening (see C8).
- C4: r4_sex_p_holm is description only.
- C4: Carried condition restated: the screen-out CI lower end is -0.0023 (main) and +0.0048 (independent re-derivation); its sign depends on the implementation.
- C4: The screen-out removes only fully constant responders; a near-constant-p trim was not run.
- C4: The refit ratio was measured on the full-sample R1 and not re-derived; it is used only to widen.
- C4: Response-style alternative: c5 correlates 0.27 with the factor (analyst only).
- C4 cites numbers that were not re-derived: r1_refit_width_ratio, r1_refit_width_ratio_q95, r4_sex_p_holm
- C5: The pooled R1 gain hides a sex difference under fixed-gain SEs: male 0.043 [0.027, 0.059], female -0.003 [-0.032, 0.022] / +0.002 [-0.025, 0.026]; Holm p 0.077 / 0.088 passes at 0.10 under fixed-gain SEs in both implementations but is not robust to the refit widening (see C8).
- C5: r4_sex_p_holm is description only.
- C5: The refit ratio is borrowed from the primary R1 and was not re-derived; it is used only to widen. At 2.05, ridge5 is about -0.013 to 0.045 and collapse10 about -0.011 to 0.049 (my arithmetic).
- C5: The survey-weighted R1 (0.024 / 0.019) is treated as tagged under the stale carried_tags and given as description only.
- C5: The thetaA, church and Dalt arms were not re-derived and are not cited.
- C5: Ridge SD 5 keeps a similar point estimate, which argues against absorbed Z variance as the main source but does not exclude it.
- C5 cites numbers that were not re-derived: r1_refit_width_ratio, r4_sex_p_holm
- C6: The refit ratio was measured on R1, not on R2b, and not re-derived; it is used only to widen (at 1.81, about 0.006 to 0.109).
- C6: The habit label also needs an identified rho in model L, which failed.
- C6: A fixed-loading RP factor fits near-deterministic responders best, so the gain may come from a few persons (follow-up untested).
- C6: A positive row tendency can also come from shared fatigue or block-level position drift; the deployed screen order is unverified.
- C6: Survey weights were not applied to R2b.
- C6 cites numbers that were not re-derived: r1_refit_width_ratio, r1_refit_width_ratio_q95
- C7: The refit ratio is borrowed from R1 and was not re-derived; it is used only to widen.
- C7: The baseline uses C- (no c5); with c5 in C the comparison is R1, not R2b.
- C7: Equivalence holds at the n = 200 pilot only; the point estimates are the informative part.
- C7 cites numbers that were not re-derived: r1_refit_width_ratio
- C8: Widened by 1.81, the per-sex intervals are about 0.014 to 0.071 (male) and -0.053 to 0.046 (female), and they overlap (my arithmetic).
- C8: There is no registered CI for the male-female difference; the confirmatory quantity is a refit-bootstrap CI for that difference.
- C8: r4_sex_Q (5.34 / 5.17) and r4_sex_p_holm (0.077 / 0.088) match in the current comparison but are tagged mismatch in the stale carried_tags; they are treated as tagged and given as description only. Holm passes at 0.10 under fixed-gain SEs in both implementations but is not robust to the refit widening.
- C8: The Q weights use fixed-gain SEs; with widened SEs Q falls to about 1.6 and would most likely not pass Holm (my arithmetic).
- C8: The permutation fallback was used (assumption 3 failed).
- C8: grp_eta_sex is about 0.02: the factor score does not track sex, but its predictive value differs by sex.
- C8: A sex difference in response style or near-constant responding is untested and could explain the result.
- C8 cites numbers that were not re-derived: r1_refit_width_ratio, r4_sex_Q, r4_sex_p_holm
- C9: H6 is defined on pairwise band differences; no registered CI for these differences exists, and the band CIs alone cannot show equivalence.
- C9: The band CIs are fixed-gain and likely too narrow; refit widening would move them further from any equivalence.
- C9: Bands hold 47 to 73 persons, so power for equivalence is low; income band 3 has only 47.
- C9: Inconclusive is not 'no effect'.
- C10: Tail-sensitive, both values given: fam_V 0.039 / 0.050, fam_U_ci_low -0.033 / -0.013, share_positive 0.675 / 0.700, person_sd 0.146 / 0.132 (all tagged mismatch).
- C10: BH-adjusted p 0.197 / 0.127 for M, V, P and X (description only, implementation-sensitive).
- C10: X's CI excludes 0 only in the re-derivation, and so does P's (upper end -0.003).
- C10: P holds only probability weighting screens, so construct and orientation are confounded.
- C10: T and D sit at fixed survey slots, so position is not separable.
- C10: No equivalence bound applies to per-family gains.
- C10 cites numbers that were not re-derived: r1_gain_fam_V, r1_gain_fam_U_ci_low, r1_share_positive, r1_gain_person_sd, r1_refit_width_ratio, r1_p_fam_M_bh
- C11: The habit label failed its own rule (r2b_A CI low below +0.05; rho not identified).
- C11: r2c_corr_c5 is an unplanned descriptive candidate, analyst only, not re-derived.
- C11: The tail-fit reading is not excluded: the screen-out, near-constant-p trim and top-5-percent share tests on r2b_A/B have not been run.
- C11: Masked content, construct difference and position drift are not excluded.
- C11: Background on row-position response styles is [unverified].
- C11 cites numbers that were not re-derived: r2c_corr_c5
- Exploratory carried gate (D-037): 17 key numbers differ from the blind re-derivation and 104 were not re-derived. Each is labelled where it is cited, and a tagged primary number supports no claim.
- critic at 5-analysis: 111 of 253 numbers have no re-derivation (comparison: derived null, 'not derived'). They include every number that decides the H2 and H3 labels (recov_L_pass inputs, rho_L and its CIs, boundary shares, g_e, g_r, g_minus and their S-VD repeats), the k* step 1-2 and 2-3 numbers, and the refit width ratio. That ratio decides how far all fixed-gain CIs can be trusted. A missing re-derivation is at least major.
- critic at 5-analysis: There are 14 mismatches outside tolerance and no analyst reply yet. The serious ones: r1_gain_weighted 0.0237 vs 0.0137, with ci_low 0.0078 vs -0.0027 (the sign flips, so it decides whether the weighted R1 CI excludes 0). r4_sex_Q 5.34 vs 5.99. All 7 BH family p-values differ (for example D 0.511 vs 0.247), which points to a different test choice per family (t vs permutation, or the (1+c)/(N+1) rule). r1_gain_person_sd 0.146 vs 0.134 is plausible under kurtosis 34, but needs an explanation. logscore_row_uniform: main uses Kd (J-1, J or J+1 offered categories, main.py:1942), the re-deriver used design J. The plan text ('number of offered rows ... design J') supports both readings.
- critic at 5-analysis: The refit check gives a width ratio of 1.81 (resampling range 1.53 to 2.05). The fixed-gain person bootstrap CIs are therefore about 1.5 to 2 times too narrow. If the R1 CI [0.0017, 0.0350] (width 0.033) is widened by 1.81 around 0.0193, it becomes about [-0.011, 0.049]. At 2.05 it becomes about [-0.015, 0.054]. So 'CI excludes 0' is not robust, and H1n equivalence (h1n_equiv = 1) only just holds and fails at the top of the ratio range. The same applies to H5 (it uses the same step 0-1 contrast), to the per-family gains, to the R4 band CIs and to the R2 gains. The plan made the check descriptive (F3), so this is not a deviation, but it changes what counts as a finding.
- critic at 5-analysis: Family D uses Holm at alpha 0.10. r4_sex_p_holm = 0.077 (main) and 0.055 (re-derived) are both below 0.10, so the plan's own rule finds sex heterogeneity. Male gain is 0.043 [0.027, 0.059], female -0.003 [-0.032, 0.022]. h6_equiv = 0. The Q values disagree beyond tolerance, and the Q weights come from the fixed-gain bootstrap variances, which the refit check shows are understated. The heterogeneity may therefore be overstated.
- critic at 5-analysis: The Gate 1 data_units cross-tab of FirstRHSRow against Min/Max was never run (handoffs r20261027104309, r20261030152426, r20261101153854). main.py:1339 reads the row base 'from the catalogue facts' and assumes that -1 means never-switch on T and D. The facts file shows D with min -1 and 14 distinct values for J = 13, so -1 could be never-switch or skipped. The sentinel check is not done. The effect looks small: r1_gain_Dalt = 0.0190 against primary 0.0193, and main.py:1938 runs the plan 3.8 fallback unconditionally. The carried condition is still formally open.
- critic at 5-analysis: The second re-derivation (reviews/303/rederive.py, run r20261102070615-175c69) covers 136 of 253 numbers, fewer than the first (142). The lab head's route r20261102064818 asked for the model L fit, an l04 recovery arm, g_e/g_r/g_minus and the refit width ratio. critic_rederive declined all of them on budget grounds. So rho_L*, the fplus/fminus loadings, all recov_* (and so recov_L_pass = 0, the 'not identified' label), all R2 G gains, er_rotation_width_deg, r1_refit_width_ratio*, kstep_*, null_r1_gain_* and the r2_p_bh_* values are analyst-only. I treat this as closed for stage 5 because no label decision depends only on these numbers (see body). That holds only if the lab head's tag rule is enforced at stage 6.
- critic at 6-claims: The ledger claims list and analysis/claims/interpretation.md hold claim records only for C6-C11. The headline results have no claim record: R1/H1 not supported, H1n/H5 'within plus or minus 0.05 under the fixed-gain CI; borderline under refit' (one finding), k* = 0, H4 calibration failure (slope 0.792 [0.734, 0.851] / 0.798 [0.740, 0.855]), and the content label not given (r_V 0.086 [-0.051, 0.225], model L not identified). interpretation.md has the prose for these but no ids, number_refs or strength. A grep for C1-C5 in analysis/ finds nothing. If the runner dropped them, say why. If they were never written, the stage deliverable is incomplete.
- critic at 6-claims: The claim says the family M and V gains are 'positive with CIs excluding 0' and calls them 'BH-corrected descriptive results'. The CIs are unadjusted 90 percent person-bootstrap CIs. The plan's family E correction (BH FDR 0.05) gives r1_p_fam_M_bh and r1_p_fam_V_bh = 0.197 (main) / 0.127 (re-derived). So under the plan's own correction no family gain differs from 0. The 'BH-corrected' label attaches to a statement that BH does not support. The caveat also concedes that the M and V CIs include 0 after 1.8x widening. The P contrast ('minus-orientation family ... slightly negative') hints at a content or orientation reading that construct confounding (P is all probability weighting) does not allow.
- critic at 6-claims: claim_kind is 'null', but the text asserts an effect: 'The R1 gain differs by sex'. As a null claim against the H6 bound it fails (h6_equiv = 0). As an effect claim, the heterogeneity is not robust to the refit widening (Q about 5.34/1.81^2 = 1.6, my arithmetic). The text leads with 'differs' and puts the robustness caveat second. Only the main female value (-0.003) is given; the re-derived value is +0.002 [-0.025, 0.026].
- critic at 6-claims: The tag record conflicts with the latest comparison. carried_tags marks r4_sex_Q and r4_sex_p_holm as 'mismatch', but the current rederivation.comparison shows both matching (5.338 vs 5.170, tolerance 0.5; 0.077 vs 0.088, tolerance 0.02). C8 cites both as not_rederived and caps itself on that basis. If the tags are stale, C8 is mis-capped. If they stand, D-037 forbids citing a tagged primary number, and the Holm p is H6's primary test.
- critic at 6-claims: The verification route for the row-tendency reading ('confirm if A's refit CI low exceeds +0.05 and B stays inside plus or minus 0.05') does not tell a population-wide switching tendency apart from the strongest alternative, a few near-deterministic responders. RP (loading +1 on all screens) fits such persons best. r2b_A and r2b_B were never run after the response-quality screen-out or with an influence trim. Follow-up 2 trims only R1, not R2b.
- critic at 6-claims: The ledger claim records for this round still hold only C6 to C11, all with file analysis/claims/interpretation-r2.md. interpretation-r2.md:84-88 lists C1 (R1 null), C2 (calibration failure), C3 (content not given), C4 (screen-out) and C5 (robustness) and says 'Full text, number references and caveats are in the structured output of this run'. None of them reached the ledger. So for the headline findings I cannot check whether each number_refs entry exists and supports the text, whether the first number is a non-count matched key number (D-037), or how the runner set strength. This is the round-1 finding F1 again. Its likely cause is ingestion or validation, not the analysis.
- critic at 6-claims: The ledger's claims list again holds only C6-C11, with C6-C11 updated from analysis/claims/interpretation-r3.md, so the round-3 output was ingested in part. C1-C5 are written out in interpretation-r3.md:76-84, and each lists a matched non-count number first (r1_gain_mean, calib_slope_k1, r_V, r1_gain_rq, r1_gain_ridge5). The headline results, the R1 null and the H4 calibration failure, are therefore missing from the record that the report, the owner digest and stage 7 will use. This is the third round with the same symptom, and in every round exactly 6 records reached the ledger.
- critic at 6-claims: Carried stage-5 condition still open (Family D / sex heterogeneity): 'no pooled population statement about R1 without the per-sex CIs and the Holm result' and 'Report per-sex CIs and no pooled R1 statement'. C1, C4 and C5 each state a pooled R1 gain for the 200 pilot persons. None of their caveats gives the per-sex CIs (male 0.043 [0.027, 0.059], female -0.003 [-0.032, 0.022] / +0.002 [-0.025, 0.026]) or the Holm result (0.077 / 0.088, not robust to refit widening). That evidence appears only in the separate claim C8, so a reader of C1 alone gets a pooled population statement the condition forbids.
- critic at 7-verification: The carried condition for stage 7 asks that the band CIs that exclude 0 (educ b1 0.029 [0.007, 0.050], educ b3 [0.004, 0.048], age b2 [0.013, 0.052], income b3 [0.014, 0.059]) be marked 'fixed-gain, likely too narrow' in the list itself, with the refit-widened note. r6.md:44 is unchanged from r5.md:44. convergence.md does not mention it. The condition is open at its named stage.
- critic at 7-verification: The C2 route still reads 'Miscalibration is confirmed if the refit slope CI excludes 1. H4 equivalence fails if the CI is not inside [0.9, 1.1].' It has no outcome that refutes C2 and no rule for a CI that includes 1 but lies outside [0.9, 1.1]. The carried condition asked for three outcomes, and convergence.md does not close it.
- memorisation risk medium for econographics: I know the source paper and its broad qualitative results (ORIV-corrected correlations, a few clusters, the WTA/WTP disconnect), so factor-structure findings could be produced from memory and would not be novel. I recall no specific numbers. The card's main outputs (held-out switch-row log scores, calibration, layout against content, k*) are not published results that I know of. Aguiar 2026 is after my cutoff.
- memorisation risk medium for econographics: I know the source paper and its broad qualitative results (ORIV-corrected correlations, a few clusters, the WTA/WTP disconnect), so factor-structure findings could come from memory and would not be novel. I recall no specific numbers. The card's core outputs (held-out switch-row log scores, calibration, content against layout, k*) are not published results I know of, and Aguiar 2026 is after my cutoff.

### Data

- econographics: doi:10.7910/DVN/IGVOFO version 1.0, licence CC0-1.0, store key dataverse-10-7910-dvn-igvofo-v1.0
- econographics: doi:10.7910/DVN/IGVOFO version 1.0, licence CC0-1.0, store key dataverse-10-7910-dvn-igvofo-v1.0
- econographics: doi:10.7910/DVN/IGVOFO version 1.0, licence CC0-1.0, store key dataverse-10-7910-dvn-igvofo-v1.0

### Environment

- {'lock_sha': '9fa7c9357c55ba7a', 'python': '3.14.8', 'bwrap': 'bubblewrap 0.13.1'}

### Denominator

- numbers registered: 344
- script runs: 12
- claims current: 11
- numbers used: 102

### Cost (USD at list price)

- adjudicator: 0.542
- analyst: 21.878
- convergence: 2.187
- critic: 25.641
- data_engineer: 0.997
- interpreter: 9.783
- lab_head: 6.788
- memorisation_checker: 0.459
- novelty_searcher: 2.866
- reviewer_primed: 0.956
- reviewer_unprimed: 0.541
- runner: 0
- synthesizer: 1.956
- verifier: 11.015
- writer: 3.313
- total: 88.922

### Owner and builder decisions on this project

- decision 23: task 129 hold -> queued: fetch fix a2b2c0a (PHASE4-LOG item 10): the same plan now passes
- decision 25: Split withdrawn (PHASE4-LOG item 11): econographics.tab writes caseid in scientific notation, econographicsForPCA.tab as integers, so the split put the same persons in both parts. No agent read a spli
- decision 27: task 133 queued -> cancelled: would review the withdrawn split (decision 25); critic 137 reviews the new one
- decision 28: Charter note for the build test project labQ-q04: the copied Lab B line 'No data download in the exploratory phase' conflicts with the Phase 4 definition (decision 16: 200 persons of the exploration p
- decision 29: Q04: How many cross-family person factors predict a person's switch rows on a held-ou: 2 REVISE verdicts at 2-data: allow 2 more rounds (the PI chose "Allow 2 more rounds" at stage 2)
- decision 30: task 142 queued -> cancelled: a runner fetch first rewrites the docs and the register row (PHASE4-LOG item 13)
- decision 31: task 148 queued -> cancelled: requeued after a runner fetch that adds the screenshots PDF (d861343)
- decision 32: task 149 queued -> cancelled: requeued after a runner fetch that adds the screenshots PDF (d861343)
- decision 33: task 150 queued -> cancelled: requeued after a runner fetch that adds the screenshots PDF (d861343)
- decision 34: Q04: How many cross-family person factors predict a person's switch rows on a held-ou: round limit reached (5 lab head rounds): allow 5 more rounds (the PI chose "Allow 5 more rounds")
- decision 35: task 160 hold -> queued: prompt on stdin (37352d5, PHASE4-LOG item 16)
- decision 36: compute budget: one sandbox run may take 20 h
- decision 37: task 177 hold -> cancelled: owner compute budget 20 h (ca583fb): the script reads the budget from FACTORY_SANDBOX_S first
- decision 38: task 178 queued -> cancelled: owner compute budget 20 h (ca583fb): the script reads the budget from FACTORY_SANDBOX_S first
- decision 39: task 179 queued -> cancelled: owner compute budget 20 h (ca583fb): the script reads the budget from FACTORY_SANDBOX_S first
- decision 40: task 180 queued -> cancelled: owner compute budget 20 h (ca583fb): the script reads the budget from FACTORY_SANDBOX_S first
- decision 41: task 182 quarantine -> queued: Claude Code 2.1.311 pinned after the isolation check
- decision 42: [operational detail removed]
- decision 43: [operational detail removed]
- decision 44: [operational detail removed]
- decision 45: [operational detail removed]
- decision 46: Phase 8 item 8.2: labQ-q04 continues from stage 5 at tag live-8.4 with checkpoints. One analysis_script round adds units and per-unit seeds (D-024), with no plan change (plan.md sha256 prefix 76c565ed
- decision 47: [operational detail removed]
- decision 49: task 188 hold -> queued: resume after the 20 h wall deadline (BudgetStop), checkpoints kept, 9,417 units done
- decision 61: task 188 hold -> cancelled: replaced by a vocabulary-only analyst round and a fresh run_script, critic_rederive, run_rederive, critic (all 17,150 units done, the run failed at figure rho_L_bootstrap: 
- decision 62: task 189 queued -> cancelled: replaced by a vocabulary-only analyst round and a fresh run_script, critic_rederive, run_rederive, critic (all 17,150 units done, the run failed at figure rho_L_bootstrap
- decision 63: task 190 queued -> cancelled: replaced by a vocabulary-only analyst round and a fresh run_script, critic_rederive, run_rederive, critic (all 17,150 units done, the run failed at figure rho_L_bootstrap
- decision 64: task 191 queued -> cancelled: replaced by a vocabulary-only analyst round and a fresh run_script, critic_rederive, run_rederive, critic (all 17,150 units done, the run failed at figure rho_L_bootstrap
- decision 83: primary number of plan 373: r1_gain_mean (H1 and the falsification test of the frozen plan both name the mean per-person R1 gain as the estimand; r1_gain_ci_low is only the label threshold (fix check 
- decision 84: Q04: How many cross-family person factors predict a person's switch rows on a held-ou: 2 REVISE verdicts at 6-claims: allow 2 more rounds
- decision 85: Q04: How many cross-family person factors predict a person's switch rows on a held-ou: no work planned at 5-analysis: queue a lab head round (builder: stale point, the gate opened under D-037 and the 
- decision 86: Q04: How many cross-family person factors predict a person's switch rows on a held-ou: round limit reached (10 lab head rounds): allow 5 more rounds (owner allowed labQ-q04 to continue at stage 6 (dec
- decision 87: Q04: How many cross-family person factors predict a person's switch rows on a held-ou: the lab head waits for the owner: continue with the planned tasks (builder: not an ingest fault. The ledger holds
- decision 88: Task 188 (run_script) is on hold: DataError: figure rho_L_bootstrap: labels not in the vocabulary file: ['corr(F+, F-)']: other (builder: stale, task 188 was replaced by 231 which passed)
- decision 89: Q04: How many cross-family person factors predict a person's switch rows on a held-ou: 4 REVISE verdicts at 6-claims: allow 2 more rounds (builder for the owner: the owner allowed labQ-q04 to continue
