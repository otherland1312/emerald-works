# Individual versus population prediction of momentary happiness for new ids in the Great Brain Experiment task

> [!NOTE]
> Editor's note: "blind re-derivation" in this record means a second script written from the plan. It is a code check, not a blind or independent replication. See [METHOD.md](../../METHOD.md) step 5.

## Summary

*Exploratory work under the carried gate (D-037): 65 of 512 key numbers are not confirmed by the blind re-derivation (63 differ, 2 not re-derived). Each is labelled where it is cited.*

This exploratory study asked whether individual happiness models predict the next momentary mood rating of a new Great Brain Experiment id better than population baselines, and found exploratory evidence that the full individual model H beat its own prior predictive P, which uses no information from within the play, by 0.618 nats per rating (id-bootstrap interval 0.6045 to 0.6313, n = 10159 held-out ids) [C1]. H also beat the pooled last-rating baseline, which carries the id's own last rating forward with parameters shared across ids, by 0.4053 nats per rating (interval 0.3947 to 0.4166), while the individual intercept model beat that baseline by only 0.05991 [C2]. The gain over P suggests a rise with ratings seen (mean per-id slope 0.02737), and on a linear fit most of that rise comes from H's own trend, with P's slightly negative linear trend adding a small share even though P's last position scored slightly higher than its first [C4], while the planned dynamics contrast was inconclusive [C7], the drift gain fits individual drift, within-play autocorrelation or response style alike [C8], and calibration was only partly met [C11].

## Question

The card asks: for a new Great Brain Experiment id, how does the log predictive density gain of individual happiness models (hierarchical and independent) over the population model for the next mood rating change with the number of ratings seen, from zero to eleven, and do the central fifty and ninety percent prediction intervals and the randomised PIT indicate calibration? The estimand is read as "new id (install)", not as a new person or a new device, because what an id stands for is not documented. At zero ratings seen the gain of the full individual model over the population model is zero by construction, because P is defined as the prior predictive of H, so the informative range is one to eleven ratings seen. The actual values at zero ratings seen are reported in Results.

The frozen plan made these predictions before data. The full individual model H beats its prior predictive P on average (the primary number), and the per-id gain rises with ratings seen, with P's own per-position log score changing by less than one tenth of that rise. Updating an individual intercept helps, and updating an individual noise level helps on top. The dynamics contrast of H over a reference that freezes individual outcome weights and forgetting (H_wg) stays inside a small equivalence bound fixed before data. Learning an individual drift slope adds nothing beyond that bound. H is calibrated on held-out ratings. A hierarchical full-covariance prior (H_fix) beats an independent wide prior (N) when few ratings have been seen.

The lab carried a soft gate on overlap with Study one (the frozen pre-registration adopted by the factory); that check stays with the owner. This project predicts the next mood rating of new ids and does not model the link from a mood kernel to choice.

## Data

The data are the Great Brain Experiment risk and happiness task deposit (Rutledge and colleagues), the latest version of the Zenodo record, which is the same deposit as the Dryad dataset. The licence is the Creative Commons Zero public domain dedication [S1], so commercial use is allowed. The owner decided that this anonymised open data may be downloaded for research, with no re-identification and no linking to other data, and that it is not restricted to research only.

Each completed play has thirty choice trials and twelve happiness ratings [S2]. The unit is one id, read as one app install. Only the first play of each id is used. Only the exploration part of the deposit was read, and the held-back part was not touched. Inside the exploration part, ids were split by a fixed hash into training ids and held-out ids, and all reported gains are on the 10159 held-out ids. The rating scale was checked before analysis and runs from zero to one hundred.

Dataset caveats. The field tables in the deposit PDF and the original task script were not extracted, so the meaning of the first-play label, the play counter, the day counter, the slider start position and the placement of the first rating stay unverified assumptions taken from the README; the owner waived this check, and the tags carry forward. Ids without a play labelled as their first play were excluded from the primary set, about one in ten ids, for a reason that is unknown; an inclusive sensitivity set adds them back. Age is stored as a code with no documented mapping to years. The design version marks two task designs used in different periods, and the README says that early users could have survey answers overwritten after app updates, so survey fields may be measured differently across design families.

## Method

The plan fixed a ladder of linear-Gaussian models with closed-form predictives: the population model P (conditioned on design version and device type, so cohort offsets do not count as individual signal), an individual intercept model, the intercept model with an individual noise level, the same with an individual drift slope, a variant with a lag term, a model with one multiplier on the population outcome part, and the full model H with individual weights on certain reward, expected value and reward prediction error kernels, individual drift and individual forgetting. P uses none of the id's earlier ratings in the play. A pooled last-rating baseline with shared parameters is also scored; it is undefined before the first rating, so zero ratings seen is excluded from it by definition. Hyperparameters came from training ids only, with mixture weights over forgetting and noise grids fitted by EM. Each decision compares a pair of models with the same prior predictive, where one side stops updating exactly the component in question. Predictives were scored as censored normals on the rating bins. The number of ratings seen is tied to the position of the target rating in the play, so the plan asked for P's own per-position log score and a one-tenth criterion on its slope next to the rising gain. Both slopes are computed the same way: for each held-out id, an ordinary least-squares line over positions one to eleven with equal weight per position, with end ratings kept as censored-bin targets and no other weighting. Every held-out id has all eleven targets, so the mean of the per-id slopes equals the slope of the line through the per-position means. A linear slope summarises the trend only and cannot detect curvature.

Intervals are percentile id-bootstrap intervals at the ninety-five percent level, with a max-t simultaneous band over ratings seen. Effect claims use one-sample t tests on per-id averages, with a sign-flip permutation test as the planned fallback when the skewness or kurtosis check fails; the fallback was used for the slope, intercept, noise and prior-width tests, and its smallest possible p is one in ten thousand and one. For the primary gain the distribution check passed and the t test was used. Effect tests are corrected by Benjamini-Hochberg within one family, and group heterogeneity tests (Cochran Q) within a second family. Null claims are judged by frozen three-way equivalence rules on bands with a bound of two hundredths of a nat per rating. The dynamics rule also needs the real-minus-permuted contrast E to clear the bound; the drift rule has no such condition. The calibration rule needs both coverage intervals inside their bounds and the bootstrap upper bound of the PIT maximum deviation at most one hundredth.

Reproducibility. A second script, written blind from the plan, re-derived the numbers. In the latest comparison the primary gain and every key number that a moderate claim cites matched. The re-derivation as a whole did not pass: the mismatches come from the year-band age numbers that the second script mapped from codes without a named source, float checks given a tolerance of zero in the plan, synthetic generators that share no data seeds, an unstable robustness code, the donor swap, and a shift in the H_wg reference that most likely comes from the EM iteration cap, which is untested. Numbers added after the paper review were not re-derived and are labelled where they are cited.

Deviations from the plan, in words. The EM iteration cap was raised to ten times the plan's value after the first fit stopped at the cap, by a lab head process decision, and no EM fit converged at either cap; values at the plan-literal cap are reported for the dynamics contrast and some mixture quantities. The pipeline ran as one checkpointed script in one sandbox run instead of separate step runs, with the compute level projected from timings on a tenth of the synthetic ids; the current run used the plan's unscaled level. Age groups are reported as code groups, because the plan's year bands cannot be built from undocumented codes. Plan numbers that are undefined are written as not a number. The first-play rule was applied per id, which excludes ids without a labelled first play, and an inclusive set is reported as a sensitivity. The first rating was read as a rating before any trial, with a sensitivity check reading it as after the first trial. The permutation null was skipped in the drift synthetic scenarios. A donor fallback was added for single-id cells in the donor swap. Each robustness variant ran its own permutation null. Log mixture weights are floored at a tiny positive value as a numerical guard. Synthetic generator details, dummy reference levels and the noise grid of the lag model were fixed by the analyst where the plan was silent. Survey fields were added to the vocabulary only for the duplicate-profile count. A short format check on a few table rows ran before the dry run and its output was discarded. Several descriptive numbers were added after seeing results, and further numbers after the paper review, with no rule change. The field-definition check was waived by owner decision, so the field definitions stay unverified assumptions.

## Results

For new held-out ids, H gave a higher log score on the next rating than its own prior predictive P by 0.618 nats per rating averaged over the first to the eleventh rating seen (id-bootstrap interval 0.6045 to 0.6313, n = 10159 ids), which is exploratory evidence that individual updating raised predictive accuracy relative to a baseline without within-play information [C1]. The simultaneous band lower bound stayed above zero at every number of ratings seen (minimum 0.4118, largest upper bound 0.7754), so the frozen falsification test did not fire (statistic 0.4118, trigger 0, steps firing 0) [C1]. The per-id gain varied widely, with tenth, fiftieth and ninetieth percentiles of -0.05311, 0.4525 and 1.481, so at least one id in ten predicted worse under H than under P [C1].

The planned one-sample t test for this gain gave t = 90.7 with 10158 degrees of freedom after a passed distribution check (skewness 1.731, excess kurtosis 4.216), and the adjusted p value underflowed, so it is reported only as a bound below ten to the power of minus three hundred [C17]. The t statistic and degrees of freedom were added after the paper review, are not in the plan and were not re-derived [C17]. Of the held-out ids, 5756 share a coarse survey profile with a training id, a share of 0.5666 (added after the paper review, not in the plan and not re-derived), and this share is an upper bound on leakage, not an estimate, so the headline is a "new id" result with this bound attached and no drop-duplicates sensitivity was run [C17]. By the design, training ids set only the pooled hyperparameters, which H and P share because P is the prior predictive of H, and the individual updating of H uses only the held-out play itself [C17]. A duplicate person among the training ids could therefore raise H over P only indirectly, by pulling the shared prior over individual parameters toward that person so that H adapts to them faster, and with more training ids than the 10159 held-out ids the pull of any one person is small, so this path is unlikely to be large, an inference from the design that was not tested [C17].

H also beat the pooled last-rating baseline, which predicts the id's own last rating with parameters shared across ids, by 0.4053 nats per rating averaged over the first to the eleventh rating seen (interval 0.3947 to 0.4166, n = 10159 ids), which is exploratory evidence that H adds more than carrying the last rating forward [C2]. This is the plan's descriptive baseline comparison without a p value, and zero ratings seen is excluded by definition because the baseline is undefined there [C2]. The individual intercept model beat the same baseline by only 0.05991 (interval 0.05309 to 0.06682), it scored -0.02122 against the baseline after one rating, and its band crossed zero (minimum lower bound -0.02637) [C2].

Per number of ratings seen, the gain of H over the pooled last-rating baseline may rise from 0.1573 after one rating to 0.4225 after five and 0.5192 after eleven, in numbers added after the paper review that are not in the plan and were not re-derived, so this is a weak exploratory signal [C3]. In the same added numbers the band lower bound stayed above zero at every step (minimum 0.1358, steps at or below zero 0, largest half-width 0.03952, largest upper bound 0.5582), and the mean from the sixth to the eleventh rating seen was 0.4778 (interval 0.4641 to 0.4916, band lower bound over those steps 0.4089) [C3].

The gain of H over P rose with ratings seen, from 0.4365 after one rating to 0.6145 after five and 0.7401 after eleven, with a mean per-id slope of 0.02737 nats per rating seen (interval 0.02524 to 0.02959, n = 10159 ids, sign-flip test after a failed kurtosis check, adjusted p 9.999e-05 at the permutation floor), which suggests that the advantage grows as more ratings are seen [C4]. P's own mean log score was -4.215 at the first scored position and -4.208 at the last, so P scored slightly higher at the end, while the least-squares slope through P's per-position means was slightly negative at -0.00124 [C4]. The absolute value of that slope is below one tenth of the gain slope, so the point half of the registered criterion is met, and only this point half is supported at moderate strength [C4]. A negative fitted slope together with a higher last position means, by arithmetic, that P's curve is not a steady decline but bends between its ends, with the positions just after the first scoring higher on balance than the positions just before the last [C4]. P's means at positions two to ten exist in the pipeline but are not registered numbers, so the shape of P's curve cannot be shown in this report [C4]. Because the gain slope equals H's own linear slope minus P's linear slope, most of the linear rise in the gain comes from H's own trend and P's slightly negative linear trend adds a small share, and the criterion neither detects curvature in P nor separates information build-up from position effects that act on H alone [C4].

The interval half of the criterion rests on numbers added after the paper review that are not in the plan and were not re-derived: P's per-position slope (per-id mean -0.00124) had an interval of -0.002266 to -0.0002443, which excludes zero, and the largest absolute end of that interval lies just below one tenth of the gain-slope lower bound 0.02524, a narrow pass and a weak signal [C5]. Each id's slope is an equal-weight least-squares fit over positions one to eleven, and every held-out id has all eleven targets, so the per-id mean slope (-0.00124) equals the slope through the per-position means (-0.00124) [C5]. The ratio of P's slope to the gain slope was -0.04531 (interval -0.08153 to -0.008657), so P's negative linear trend may account for about one twentieth of the linear gain slope at the point estimate and up to about one twelfth at the interval end, a share of the linear slope only and not of the whole curve [C5]. The analyst's coded checks gave 1 for the point rule and 1 for a ratio-interval version that differs from the registered wording, which was checked by hand and is also met, and P's log score had intervals of -4.225 to -4.204 at the first position and -4.217 to -4.198 at the last, so the two endpoint intervals overlap and the small rise from first to last position is not resolved [C5].

Updating an individual intercept raised the log score against the intercept model's own prior by 0.3051 (interval 0.291 to 0.3181, sign-flip test, adjusted p 9.999e-05), and updating the individual noise level added 0.08193 against a reference that has the same prior predictive but keeps the noise level frozen at its prior (interval 0.07758 to 0.08628, band lower bound 0.001653, adjusted p 9.999e-05), which is exploratory evidence for an individual baseline or response style, two readings this design cannot separate [C6]. The intercept update gain did not rise with ratings seen (0.3204 after five, 0.3002 after eleven), and the noise model beat a different reference, the plain intercept model, by 0.1985 in total, a contrast that also includes the difference between the two models' prior predictives [C6].

The planned dynamics contrast is inconclusive (decision code 2, label code 0) [C7]. H beat the reference H_wg, which freezes individual outcome weights and forgetting, by 0.08862 (interval 0.08458 to 0.09273), and the band lower bound from the sixth to the eleventh rating seen was 0.08049, above the bound, with a largest half-width of 0.01932 [C7]. The contrast on ratings permuted within each id was also positive, 0.06295 overall and 0.08973 over the later steps, against the plan's expectation of zero or below, and E had a mean of 0.02662 with a band lower bound of -0.0009932, which did not clear the bound, so no "needs dynamics" reading follows [C7]. The synthetic codes were 0 without dynamics, 1 with an outcome-weight spread and 2 with a forgetting spread [C7]. In numbers added after seeing results and not re-derived, the permuted contrast was also positive in the synthetic scenario without dynamics (0.1174, E lower bound -0.16), the outcome-weight scenario cleared E (0.143) and the forgetting scenario did not (0.0144), so the E condition is strongly conservative and the real permuted share of the raw contrast (0.7712) is not a share of artefact [C7]. No EM fit converged: in numbers added after the paper review and not re-derived, 0 of 6 fits converged, each stopped after 4999 iterations under the raised cap of 5000 with a largest last change of 9.921e-05, and at the plan-literal cap the contrast was 0.08948 (not re-derived), a small cap sensitivity [C7]. The variant H_wgm and the mixture's mutual information are cap dependent and unconverged at both caps, with the H_wgm minus H_wg difference at 0.02805 under the raised cap and 0.01495 under the plan cap (not re-derived), so no claim rests on them [C7]. The mutual information of the forgetting and noise mixture was 1.034 (differs from the re-derivation) under the raised cap (a value that differs from the re-derivation) and 0.5939 under the plan cap, and it was 0.7114 in the forgetting scenario, where noise was drawn independently of forgetting, so it reflects the sparse unconverged mixture and is not an estimate of a coupling [C7]. Eight synthetic numbers differed from the re-derivation, and the plan's tolerance on synthetic numbers has no fixed data seeds behind it, while the synthetic decision codes that the rules rest on matched in both scripts [C7].

Opposite to the plan's predicted null, learning an individual drift slope raised prediction: the intercept, noise and drift model beat its frozen-drift reference by 0.08989 (interval 0.08681 to 0.093, n = 10159 ids), with 0.04365 after five ratings and 0.2352 after eleven and a band upper bound of 0.2551, and the frozen drift rule gives decision code 1 [C8]. This is exploratory evidence that the learned slope helps, and the gain may reflect individual drift, within-play autocorrelation or response style, which the planned test cannot separate [C8]. The synthetic drift codes were 0 without drift and 1 with drift, and the largest band half-width (0.01991) sits close to the bound [C8].

The quantity the drift code-one rule tests, the band lower bound from the sixth to the eleventh rating seen, was 0.05799 (upper bound 0.2551), which clears the bound by 0.03799, a weak exploratory signal [C9]. These numbers were added after the paper review, are not in the plan and were not re-derived, while the decision code 1 itself matched in both scripts [C9].

A synthetic scenario with first-order autoregressive residuals and no drift spread also gave drift code 1, and the frozen-drift reference's update gain fell from 0.4505 after five ratings to 0.3402 after eleven in the real data and from 0.6466 to 0.5578 in that scenario, so the drift gain (real value 0.2352 after eleven) is consistent with autocorrelation or response style as well as with drift, and a drift-of-mood reading is premature [C10]. These synthetic numbers were added after seeing results and were not re-derived, the scenario's lag-one correlation (0.288) overshoots the real one (0.1319), and no synthetic scenario reproduced the positive real permuted drift contrast (0.01187, against -0.07215 in the autoregressive scenario) [C10]. The lower bound of the real-minus-permuted drift contrast was 0.06898 in the real data and 0.1041 in the autoregressive scenario, so this bound does not tell the readings apart and is used as evidence neither for nor against drift [C10].

Calibration of H was only partly met (decision code 0): ninety percent coverage was 0.8919 (interval 0.8897 to 0.8942) and fifty percent coverage was 0.5213 (interval 0.5179 to 0.5249), both inside their bounds, but the upper bound of the PIT maximum deviation was 0.01232 (point value 0.01094), just above one hundredth, so this is not a calibration claim [C11]. H put too little predicted mass on the scale ends (0.02848 against 0.0689 observed), without end ratings the coverages were 0.9141 and 0.5427, so the interior is too wide and the near-nominal coverage may partly reflect offsetting errors, and the per-id coverage spread was 1.273 times the binomial value [C11].

With the independent prior N at its planned width of three times the between-id spread, the hierarchical full-covariance prior H_fix beat N over the first three ratings seen by 0.1779 (interval 0.1711 to 0.1853, sign-flip test, adjusted p 9.999e-05), and beat the plug-in variant N_map by 0.05666 [C12]. This suggests a benefit relative to a wide independent prior only, because the gain depends on the prior width: 0.005879 at matched width and 0.7448 at ten times the width [C12]. At matched width the benefit of full covariance looks near zero (0.005879 against N, -0.006707 against N_map), but these variants have no interval or equivalence test, so this part is only a weak descriptive signal and not a null claim [C12].

The gain of H over P may differ by design family: it was 0.7443 (interval 0.7198 to 0.767, n = 3565) on the early design versions against 0.5497 (interval 0.5349 to 0.5652, n = 6594) on the later versions, Cochran Q 181.4 with adjusted p 1.959e-40 [C13]. The dynamics contrast went in the same direction, 0.1188 (interval 0.1106 to 0.1269) against 0.07228 (interval 0.06822 to 0.07656), adjusted p 8.717e-22, but design family is tied to period, app version, cohort and survey coding, and the group counts were not re-derived under their own names, so this is a weak descriptive difference and not a cause [C13].

In numbers not re-derived under their own names, higher age codes went with a higher gain, from 0.5556 (interval 0.5361 to 0.5748, n = 4360) in the lowest code group to 0.7128 (interval 0.6419 to 0.787, n = 482) in the highest [C14]. The pooled heterogeneity test (adjusted p 3.065e-13) mixes design families and no within-design test was run, the order over codes is not strictly monotone, and whether a higher code means an older person is unverified, so this is a weak description and no age difference is claimed [C14].

Gain sizes depend on the likelihood: under a logit-normal likelihood the gain of H over P was 1.021 (interval 1.007 to 1.035) against 0.618 under the main likelihood, and the dynamics contrast was 0.3198 against 0.08862 [C15]. Removing end ratings as targets left the logit-normal gain at 0.9699 and the logit-normal dynamics contrast at 0.3372, numbers added after seeing results and not re-derived, so the end-target check did not support end ratings as the explanation, and gain sizes are not model-free [C15].

Across robustness checks the gain of H over P was 0.6198 (interval 0.6063 to 0.6331) on a second split, 0.6199 (interval 0.6062 to 0.6333) with family-specific population models and 0.5855 (interval 0.5731 to 0.598) without zero-variance ids, with no equivalence test between variants [C16]. In sensitivity sets that were not re-derived, the gain was 0.6228 (interval 0.6101 to 0.6356) with ids lacking a labelled first play included and 0.6039 (interval 0.5904 to 0.6171) with the first rating read as coming after the first trial [C16]. On the inclusive set the decision codes were 2 for the dynamics rule, 1 for the drift rule and 0 for the calibration rule, the same as on the primary set [C16]. A refit on the later design versions only gave 0.5512, a subset estimate rather than a robustness check of the pooled number [C16].

At zero ratings seen, every identity check between a model and its reference lay within 2.309e-14 of zero (pass code 1), inside the plan's code tolerance of one billionth, in numbers added after the paper review that are not in the plan and were not re-derived, and the frozen-drift and H over H_w contrasts at zero ratings seen were 0 and 0 [C18]. This is a code check, not a test of a scientific null [C18]. The raw offsets against P at zero ratings seen, which are not identities, were -0.008777 for the intercept model, 0.006384 with noise, 0.005799 with drift, 0.01278 with a lag term, 0.002057 for the multiplier model and -0.4087 for the independent prior N [C18].

## Limitations

This work is exploratory. It used only the exploration part of one deposit and one task, and no result here is a final test. The held-back part of the deposit was not read.

The headline gain is measured against P, which uses none of the id's earlier ratings in the play. The comparison with the pooled last-rating baseline is now reported and is positive, but its per-step values and band were added after the paper review and were not re-derived. A comparison with a population lag model is not in the frozen plan and is not reported, so it remains open whether H beats every simple population rule that uses recent ratings.

The number of ratings seen is tied to the position of the target rating in the play. P's linear trend over positions is slightly negative, and its interval excludes zero, so a small part of the linear rise in the gain may come from position. P is not getting steadily worse, though: its last position scored slightly higher than its first, so its curve bends between the ends. P's scores at the middle positions were computed but are not registered numbers, so the report cannot show the curve. A linear one-tenth criterion cannot detect such curvature. The interval half of the criterion passes only narrowly and on numbers that were not re-derived. The criterion also cannot catch position effects that act on H alone.

The card asks about a new device, but what an id stands for is not documented. A person with two installs may sit in both training and held-out ids. The duplicate-profile share is only an upper bound on this leakage, and no drop-duplicates sensitivity was run; whether to run one is a lab head decision. Training ids set only the pooled hyperparameters that H and P share, and individual updating uses only the held-out play. So a duplicate could raise the gain only by tilting the shared prior toward that person, and with many training ids that path is likely small. This is an inference from the design and was not tested. The field definitions behind the first-play label, the play and day counters, the slider start and the first rating were not checked against the deposit documentation, because the owner waived that check.

The gains are not model-free: they change markedly with the likelihood. No EM fit converged at the plan's cap or at the raised cap, so numbers that rest on fitted mixture weights carry cap sensitivity, and the mutual information and the H_wgm variant are not estimates. The blind re-derivation did not pass as a whole; the mismatches have named causes, and none of them sits under a moderate claim.

The strongest alternative for the individual gains is a stable personal style of slider use (level, spread, use of the scale ends, anchoring at the start position), together with within-play autocorrelation. The planned tests cannot separate this from individual mood level, drift or outcome dynamics. The synthetic autoregressive scenario used an arbitrary correlation that overshoots the real one.

Memorisation risk is medium for this deposit. The main published findings on these data (the happiness model with certain reward, expected value and prediction error terms, and mood drift) are known to the agents, so the dynamics and drift steps could be rebuilt from memory instead of found in the data. This bears least on the new-id gain curve, for which no published result is known.

Group differences by design family and by age code are descriptive. Design family is tied to period, app version, cohort and survey coding, and the age codes have no documented mapping to years. Calibration was only partly met, and the predictive puts too little mass on the scale ends.

## Discussion

At their strength, the results suggest that an individual model, which may be learning an individual baseline, response style or within-play autocorrelation rather than an individual mood state, predicts the next rating of a new id better than a population model that ignores the id's earlier ratings [C1]. It also beats a pooled rule that expects the last rating again [C2], while the individual intercept alone adds little over that rule [C2]. This bears on the card's "unblocks" question: for a new id, an estimator that carries only an individual intercept is close to the pooled last-rating rule, and the fuller individual model adds more, at least on this deposit and likelihood [C2]. The advantage over P grows with ratings seen, and on a linear fit most of that rise comes from H's own trend, with P's slightly negative linear trend adding a small share and P's curve bending rather than declining steadily [C4] [C5]. Whether the person core needs individual outcome weights and forgetting stays open, because the dynamics rule ended inconclusive and its E condition is strongly conservative: in synthetic data an outcome-weight spread cleared it but a forgetting spread did not [C7]. The drift result passed its rule but is consistent with drift, autocorrelation or response style alike [C8] [C10]. The hierarchical prior helps at small numbers of ratings only against a wide independent prior [C12]. This is only a loose parallel to earlier work on cognitive decision-model parameters, where hierarchical estimation did not beat independent estimation on predictive accuracy [S4]. The gaps by design family and age code are descriptive, and causal readings of them are premature [C13] [C14]. Speculation: if higher age codes mean older players, older players might use the slider in a steadier way that an individual model learns faster; no test here addresses this.

In plain words: the study took players of a smartphone gambling game who rated their happiness twelve times in one session, and asked whether a model that adapts to each new player predicts that player's next rating better than models that do not adapt. It does, on average, both against a population model that uses nothing from the current session and against a simple shared rule that expects the last rating again, and the advantage is larger for ratings later in the session. Read the main number as an average gain in predictive log score for a new install, under one likelihood and one deposit. It does not tell us whether the larger late advantage comes only from having seen more ratings, it does not rule out that the same person appears under two installs in both the fitting and the test data, it does not tell us that mood itself, rather than a habit of using the slider, is what the model learns, it does not say that the effect holds for new people outside this app, and it does not settle whether individual reactions to wins and losses matter.

Claim: [C1]
Hypothesis: on new held-out ids, H gives a higher mean log score than its prior predictive P, averaged over one to eleven ratings seen, with the band lower bound above zero at every number of ratings seen.
If correct: the mean gain and its interval stay above zero, and the band stays above zero at every step.
If wrong: the interval or the band lower bound reaches zero or below, which fires the frozen falsification test.
Route: holdout
Design: the locked held-back part of the same deposit, frozen plan, same rules and seeds, with the EM cap fixed in advance; comparison H over P, reported next to H over the pooled last-rating baseline; precondition a drop-duplicates sensitivity that removes held-out ids whose profile matches a training id, with its rule fixed before data; at least as many held-out ids as here (10159) or the plan's minimum; one-sample t test with sign-flip fallback, id bootstrap and max-t band.

Claim: [C2]
Hypothesis: on new held-out ids, H gives a higher mean log score than the pooled last-rating baseline, averaged over one to eleven ratings seen.
If correct: the mean gain and its interval stay above zero, and a max-t band fixed before data stays above zero at every step.
If wrong: the interval includes zero or lies below it.
Route: holdout
Design: held-back part, same split rule and scoring; comparison H over the pooled last-rating baseline with id-bootstrap interval and max-t band, both registered before data; a population lag model would have to be defined and frozen first if wanted; at least the plan's minimum of held-out ids.

Claim: [C4]
Hypothesis: the per-id gain of H over P rises with the number of ratings seen, and P's own per-position log-score slope stays below one tenth of the gain slope, at the point estimate and at the interval ends.
If correct: the slope interval lies above zero, and both halves of the one-tenth criterion are met on re-derived numbers.
If wrong: the slope interval includes zero, or the absolute P slope or its interval end reaches one tenth of the gain slope or its lower bound.
Route: holdout
Design: held-back part, same split rule and scoring; per-id slope of the gain on ratings seen from one to eleven, with P's per-position log score, slope and id-bootstrap interval computed in the frozen script and re-derived; at least the plan's minimum of held-out ids; t test with sign-flip fallback. This does not separate information build-up from position effects that act on H alone.

Claim: [C8]
Hypothesis: learning an individual drift slope raises prediction beyond the bound over the later ratings seen, and the gain persists across plays of the same id, which within-play autocorrelation alone would not produce.
If correct: the frozen drift rule again gives the same code, and individual slopes learned on a first play improve prediction on a later play of the same id.
If wrong: the band falls inside the bound, or the slopes learned on one play carry no predictive gain to a later play.
Route: holdout
Design: held-back ids with at least two plays; drift model over its frozen-drift reference within play, plus a cross-play comparison rule fixed before data; at least the plan's minimum of held-out ids; max-t band and id bootstrap. The cross-play part is a suggested follow-up card for the lab head, not part of the frozen plan.

<!-- the runner appends everything below -->

## Appendix: provenance (generated by the runner)

### Numbers

| Number | Value | Run | Script sha256 | Environment | Inputs sha256 | Tag |
|---|---|---|---|---|---|---|
| HHwg_design12_ci_high | 0.12688215081438176 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| HHwg_design12_ci_low | 0.11055988115993151 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| HHwg_design12_mean | 0.11882288240425695 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| HHwg_design35_ci_high | 0.0765634109916557 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| HHwg_design35_ci_low | 0.06821578120981087 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| HHwg_design35_mean | 0.07228373539734446 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| cap500_HHwgm_minus_HHwg_mean | 0.014950157043770618 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| cap500_h2_HHwg_mean | 0.08947886558634309 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| cap500_pi_gs_mi | 0.5938900077303225 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| chk_dup_profile_heldout_in_train | 5756.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| chk_em_cap | 5000.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| chk_h1_exkurt | 4.216213885762719 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| chk_h1_skew | 1.7309860244073705 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| cov50_H | 0.5213379985503226 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| cov50_H_ci_high | 0.5248995516738405 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| cov50_H_ci_low | 0.5179276772051652 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| cov50_H_noends | 0.5427476328157852 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| cov90_H | 0.8918916500371368 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| cov90_H_ci_high | 0.8941737733670995 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| cov90_H_ci_low | 0.8897166865027875 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| cov90_H_noends | 0.9140988139421131 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| cov90_H_perid_sd_binom_ratio | 1.2729554555106388 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| desc_h2_HHwgm_minus_HHwg_mean | 0.028052159753009925 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| end_mass_obs | 0.06890441972635102 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| end_mass_pred_H | 0.028476916593630577 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| falsification_n_k | 0.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| falsification_stat | 0.41180460703387234 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| falsification_trigger | 0.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_H0P_k0 | -0.008777462724191429 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_H0R1_band_min_low | -0.026374519857902966 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_H0R1_ci_high | 0.06681589113939015 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_H0R1_ci_low | 0.0530889777444617 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_H0R1_k1 | -0.02121745624716048 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_H0R1_mean | 0.059914886122291976 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_H0sH0_mean | 0.19853596584751237 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_H0sP_k0 | 0.006384301154388149 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_H0sdP_k0 | 0.005799018202321867 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_H0sdaP_k0 | 0.012776166882056468 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_age_code1to2_ci_high | 0.5747524101756706 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_age_code1to2_ci_low | 0.5360946246548746 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_age_code1to2_mean | 0.5555925803286567 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_age_code6to7_ci_high | 0.7870038135378666 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_age_code6to7_ci_low | 0.6419370385916757 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_age_code6to7_mean | 0.7127567605989844 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_band_max_high | 0.7754486250262926 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_band_min_low | 0.41180460703387234 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_design12_ci_high | 0.7669941451895215 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_design12_ci_low | 0.7198158997664215 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_design12_mean | 0.7443125801305132 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_design35_ci_high | 0.5652015348965113 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_design35_ci_low | 0.5349190846030479 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_design35_mean | 0.5497398140720778 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_k1 | 0.43651016030776735 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_k11 | 0.740090450875671 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_k5 | 0.6144950905637377 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_perid_q10 | -0.05310799880357702 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_perid_q50 | 0.452542447832449 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HP_perid_q90 | 1.4808374881054123 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HR1_ci_high | 0.41656162602208324 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HR1_ci_low | 0.3947017049820028 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HR1_mean | 0.4053083236910604 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_HgP_k0 | 0.002056745904406462 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| gain_NP_k0 | -0.40870186402855146 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h1_gain_HP_ci_high | 0.631295624462874 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h1_gain_HP_ci_low | 0.6044567137961676 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h1_gain_HP_mean | 0.6180193603855262 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h1b_p_adj | 9.999000099990002e-05 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h1b_slope_HP | 0.027370485237279064 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h1b_slope_ci_high | 0.029589627713659104 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h1b_slope_ci_low | 0.02523502101647694 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h2_E_band_min_low_k6to11 | -0.0009931558015979398 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h2_E_k6to11_mean | 0.026622586045010277 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h2_HHw_k0 | 0.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h2_HHwg_band_halfwidth_max | 0.0193150451875946 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h2_HHwg_band_min_low_k6to11 | 0.08048893707686147 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h2_HHwg_ci_high | 0.09272606682277575 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h2_HHwg_ci_low | 0.08457803833713035 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h2_HHwg_mean | 0.08861526990661142 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h2_HHwgperm_k6to11_mean | 0.08973227796995323 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h2_HHwgperm_mean | 0.06295079040317846 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h2_decision_code | 2.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h2_label_code | 0.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h3_p_adj | 9.999000099990002e-05 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h4_gain_H0sH0m_band_min_low | 0.0016526403942782155 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h4_gain_H0sH0m_ci_high | 0.08627967109835377 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h4_gain_H0sH0m_ci_low | 0.07758211702296428 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h4_gain_H0sH0m_mean | 0.0819341046282027 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h4_p_adj | 9.999000099990002e-05 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h5_H0sdH0sdw_band_halfwidth_max | 0.019908338736798238 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h5_H0sdH0sdw_band_max_high | 0.25506631607542213 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h5_H0sdH0sdw_band_max_high_k6to11 | 0.25506631607542213 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h5_H0sdH0sdw_band_min_low_k6to11 | 0.05799028092240069 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h5_H0sdH0sdw_ci_high | 0.09299515274834351 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h5_H0sdH0sdw_ci_low | 0.08681388480786162 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h5_H0sdH0sdw_k0 | 0.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h5_H0sdH0sdw_k11 | 0.2351579773386239 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h5_H0sdH0sdw_k5 | 0.04365411520812925 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h5_H0sdH0sdw_mean | 0.0898898198162378 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h5_decision_code | 1.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h6_decision_code | 0.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h7_gain_HfixN_ci_high | 0.18530919078113467 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h7_gain_HfixN_ci_low | 0.17106428405534177 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h7_gain_HfixN_k1to3_mean | 0.1778740204367269 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h7_gain_HfixNmap_k1to3_mean | 0.05665841010441158 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| h7_p_adj | 9.999000099990002e-05 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| het_Q_HP_design | 181.35776233140948 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| het_p_HHwg_design_adj | 8.716617429197021e-22 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| het_p_HP_age_adj | 3.064757214626488e-13 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| het_p_HP_design_adj | 1.9591230812899293e-40 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| n_heldout_age_code1to2 | 4360.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| n_heldout_age_code6to7 | 482.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| n_heldout_design12 | 3565.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| n_heldout_design35 | 6594.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| n_ids_heldout | 10159.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| p_logscore_k1 | -4.214685419715847 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| p_logscore_k11 | -4.2077521955315795 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| p_logscore_slope | -0.0012402820998145242 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| pi_gs_mi | 1.0339323028280467 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | differs from the re-derivation |
| pit_maxdev_H | 0.01094327466017593 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| pit_maxdev_H_ci_high | 0.012321363054702952 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_h2_perm_share_k6to11 | 0.7711949021608021 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_h5_E_band_min_low_k6to11 | 0.06898317433830474 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_h5_perm_mean | 0.011869584488689994 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_rb4_HHwg_noends_mean | 0.3371622281206704 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_rb4_gain_HP_noends_mean | 0.969881546207945 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_real_lag1r | 0.1318815078507427 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_sim_E_band_min_low_k6to11_S0 | -0.15998406684263528 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_sim_E_band_min_low_k6to11_S1 | 0.14303469812281966 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_sim_E_band_min_low_k6to11_S1g | 0.01439785665830872 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_sim_HHwgperm_k6to11_mean_S0 | 0.11736256489026575 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_sim_h5_E_band_min_low_k6to11_S0ar | 0.10411408973615603 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_sim_h5_code_S0ar | 1.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_sim_h5perm_mean_S0ar | -0.07215217090683662 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_sim_lag1r_S0ar | 0.28799219337989834 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_sim_upd_H0sdw_k11_S0ar | 0.5577963094285788 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| posthoc_sim_upd_H0sdw_k5_S0ar | 0.6465846647147552 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb1_sd10_h7_HfixN_mean | 0.7447684965501713 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb1_sd1_h7_HfixN_mean | 0.005879306097358995 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb1_sd1_h7_HfixNmap_mean | -0.006706983302883716 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb4_HHwg_mean | 0.31980696725524554 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb4_gain_HP_ci_high | 1.0349048318818295 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb4_gain_HP_ci_low | 1.0065398529304312 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb4_gain_HP_mean | 1.0208565914886394 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb6_gain_HP_ci_high | 0.5979977539068745 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb6_gain_HP_ci_low | 0.5730711929276586 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb6_gain_HP_mean | 0.5854765285128432 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb7_gain_HP_mean | 0.5512041933934626 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb8_gain_HP_ci_high | 0.6330740431687852 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb8_gain_HP_ci_low | 0.6063396066200594 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb8_gain_HP_mean | 0.6198428795397859 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb9_gain_HP_ci_high | 0.6333231129634306 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb9_gain_HP_ci_low | 0.6062088037138218 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rb9_gain_HP_mean | 0.619918760624533 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_dup_profile_heldout_share | 0.5665911999212521 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_em_dlast_max | 9.920599404722452e-05 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_em_iter_max | 4999.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_em_n_converged | 0.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_em_n_fits | 6.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_gain_HR1_band_halfwidth_max | 0.03952316407648174 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_gain_HR1_band_max_high | 0.558225112524556 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_gain_HR1_band_min_low | 0.13578267601359048 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_gain_HR1_band_min_low_k6to11 | 0.4089376278999778 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_gain_HR1_k1 | 0.15726327380573366 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_gain_HR1_k11 | 0.519197325219698 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_gain_HR1_k5 | 0.42247745561443956 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_gain_HR1_k6to11_ci_high | 0.49162700132514947 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_gain_HR1_k6to11_ci_low | 0.46408258667816066 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_gain_HR1_k6to11_mean | 0.47776944632737745 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_gain_HR1_n_k_band_low_le0 | 0.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_h1_ttest_df | 10158.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_h1_ttest_t | 90.69884119405063 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_h5_band_min_low_k6to11_minus_delta | 0.037990280922400685 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_k0_identity_maxabs | 2.3092638912203256e-14 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_k0_identity_pass_1e9 | 1.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_p_gain_slope_ratio | -0.04531458207849643 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_p_gain_slope_ratio_ci_high | -0.008657054365134633 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_p_gain_slope_ratio_ci_low | -0.08152742369034806 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_p_logscore_k11_ci_high | -4.197661931304956 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_p_logscore_k11_ci_low | -4.2169928671187815 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_p_logscore_k1_ci_high | -4.203852248940921 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_p_logscore_k1_ci_low | -4.224779748196577 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_p_logscore_slope_ci_high | -0.0002442588994557866 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_p_logscore_slope_ci_low | -0.002265871451394824 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_p_logscore_slope_perid_mean | -0.001240282099812957 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_p_slope_tenth_rule_ci | 1.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| rev_p_slope_tenth_rule_point | 1.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sens_incl_gain_HP_ci_high | 0.6355718237642297 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sens_incl_gain_HP_ci_low | 0.6100676581487489 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sens_incl_gain_HP_mean | 0.6227806199367563 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sens_incl_h2_decision_code | 2.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sens_incl_h5_decision_code | 1.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sens_incl_h6_decision_code | 0.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sens_r1after_gain_HP_ci_high | 0.6171432511494296 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sens_r1after_gain_HP_ci_low | 0.5903616475238702 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sens_r1after_gain_HP_mean | 0.6038666281806936 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sim_h2_decision_code_S0 | 0.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sim_h2_decision_code_S1 | 1.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sim_h2_decision_code_S1g | 2.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sim_h5_decision_code_S0d | 0.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sim_h5_decision_code_S1d | 1.0 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| sim_pi_gs_mi_S1g | 0.7113894519759247 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| upd_H0_ci_high | 0.3181019666213527 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| upd_H0_ci_low | 0.29096311514731416 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| upd_H0_k11 | 0.3002085727617028 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| upd_H0_k5 | 0.3204266686291357 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| upd_H0_mean | 0.3050633723954264 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| upd_H0sdw_k11 | 0.34017699419326225 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |
| upd_H0sdw_k5 | 0.4504648405230543 | r20261112155102-ed03d0 | 709d3c751ac9322c | 9fa7c9357c55ba7a | b0ecc86843b4379c | none |

### Carried tags (D-037: labelled where cited, a tagged primary number supports no claim)

- HHwg_age18to29_ci_high (run r20261112155102-ed03d0): differs from the re-derivation
- HHwg_age18to29_ci_low (run r20261112155102-ed03d0): differs from the re-derivation
- HHwg_age18to29_mean (run r20261112155102-ed03d0): differs from the re-derivation
- HHwg_age30to39_ci_high (run r20261112155102-ed03d0): differs from the re-derivation
- HHwg_age30to39_ci_low (run r20261112155102-ed03d0): differs from the re-derivation
- HHwg_age30to39_mean (run r20261112155102-ed03d0): differs from the re-derivation
- HHwg_age40to49_ci_high (run r20261112155102-ed03d0): differs from the re-derivation
- HHwg_age40to49_ci_low (run r20261112155102-ed03d0): differs from the re-derivation
- HHwg_age40to49_mean (run r20261112155102-ed03d0): differs from the re-derivation
- HHwg_age50to59_ci_high (run r20261112155102-ed03d0): differs from the re-derivation
- HHwg_age50to59_ci_low (run r20261112155102-ed03d0): differs from the re-derivation
- HHwg_age50to59_mean (run r20261112155102-ed03d0): differs from the re-derivation
- HHwg_age60plus_ci_high (run r20261112155102-ed03d0): differs from the re-derivation
- HHwg_age60plus_ci_low (run r20261112155102-ed03d0): differs from the re-derivation
- HHwg_age60plus_mean (run r20261112155102-ed03d0): differs from the re-derivation
- compute_level (run r20261112155102-ed03d0): not re-derived
- falsification_k_first (run r20261112155102-ed03d0): not re-derived
- gain_HP_age18to29_ci_high (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_age18to29_ci_low (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_age18to29_mean (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_age30to39_ci_high (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_age30to39_ci_low (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_age30to39_mean (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_age40to49_ci_high (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_age40to49_ci_low (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_age40to49_mean (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_age50to59_ci_high (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_age50to59_ci_low (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_age50to59_mean (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_age60plus_ci_high (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_age60plus_ci_low (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_age60plus_mean (run r20261112155102-ed03d0): differs from the re-derivation
- gain_HP_k0 (run r20261112155102-ed03d0): differs from the re-derivation
- gamma_HwHwg_k0 (run r20261112155102-ed03d0): differs from the re-derivation
- gamma_HwHwg_k11 (run r20261112155102-ed03d0): differs from the re-derivation
- h0sdw_prior_maxabs (run r20261112155102-ed03d0): differs from the re-derivation
- h2_Dm_k0 (run r20261112155102-ed03d0): differs from the re-derivation
- h2_HHwg_k0 (run r20261112155102-ed03d0): differs from the re-derivation
- h2_HHwg_k11 (run r20261112155102-ed03d0): differs from the re-derivation
- h2_HHwgm_band_max_high (run r20261112155102-ed03d0): differs from the re-derivation
- h2_HHwgm_ci_high (run r20261112155102-ed03d0): differs from the re-derivation
- h2_HHwgm_ci_low (run r20261112155102-ed03d0): differs from the re-derivation
- h2_HHwgm_k0 (run r20261112155102-ed03d0): differs from the re-derivation
- h2_HHwgm_k11 (run r20261112155102-ed03d0): differs from the re-derivation
- h2_HHwgm_k5 (run r20261112155102-ed03d0): differs from the re-derivation
- h2_HHwgm_mean (run r20261112155102-ed03d0): differs from the re-derivation
- hw_prior_maxabs (run r20261112155102-ed03d0): differs from the re-derivation
- hwg_prior_maxabs (run r20261112155102-ed03d0): differs from the re-derivation
- hwgm_prior_maxabs (run r20261112155102-ed03d0): differs from the re-derivation
- null_gain_HP_mean (run r20261112155102-ed03d0): differs from the re-derivation
- null_swap_sd (run r20261112155102-ed03d0): differs from the re-derivation
- pi_gs_mi (run r20261112155102-ed03d0): differs from the re-derivation
- rb4_h2_decision_code (run r20261112155102-ed03d0): differs from the re-derivation
- rb6_HHwg_band_max_high (run r20261112155102-ed03d0): differs from the re-derivation
- rb7_HHwg_band_max_high (run r20261112155102-ed03d0): differs from the re-derivation
- rb9_HHwg_band_max_high (run r20261112155102-ed03d0): differs from the re-derivation
- sim_D_raw_mean_S0 (run r20261112155102-ed03d0): differs from the re-derivation
- sim_D_raw_mean_S1 (run r20261112155102-ed03d0): differs from the re-derivation
- sim_HHw_mean_S1 (run r20261112155102-ed03d0): differs from the re-derivation
- sim_HHw_mean_S1g (run r20261112155102-ed03d0): differs from the re-derivation
- sim_HHwg_mean_S1 (run r20261112155102-ed03d0): differs from the re-derivation
- sim_HHwg_mean_S1g (run r20261112155102-ed03d0): differs from the re-derivation
- sim_HwHwg_mean_S1g (run r20261112155102-ed03d0): differs from the re-derivation
- sim_h5_decision_code_S1d_half (run r20261112155102-ed03d0): differs from the re-derivation
- upd_k0_maxabs (run r20261112155102-ed03d0): differs from the re-derivation

Re-derivation attempts:

- re-derivation record 1378 of run r20261104171943-44220c: 190 differ, 179 not re-derived (an earlier result, not the main one)
- re-derivation record 1522 of run r20261105143114-038286: 323 differ, 2 not re-derived (an earlier result, not the main one)
- re-derivation record 1571 of run r20261106082048-96473b: 58 differ, 2 not re-derived (an earlier result, not the main one)
- re-derivation record 1665 of run r20261106082048-96473b: 65 differ, 2 not re-derived (an earlier result, not the main one)
- re-derivation record 1804 of run r20261110133928-301f52: 63 differ, 2 not re-derived (carried from the result before send back 1934)
- re-derivation record 2088 of run r20261112155102-ed03d0: 63 differ, 2 not re-derived

### Claims

| Claim | Strength | Rule | Numbers | Not re-derived | Tagged numbers |
|---|---|---|---|---|---|
| C1 | moderate | min(proposed, moderate): exploratory, every cited number is a matched key number | r20261112155102-ed03d0:h1_gain_HP_mean, r20261112155102-ed03d0:h1_gain_HP_ci_low, r20261112155102-ed03d0:h1_gain_HP_ci_high, r20261112155102-ed03d0:gain_HP_band_min_low, r20261112155102-ed03d0:gain_HP_band_max_high, r20261112155102-ed03d0:falsification_stat, r20261112155102-ed03d0:falsification_trigger, r20261112155102-ed03d0:falsification_n_k, r20261112155102-ed03d0:gain_HP_perid_q10, r20261112155102-ed03d0:gain_HP_perid_q50, r20261112155102-ed03d0:gain_HP_perid_q90, r20261112155102-ed03d0:n_ids_heldout | none | none |
| C2 | moderate | min(proposed, moderate): exploratory, every cited number is a matched key number | r20261112155102-ed03d0:gain_HR1_mean, r20261112155102-ed03d0:gain_HR1_ci_low, r20261112155102-ed03d0:gain_HR1_ci_high, r20261112155102-ed03d0:gain_H0R1_mean, r20261112155102-ed03d0:gain_H0R1_ci_low, r20261112155102-ed03d0:gain_H0R1_ci_high, r20261112155102-ed03d0:gain_H0R1_k1, r20261112155102-ed03d0:gain_H0R1_band_min_low, r20261112155102-ed03d0:n_ids_heldout | none | none |
| C4 | moderate | min(proposed, moderate): exploratory, every cited number is a matched key number | r20261112155102-ed03d0:h1b_slope_HP, r20261112155102-ed03d0:h1b_slope_ci_low, r20261112155102-ed03d0:h1b_slope_ci_high, r20261112155102-ed03d0:h1b_p_adj, r20261112155102-ed03d0:gain_HP_k1, r20261112155102-ed03d0:gain_HP_k5, r20261112155102-ed03d0:gain_HP_k11, r20261112155102-ed03d0:p_logscore_slope, r20261112155102-ed03d0:p_logscore_k1, r20261112155102-ed03d0:p_logscore_k11, r20261112155102-ed03d0:n_ids_heldout | none | none |
| C7 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261112155102-ed03d0:h2_HHwg_mean, r20261112155102-ed03d0:h2_HHwg_ci_low, r20261112155102-ed03d0:h2_HHwg_ci_high, r20261112155102-ed03d0:h2_HHwg_band_min_low_k6to11, r20261112155102-ed03d0:h2_HHwg_band_halfwidth_max, r20261112155102-ed03d0:h2_E_band_min_low_k6to11, r20261112155102-ed03d0:h2_E_k6to11_mean, r20261112155102-ed03d0:h2_HHwgperm_mean, r20261112155102-ed03d0:h2_HHwgperm_k6to11_mean, r20261112155102-ed03d0:h2_decision_code, r20261112155102-ed03d0:h2_label_code, r20261112155102-ed03d0:sim_h2_decision_code_S0, r20261112155102-ed03d0:sim_h2_decision_code_S1, r20261112155102-ed03d0:sim_h2_decision_code_S1g, r20261112155102-ed03d0:posthoc_h2_perm_share_k6to11, r20261112155102-ed03d0:posthoc_sim_HHwgperm_k6to11_mean_S0, r20261112155102-ed03d0:posthoc_sim_E_band_min_low_k6to11_S0, r20261112155102-ed03d0:posthoc_sim_E_band_min_low_k6to11_S1, r20261112155102-ed03d0:posthoc_sim_E_band_min_low_k6to11_S1g, r20261112155102-ed03d0:cap500_h2_HHwg_mean, r20261112155102-ed03d0:rev_em_n_converged, r20261112155102-ed03d0:rev_em_n_fits, r20261112155102-ed03d0:rev_em_iter_max, r20261112155102-ed03d0:rev_em_dlast_max, r20261112155102-ed03d0:chk_em_cap, r20261112155102-ed03d0:desc_h2_HHwgm_minus_HHwg_mean, r20261112155102-ed03d0:cap500_HHwgm_minus_HHwg_mean, r20261112155102-ed03d0:pi_gs_mi, r20261112155102-ed03d0:cap500_pi_gs_mi, r20261112155102-ed03d0:sim_pi_gs_mi_S1g | posthoc_h2_perm_share_k6to11, posthoc_sim_HHwgperm_k6to11_mean_S0, posthoc_sim_E_band_min_low_k6to11_S0, posthoc_sim_E_band_min_low_k6to11_S1, posthoc_sim_E_band_min_low_k6to11_S1g, cap500_h2_HHwg_mean, rev_em_n_converged, rev_em_n_fits, rev_em_iter_max, rev_em_dlast_max, chk_em_cap, desc_h2_HHwgm_minus_HHwg_mean, cap500_HHwgm_minus_HHwg_mean, pi_gs_mi, cap500_pi_gs_mi, sim_pi_gs_mi_S1g | pi_gs_mi (differs from the re-derivation) |
| C8 | moderate | min(proposed, moderate): exploratory, every cited number is a matched key number | r20261112155102-ed03d0:h5_H0sdH0sdw_mean, r20261112155102-ed03d0:h5_H0sdH0sdw_ci_low, r20261112155102-ed03d0:h5_H0sdH0sdw_ci_high, r20261112155102-ed03d0:h5_H0sdH0sdw_k5, r20261112155102-ed03d0:h5_H0sdH0sdw_k11, r20261112155102-ed03d0:h5_H0sdH0sdw_band_max_high, r20261112155102-ed03d0:h5_H0sdH0sdw_band_halfwidth_max, r20261112155102-ed03d0:h5_decision_code, r20261112155102-ed03d0:sim_h5_decision_code_S0d, r20261112155102-ed03d0:sim_h5_decision_code_S1d, r20261112155102-ed03d0:n_ids_heldout | none | none |
| C11 | weak | min(proposed, moderate): exploratory, every cited number is a matched key number | r20261112155102-ed03d0:cov90_H, r20261112155102-ed03d0:cov90_H_ci_low, r20261112155102-ed03d0:cov90_H_ci_high, r20261112155102-ed03d0:cov50_H, r20261112155102-ed03d0:cov50_H_ci_low, r20261112155102-ed03d0:cov50_H_ci_high, r20261112155102-ed03d0:pit_maxdev_H, r20261112155102-ed03d0:pit_maxdev_H_ci_high, r20261112155102-ed03d0:h6_decision_code, r20261112155102-ed03d0:end_mass_obs, r20261112155102-ed03d0:end_mass_pred_H, r20261112155102-ed03d0:cov90_H_noends, r20261112155102-ed03d0:cov50_H_noends, r20261112155102-ed03d0:cov90_H_perid_sd_binom_ratio | none | none |
| C17 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261112155102-ed03d0:h1_gain_HP_mean, r20261112155102-ed03d0:rev_h1_ttest_t, r20261112155102-ed03d0:rev_h1_ttest_df, r20261112155102-ed03d0:h1_p_adj, r20261112155102-ed03d0:chk_h1_skew, r20261112155102-ed03d0:chk_h1_exkurt, r20261112155102-ed03d0:rev_dup_profile_heldout_share, r20261112155102-ed03d0:chk_dup_profile_heldout_in_train, r20261112155102-ed03d0:n_ids_heldout | rev_h1_ttest_t, rev_h1_ttest_df, chk_h1_skew, chk_h1_exkurt, rev_dup_profile_heldout_share, chk_dup_profile_heldout_in_train | none |
| C3 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261112155102-ed03d0:gain_HR1_mean, r20261112155102-ed03d0:rev_gain_HR1_k1, r20261112155102-ed03d0:rev_gain_HR1_k5, r20261112155102-ed03d0:rev_gain_HR1_k11, r20261112155102-ed03d0:rev_gain_HR1_band_min_low, r20261112155102-ed03d0:rev_gain_HR1_band_max_high, r20261112155102-ed03d0:rev_gain_HR1_band_halfwidth_max, r20261112155102-ed03d0:rev_gain_HR1_band_min_low_k6to11, r20261112155102-ed03d0:rev_gain_HR1_k6to11_mean, r20261112155102-ed03d0:rev_gain_HR1_k6to11_ci_low, r20261112155102-ed03d0:rev_gain_HR1_k6to11_ci_high, r20261112155102-ed03d0:rev_gain_HR1_n_k_band_low_le0 | rev_gain_HR1_k1, rev_gain_HR1_k5, rev_gain_HR1_k11, rev_gain_HR1_band_min_low, rev_gain_HR1_band_max_high, rev_gain_HR1_band_halfwidth_max, rev_gain_HR1_band_min_low_k6to11, rev_gain_HR1_k6to11_mean, rev_gain_HR1_k6to11_ci_low, rev_gain_HR1_k6to11_ci_high, rev_gain_HR1_n_k_band_low_le0 | none |
| C5 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261112155102-ed03d0:p_logscore_slope, r20261112155102-ed03d0:h1b_slope_ci_low, r20261112155102-ed03d0:rev_p_logscore_slope_ci_low, r20261112155102-ed03d0:rev_p_logscore_slope_ci_high, r20261112155102-ed03d0:rev_p_logscore_slope_perid_mean, r20261112155102-ed03d0:rev_p_gain_slope_ratio, r20261112155102-ed03d0:rev_p_gain_slope_ratio_ci_low, r20261112155102-ed03d0:rev_p_gain_slope_ratio_ci_high, r20261112155102-ed03d0:rev_p_slope_tenth_rule_point, r20261112155102-ed03d0:rev_p_slope_tenth_rule_ci, r20261112155102-ed03d0:rev_p_logscore_k1_ci_low, r20261112155102-ed03d0:rev_p_logscore_k1_ci_high, r20261112155102-ed03d0:rev_p_logscore_k11_ci_low, r20261112155102-ed03d0:rev_p_logscore_k11_ci_high | rev_p_logscore_slope_ci_low, rev_p_logscore_slope_ci_high, rev_p_logscore_slope_perid_mean, rev_p_gain_slope_ratio, rev_p_gain_slope_ratio_ci_low, rev_p_gain_slope_ratio_ci_high, rev_p_slope_tenth_rule_point, rev_p_slope_tenth_rule_ci, rev_p_logscore_k1_ci_low, rev_p_logscore_k1_ci_high, rev_p_logscore_k11_ci_low, rev_p_logscore_k11_ci_high | none |
| C6 | moderate | min(proposed, moderate): exploratory, every cited number is a matched key number | r20261112155102-ed03d0:upd_H0_mean, r20261112155102-ed03d0:upd_H0_ci_low, r20261112155102-ed03d0:upd_H0_ci_high, r20261112155102-ed03d0:upd_H0_k5, r20261112155102-ed03d0:upd_H0_k11, r20261112155102-ed03d0:h3_p_adj, r20261112155102-ed03d0:h4_gain_H0sH0m_mean, r20261112155102-ed03d0:h4_gain_H0sH0m_ci_low, r20261112155102-ed03d0:h4_gain_H0sH0m_ci_high, r20261112155102-ed03d0:h4_gain_H0sH0m_band_min_low, r20261112155102-ed03d0:h4_p_adj, r20261112155102-ed03d0:gain_H0sH0_mean | none | none |
| C9 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261112155102-ed03d0:h5_H0sdH0sdw_mean, r20261112155102-ed03d0:h5_decision_code, r20261112155102-ed03d0:h5_H0sdH0sdw_band_min_low_k6to11, r20261112155102-ed03d0:h5_H0sdH0sdw_band_max_high_k6to11, r20261112155102-ed03d0:rev_h5_band_min_low_k6to11_minus_delta | h5_H0sdH0sdw_band_min_low_k6to11, h5_H0sdH0sdw_band_max_high_k6to11, rev_h5_band_min_low_k6to11_minus_delta | none |
| C10 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261112155102-ed03d0:h5_H0sdH0sdw_k11, r20261112155102-ed03d0:upd_H0sdw_k5, r20261112155102-ed03d0:upd_H0sdw_k11, r20261112155102-ed03d0:posthoc_sim_h5_code_S0ar, r20261112155102-ed03d0:posthoc_sim_h5_E_band_min_low_k6to11_S0ar, r20261112155102-ed03d0:posthoc_h5_E_band_min_low_k6to11, r20261112155102-ed03d0:posthoc_h5_perm_mean, r20261112155102-ed03d0:posthoc_sim_h5perm_mean_S0ar, r20261112155102-ed03d0:posthoc_sim_lag1r_S0ar, r20261112155102-ed03d0:posthoc_real_lag1r, r20261112155102-ed03d0:posthoc_sim_upd_H0sdw_k5_S0ar, r20261112155102-ed03d0:posthoc_sim_upd_H0sdw_k11_S0ar | posthoc_sim_h5_code_S0ar, posthoc_sim_h5_E_band_min_low_k6to11_S0ar, posthoc_h5_E_band_min_low_k6to11, posthoc_h5_perm_mean, posthoc_sim_h5perm_mean_S0ar, posthoc_sim_lag1r_S0ar, posthoc_real_lag1r, posthoc_sim_upd_H0sdw_k5_S0ar, posthoc_sim_upd_H0sdw_k11_S0ar | none |
| C12 | moderate | min(proposed, moderate): exploratory, every cited number is a matched key number | r20261112155102-ed03d0:h7_gain_HfixN_k1to3_mean, r20261112155102-ed03d0:h7_gain_HfixN_ci_low, r20261112155102-ed03d0:h7_gain_HfixN_ci_high, r20261112155102-ed03d0:h7_p_adj, r20261112155102-ed03d0:rb1_sd1_h7_HfixN_mean, r20261112155102-ed03d0:rb1_sd10_h7_HfixN_mean, r20261112155102-ed03d0:rb1_sd1_h7_HfixNmap_mean, r20261112155102-ed03d0:h7_gain_HfixNmap_k1to3_mean | none | none |
| C13 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261112155102-ed03d0:gain_HP_design12_mean, r20261112155102-ed03d0:gain_HP_design12_ci_low, r20261112155102-ed03d0:gain_HP_design12_ci_high, r20261112155102-ed03d0:gain_HP_design35_mean, r20261112155102-ed03d0:gain_HP_design35_ci_low, r20261112155102-ed03d0:gain_HP_design35_ci_high, r20261112155102-ed03d0:het_Q_HP_design, r20261112155102-ed03d0:het_p_HP_design_adj, r20261112155102-ed03d0:HHwg_design12_mean, r20261112155102-ed03d0:HHwg_design12_ci_low, r20261112155102-ed03d0:HHwg_design12_ci_high, r20261112155102-ed03d0:HHwg_design35_mean, r20261112155102-ed03d0:HHwg_design35_ci_low, r20261112155102-ed03d0:HHwg_design35_ci_high, r20261112155102-ed03d0:het_p_HHwg_design_adj, r20261112155102-ed03d0:n_heldout_design12, r20261112155102-ed03d0:n_heldout_design35 | n_heldout_design12, n_heldout_design35 | none |
| C14 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261112155102-ed03d0:gain_HP_age_code1to2_mean, r20261112155102-ed03d0:gain_HP_age_code1to2_ci_low, r20261112155102-ed03d0:gain_HP_age_code1to2_ci_high, r20261112155102-ed03d0:gain_HP_age_code6to7_mean, r20261112155102-ed03d0:gain_HP_age_code6to7_ci_low, r20261112155102-ed03d0:gain_HP_age_code6to7_ci_high, r20261112155102-ed03d0:het_p_HP_age_adj, r20261112155102-ed03d0:n_heldout_age_code1to2, r20261112155102-ed03d0:n_heldout_age_code6to7 | gain_HP_age_code1to2_mean, gain_HP_age_code1to2_ci_low, gain_HP_age_code1to2_ci_high, gain_HP_age_code6to7_mean, gain_HP_age_code6to7_ci_low, gain_HP_age_code6to7_ci_high, n_heldout_age_code1to2, n_heldout_age_code6to7 | none |
| C15 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261112155102-ed03d0:rb4_gain_HP_mean, r20261112155102-ed03d0:rb4_gain_HP_ci_low, r20261112155102-ed03d0:rb4_gain_HP_ci_high, r20261112155102-ed03d0:rb4_HHwg_mean, r20261112155102-ed03d0:h1_gain_HP_mean, r20261112155102-ed03d0:h2_HHwg_mean, r20261112155102-ed03d0:posthoc_rb4_gain_HP_noends_mean, r20261112155102-ed03d0:posthoc_rb4_HHwg_noends_mean | posthoc_rb4_gain_HP_noends_mean, posthoc_rb4_HHwg_noends_mean | none |
| C16 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261112155102-ed03d0:rb8_gain_HP_mean, r20261112155102-ed03d0:rb8_gain_HP_ci_low, r20261112155102-ed03d0:rb8_gain_HP_ci_high, r20261112155102-ed03d0:rb9_gain_HP_mean, r20261112155102-ed03d0:rb9_gain_HP_ci_low, r20261112155102-ed03d0:rb9_gain_HP_ci_high, r20261112155102-ed03d0:rb6_gain_HP_mean, r20261112155102-ed03d0:rb6_gain_HP_ci_low, r20261112155102-ed03d0:rb6_gain_HP_ci_high, r20261112155102-ed03d0:rb7_gain_HP_mean, r20261112155102-ed03d0:sens_incl_gain_HP_mean, r20261112155102-ed03d0:sens_incl_gain_HP_ci_low, r20261112155102-ed03d0:sens_incl_gain_HP_ci_high, r20261112155102-ed03d0:sens_r1after_gain_HP_mean, r20261112155102-ed03d0:sens_r1after_gain_HP_ci_low, r20261112155102-ed03d0:sens_r1after_gain_HP_ci_high, r20261112155102-ed03d0:sens_incl_h2_decision_code, r20261112155102-ed03d0:sens_incl_h5_decision_code, r20261112155102-ed03d0:sens_incl_h6_decision_code | sens_incl_gain_HP_mean, sens_incl_gain_HP_ci_low, sens_incl_gain_HP_ci_high, sens_r1after_gain_HP_mean, sens_r1after_gain_HP_ci_low, sens_r1after_gain_HP_ci_high, sens_incl_h2_decision_code, sens_incl_h5_decision_code, sens_incl_h6_decision_code | none |
| C18 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261112155102-ed03d0:gain_H0P_k0, r20261112155102-ed03d0:gain_H0sP_k0, r20261112155102-ed03d0:gain_H0sdP_k0, r20261112155102-ed03d0:gain_H0sdaP_k0, r20261112155102-ed03d0:gain_HgP_k0, r20261112155102-ed03d0:gain_NP_k0, r20261112155102-ed03d0:h5_H0sdH0sdw_k0, r20261112155102-ed03d0:h2_HHw_k0, r20261112155102-ed03d0:rev_k0_identity_maxabs, r20261112155102-ed03d0:rev_k0_identity_pass_1e9 | rev_k0_identity_maxabs, rev_k0_identity_pass_1e9 | none |

### Sources (verified: fetched, with a quote)

- [S1] Row 2: licence is CC0 1.0 (commercial use allowed for copyright). https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.prr4xgxkk. Quote: "license: "https://spdx.org/licenses/CC0-1.0.html""
- [S2] Row 10: 12 happiness ratings per play, 30 choice trials. https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4920952/fullTextXML. Quote: "Participants completed 30 choice trials and rated their happiness 12 times, typically in 3–5 min."
- [S4] Row 16: Scheibehenne & Pachur 2015, hierarchical did not outperform independent on posterior predictive accuracy. https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.3758/s13423-014-0684-4&resultType=core&format=json. Quote: "With respect to test-retest correlations and posterior predictive accuracy, however, ... the hierarchical approach did not outperform the independent approach."

### Deviations from the plan

- Section 12: 'Steps as separate script runs ... Step 0a writes compute_level to analysis/results/step0_dryrun.json ... every later step reads it from there'; 'If a real step still exceeds 1800 s at that level, the level goes up by one': The factory asks for one script, and the sandbox can write only /out and /ckpt. So the steps are checkpointed units of one resumable script. compute_level is fixed inside the script from the full-size S0 level-0 timings, using the plan's projection rules and the 0.8 cap. The timings are stored in /ckpt, so the level stays the same on resume. Step 4 time is projected as 10 times the timed S0 bootstrap summary. The rule 'raise the level if a real step exceeds 1800 s' cannot be applied, because a unit that overruns is killed. Units are sized well below that.
- Section 10: age bands 'age18to29 ... age60plus from age': The column facts show age is a category code from 1 to 7, not years. The PDF that defines the codes has not been extracted. The script uses 1,2 -> 18to29; 3 -> 30to39; 4 -> 40to49; 5 -> 50to59; 6,7 -> 60plus [unverified, assumed GBE bands 18-24, 25-29, 30-39, 40-49, 50-59, 60-69, 70+]. If age turns out to be in years, the script uses the year cut-offs as planned. Both readings are written to /out/data_checks.json.
- Values the plan defines as NaN: merged group slots, a Cochran Q that is not run, falsification_k_first 'NaN if none': factoryplot.results accepts only finite values. These cases are written as the sentinel -999. Each group slot also gets an n_heldout_`<slot>` count, so the sentinel can be read correctly.
- Section 7 and default 17: the permutation null 'runs in step 0b for S0d, S1d and S1d_half too': No reported number depends on it, because H5 does not use E. It was skipped to save sandbox time. The S0d, S1d and S1d_half runs fit H (needed for gamma_star and the sigma grid) and score H0s, H0sd and H0sd_w only.
- Section 11 synthetic data details not fixed by the plan: These choices were made from the plan and the README only, before any result:
- Synthetic ratings are clipped to [0, 1] and rounded to 0.001, so the r rule gives r = 0.001.
- Trial lists are the design 3-5 lists. Rating gaps are a random order of eight 3-trial and three 2-trial gaps.
- There are no covariates, so synthetic P has none.
- Draws come from numpy seed [22028, scenario index]. The S1g gammas come from seed 22028, as planned.
- Section 2 item 3: 'No other exclusion': These cases cannot be computed under the plan's definitions, so they are excluded and counted:
- Ids with no play where timesPlayed == 1, counted as chk_n_ids_no_first_play.
- First plays with a missing safe, win or lose amount (or a missing outcome on a gamble trial), counted as chk_n_ids_nan_amounts.
- Section 2 item 7: 'Rating 1: all kernels 0'; the rating-to-trial index left to stage 5: Fixed rule without results:
- Rating 1 is the pre-trial rating with 0 trials completed (README line 12 and plan item 7), whatever row it sits on.
- Rating j >= 2 follows all trial rows at or above its row. A trial row is a row with a finite choseRisky.
- Diagnostics are reported: chk_rating1_on_trial_row_share, chk_rating_nontrial_row_share, chk_tj12_eq30_share, and the index counts in data_checks.json.
- Section 2 item 10: covariate dummies, reference level not stated: designVersion: the reference is 3, or the smallest level present in that fit's training ids (needed for the design12-only fits of rb9 and tb reverse). deviceType: the reference is the most common class. Levels that a fit's training ids do not have get the reference.
- Vocabulary: no entries for isFemale, education, nativeLanguage, lifeSatisfaction: The stage 5 duplicate-profile leakage count needs the survey fields. Four column entries were added, marked 'used only inside the duplicate-profile count (no linking); not a predictor'. Two figure-axis labels were also added.
- Section 3: Ha 'runs the joint 380-component EM with its own R' (sigma grid not stated): Ha uses H's sigma grid S (the grid defined once in section 3).
- Section 7 donor swap: 'donor from other held-out ids in the same design family by deviceType cell': If a cell has only one id, the donor is drawn from the same design family. The count is n_swap_fallback_donors.
- Section 14 rbX_h2_decision_code 'applies the section 6 rule': Code 1 needs the E band, so each robustness item (rb4, rb6, rb7, rb8, rb9) runs its own within-id permutation null (seed 22027, the level's repeats). H_wgm is not run in rbX, as default 17 says.
- Section 12: "compute_level is the smallest level L in 0 to 4 at which every step's projected time is at most 1440 s (0.8 x 1800 s)" with "Steps as separate script runs": The runner runs the whole script as one sandbox run of FACTORY_SANDBOX_S, and a deliberate stop counts as a failed run (input.error, fix round 1). So the plan's projection rules are applied to the total projected time of all steps in that one run (time already used, plus a data reserve of 10% of the budget, plus all units of steps 0b to 5), against the same 0.8 x FACTORY_SANDBOX_S cap. This depends only on run time and the runner's constraint, never on any outcome. Under the per-step reading the script picked level 0 and could not finish.
- Section 12: "Step 0a runs every step of the pipeline (1 to 5) on the full-size synthetic data (17,000 / 11,300 ids, S0) ... at level 0, and records the wall time of each": A full-size level-0 timing pass alone would use about a third of the single run's budget. Step 0a therefore times each unit type once at level 0 on synthetic S0 data with the full-size structure but 1/10 of the ids, and scales the times by 10 (the cost is linear in ids, and a small n overstates per-id time, so the projection errs on the safe side). It also times one permutation repeat and scales it by the number of repeats, which is the plan's own linear rule.
- Section 12: "Step 0a writes compute_level to analysis/results/step0_dryrun.json": The sandbox can write only to /out and /ckpt, so the file is written to /out/step0_dryrun.json. compute_level is also in results.json as before.
- Section 12: "If a real step still exceeds 1800 s at that level, the level goes up by one, step 0b and all steps of the main analysis rerun at the new level": This cannot happen inside one run. Instead, the script stops with a clear message before starting a unit once less than 10% of FACTORY_SANDBOX_S is left. The lab head or owner would then decide on a rerun at a higher level.
- Section 10: 'its numbers are NaN' (merged slots); section 9: 'fewer than 2 groups left, test not run (NaN)'; falsification_k_first 'NaN if none': factoryplot.results accepts only finite values and fails if any plan key is missing, so a plan key cannot be NaN or left out. Each such plan key carries the placeholder -999 in results.json and is listed with its reason in /out/undefined_numbers.json (count in chk_n_undefined_plan_numbers). Undefined non-plan check keys (for example tb_rev_*) are left out of results.json and listed in the same file. The lab head asked for NaN or omission, which the harness does not allow.
- Section 10: 'age18to29, age30to39, age40to49, age50to59, age60plus from age': The column facts show age stored as a code 1-7, and no read document maps the codes to years (critic r20261104175417-13f706, lab head r20261104175614-d9fb83). While age is coded, the plan's year-band keys are undefined (-999 with a reason). The same partition is reported under code-based check names (age_code1to2, age_code3, age_code4, age_code5, age_code6to7). The family C age Cochran Q (het_p_*_age_adj) runs on these code groups. If age turns out to be in years, the plan's bands are used as written.
- Section 3: EM 'stop at a total log-likelihood change below 1e-6 or 500 iterations': The first attempt's H EM stopped at the 500 cap (chk_em_iter_H 499). As the lab head directed, the cap is raised to 5,000 under the same 1e-6 stopping rule, for every EM so that main, synthetic and robustness fits stay alike. The estimand does not change. Iterations, the last change and a convergence flag are reported for H, H0s, H0sd, H0sda, Hg and Ha. A converged EM gives the same result as before, so the cap is raised unconditionally and the script does not branch on convergence.
- Section 12: steps 0a, 0b and 1-5 as separate sandbox runs, compute_level read from analysis/results/step0_dryrun.json: Carried unchanged from fix round 1: the whole pipeline runs in one sandbox run. Step 0a projects the total time and fixes compute_level, and writes it to /out/step0_dryrun.json. The projection counts now include the added descriptive units (S1gs and the rating-1 sensitivity).
- No plan item (additions): sens_r1after_*, sim S1gs numbers, h2/h5 raw codes, chk_nofirst_*, chk_pilot: These are descriptive check numbers that the carried stage 5 conditions and the lab head asked for. No plan number, rule or decision depends on them. S1gs uses arbitrary synthetic values: log sigma correlated 0.8 with gamma, with the median and log-SD of section 11.
- Plan section 12 / compute_level: 'Scale-down level fixed by step 0a from full-size synthetic S0 timing' (and lab head r20261104175614-d9fb83: 'The compute_level logic stays as it is'): The level definitions and the cap are unchanged. Only the unit-count model of the projection is fixed: the earlier version counted the real-data units at full synthetic size (17,000/11,300 ids), although the mount has 200 ids. That alone made every level exceed the cap and stop the run (the library time limit, not an outcome). The real-data units now scale with the mounted id count (id column only, read before step 0), floored at the measured 1/10-subsample time. The synthetic units stay at full size. Nothing depends on an outcome value.
- Carried from fix round 1: the one-run step 0 adaptation (the whole script must fit one FACTORY_SANDBOX_S run) and the -999 sentinel for undefined plan keys: Unchanged in this fix. Listed again so the critic sees they still stand: factoryplot.results needs finite values and every plan key, so undefined plan keys still carry -999, each with its reason in /out/undefined_numbers.json.
- Section 2 item 2: 'First play per id: the play with timesPlayed == 1. If timesPlayed is not a per-play counter, the first play element in data, but only after stage 5 has confirmed the play order.': The plan does not say whether this test applies per id or to the whole table. Set by critic r20261106080436-f603ec and lab head r20261106080925-86f30f from the plan text, not from results: it applies per id, with the literal timesPlayed == 1 as primary. Two cases the plan does not cover are counted in chk_firstrule_*: several plays with timesPlayed == 1 (earliest taken), and a timesPlayed list not aligned with the plays (first element for that id). The PDF and .m are not extracted, so the timesPlayed definition stays [unverified].
- Section 3: 'stop at a total log-likelihood change below 1e-6 or 500 iterations.': The cap is 5,000, as set in fix round 2 after lab head r20261104175614-d9fb83; it depends on no outcome. plan.md is frozen and outside this role's write scope, so the dated note the lab head asked for 'only if plan.md is in its write scope' was not written. This entry records the process fact. chk_em_cap and the chk_em_* numbers report it.
- Section 12: steps as separate sandbox runs, each projected against 1440 s, step 0a run at full synthetic size, and compute_level written to analysis/results/step0_dryrun.json.: The runner gives one sandbox run for the script and only /out and /ckpt are writable. So step 0a times each unit type on 1/10 of the full-size S0 ids and scales up, and the total projected time must fit 0.8 x FACTORY_SANDBOX_S. Real-data units scale with the mounted id count. The file goes to /out/step0_dryrun.json. Depends only on run time and id counts, never on outcomes.
- Section 10 and section 16: age slots age18to29, age30to39, age40to49, age50to59, age60plus from age, and family C age tests on those bands.: The column facts show age is a code 1 to 7, and no document maps codes to years. The year-band plan keys carry -999 and are listed in /out/undefined_numbers.json. The same partition is reported as age_code1to2, age_code3, age_code4, age_code5, age_code6to7, and family C uses these. Lab head: no year mapping until a document gives one.
- Sections 9, 10 and 16: numbers defined as NaN (falsification_k_first when no k fires, merged group slots, Cochran Q not run).: factoryplot.results accepts only finite values and fails on a missing plan key. These plan keys carry the placeholder -999 and are listed with their reason in /out/undefined_numbers.json. -999 is not a number and must not be read as one.
- Section 7: 'Both nulls run first', and section 11: step 0 'before real data'.: Before step 0 the script now runs the preparation on the first 200 table rows as a format check and discards the output, so a parser or first-play error stops the run in minutes. It logs the rule counts and rating scale of those 200 rows (structure only). No model is fitted on real data before step 0, and step 0 uses no real data.
- Section 14 and section 19: the listed robustness and descriptive numbers.: Added after seeing results at the request of critic r20261106080436-f603ec and lab head r20261106080925-86f30f, all descriptive with no rule change: every posthoc_ number (H5 on permuted ratings, synthetic S0ar with rho 0.5, E band and HHwg_perm for rbX and S0, S1, S1g, rb4 without end ratings, per-design location and age CIs) and the sens_incl_ set. rho 0.5 is an arbitrary synthetic value. They never replace primary numbers.
- plan.md:57: "stop at a total log-likelihood change below 1e-6 or 500 iterations": main.py uses a cap of 5,000 (EM_MAXIT, chk_em_cap), set in fix round 2 by lab head r20261104175614-d9fb83. The stop rule at 1e-6 is unchanged. All six EM fits reach the cap without converging. plan.md is frozen and outside this role's write scope, so the dated note the lab head asked for was not written.
- plan.md:88, 94 and 366: mixture weights proportional to "pi(g, s) L_gs,k", with zero-weight components dropped: Newly logged in this reply; the code has not changed. main.py:871 and main.py:494 floor log pi at 1e-300 as a numerical guard, so a cell with pi exactly 0 or below 1e-300 gets weight 1e-300 instead of its own value. The guard follows from numerics and was not chosen from an outcome. Its effect is unmeasured. It could matter mainly for the descriptive H_wgm. See the handoff for when the critic should treat it as a bug.
- plan.md:208: "age18to29, age30to39, age40to49, age50to59, age60plus from age": age is stored as a code 1 to 7 with no documented map to years. The plan's year-band keys carry the -999 placeholder (listed in undefined_numbers.json), and the groups are reported as age_code1to2, age_code3, age_code4, age_code5, age_code6to7. Family C uses the code groups. No year mapping is used until a document gives one.
- plan.md:186 and plan.md:210: falsification_k_first and merged slots are NaN when undefined: factoryplot.results accepts only finite values and needs every plan key. An undefined plan key is written as -999 and listed with its reason in undefined_numbers.json (31 keys in this run: 30 age keys and falsification_k_first).
- plan.md:29: "If timesPlayed is not a per-play counter, the first play element in data": Applied per id, not as one global switch, as the critic and lab head required. The primary set uses timesPlayed == 1. An id with no such play is excluded from the primary set. If the list cannot be aligned with the plays, that id uses the fallback (0 ids). One id has several plays with timesPlayed == 1 and takes the earliest, which the plan does not cover. The inclusive set is a named sensitivity (sens_incl_*). The definition of timesPlayed stays [unverified].
- plan.md:226 and plan.md:234: step 0a and every step as separate sandbox runs at 1440 s, with compute_level written to analysis/results/step0_dryrun.json: The whole pipeline runs in one sandbox run. Step 0a times units on 1/10 of the ids, projects total time, and caps it at 0.8 x FACTORY_SANDBOX_S, read from the environment. compute_level is written to /out/step0_dryrun.json because only /out is writable. The level depends only on run time and id counts. This run is at level 0, so no model or draw count changed.
- plan.md:218: synthetic dry run "trial sequences from the README trial lists" with no r stated for synthetic data: The plan leaves the generator details open. main.py uses design 3-5 lists, gaps of eight 3s and three 2s, rounding to 3 decimals, and r from the r rule on the synthetic values (0.001). Another implementation can make other valid choices, so the synthetic numbers are not reproducible within the plan's 0.002 tolerance without sharing the generator.
- plan.md section 11 scenario list and section 16 key numbers: Added numbers, none of which enter a rule: S1gs (carried condition, descriptive), S0ar with rho 0.5 (an arbitrary value chosen by the analyst without a data source), rating-1 sensitivity (sens_r1after_*), and every posthoc_ number. The posthoc_ numbers were added after seeing results at the request of critic r20261106080436-f603ec and lab head r20261106080925-86f30f, and are listed in /out/posthoc_numbers.json.
- plan.md:57: "stop at a total log-likelihood change below 1e-6 or 500 iterations": The primary fits still use a cap of 5,000 (EM_MAXIT). This comes from the lab head's process decision on non-convergence (r20261104175614-d9fb83) and is carried unchanged, per the current brief. New in this round: the cap500_* numbers report the plan's literal cap from the same EM loop. plan.md is outside this role's write scope, so it has no dated note.
- plan.md:127: "`*_noends` use only targets k = 1 to 11 with rating_scaled strictly between 0 and 1; per-id averages over those targets; ids without such targets left out": Earlier main.py runs pooled ratings for cov90_H_noends, cov50_H_noends and pit_maxdev_H_noends, which was an unlogged deviation found by critic r20261106095655-3a0213. This run follows the plan, so this deviation is closed and these three values will differ from the previous run. The pooled values stay as extra pooled_* numbers.
- Plan numbers gain_HP_age18to29_* to HHwg_age60plus_*, meaning "age 18-29" and the other year bands: Carried from fix round 2. The age column is a code from 1 to 7 with no documented map to years, so the year-band names carry the placeholder -999 and are listed in /out/undefined_numbers.json. The same partition is reported under age_code* names, and the family C age tests use those groups.
- falsification_k_first: "(NaN if none)"; plan section 9: merged slots and Cochran Q tests not run are NaN: Carried from fix round 2. factoryplot.results accepts only finite values and fails on a missing plan key, so a plan key that is undefined carries -999 and is listed with its reason in /out/undefined_numbers.json. That value is not a number and must not be read as one.
- compute_level: "Scale-down level fixed by step 0a from full-size synthetic S0 timing": Carried from fix round 1. The whole pipeline must fit one sandbox run, so step 0a times each unit type on 1/10 of the full-size S0 ids, scales up, and applies the plan's level rules to the total projected time against 0.8 x FACTORY_SANDBOX_S. It depends on run time and id counts, never on outcomes. This round only adds the new passes to the projected counts.
- plan.md:57 EM cap of 500 iterations: Carried from earlier rounds and unchanged in this run. main.py uses EM_MAXIT 5,000 under the plan's 1e-6 stopping rule, following a process decision on non-convergence (lab head r20261104175614-d9fb83), not an outcome. The 500-cap values are reported as cap500_*.
- Plan year-band age groups (gain_HP_age18to29_* ... HHwg_age60plus_*, het tests on age bands): Carried. In the data, age is a code from 1 to 7 with no documented map to years. The plan's year-band numbers are not estimable. They are now written as NaN (D-046) instead of -999. The same partition is reported under code-based names, and the family C age test uses those code groups.
- Field definitions of timesPlayed, dayNumber, id unit and slider start, to be checked at stage 5 (carried condition): Waived by owner decision record 180 (2026-11-10). The definitions stay [unverified] assumptions from the README .md. No extraction, and no code change follows from this.
- plan.md:57 'stop at a total log-likelihood change below 1e-6 or 500 iterations': Carried over unchanged from earlier rounds. EM_MAXIT is still 5,000 (lab head r20261104175614-d9fb83, a process decision about non-convergence, not about any outcome). The 500-cap values are still reported as cap500_*. Nothing in this run changes it.
- plan.md section 10 'age18to29 ... age60plus from age': Carried over unchanged. Age is a code from 1 to 7 and no documented map to years exists, so the plan's year-band numbers are written as NaN (not estimable). The same partition is reported under the age_code* names.

### Attempts

- analysis_script runs failed: 1
- analysis_script runs passed: 10
- converge runs passed: 2
- critic runs passed: 26
- critic_rederive runs failed: 1
- critic_rederive runs passed: 6
- interpret runs passed: 3
- run_rederive runs failed: 2
- run_rederive runs passed: 6
- run_script runs failed: 4
- run_script runs passed: 6
- fix rounds: 34
- re-derivations (passed of all): 0 of 6

### Limitations found by the factory

- Exploratory work on the exploration part of the data only. No claim here is confirmatory.
- C1: The gain is over a baseline without within-play information; see C2 for the gain over the last-rating baseline.
- C1: Size depends on the likelihood (1.021 under logit-normal, C15), so it is not model-free.
- C1: Under waiver 180/182 these stay [unverified]: the id unit, the first-play label and the rating-1 convention.
- C1: Up to 56.7% of held-out ids share a profile with a training id (C17); this is an upper bound on leakage, and no drop-duplicates sensitivity was run.
- C1: All 6 EM fits hit the 5,000 cap without converging; plan.md:57 says 500 (deviation). The 500-cap run is the plan-literal comparison.
- C1: At least 10% of ids had a negative per-id gain (q10 -0.053).
- C1: Exploration part only, one deposit, one task.
- C2: R1 is undefined at k = 0, so k = 0 is excluded by definition (its column is set to 0 by convention).
- C2: R1 is not in the H1 test family; this is the plan's descriptive baseline comparison, with no p value.
- C2: Same ids, code and confounders as C1 (design family, response style, [unverified] id unit, unconverged EM).
- C2: A population lag model, as opposed to pooled carry-forward, is not in the frozen plan.
- C3: The rev_gain_HR1_* numbers were added after the paper review and were not re-derived; only the mean and its CI are matched.
- C3: k = 0 is excluded by definition (R1 undefined).
- C3: Descriptive; no rule uses these numbers.
- C3 cites numbers that were not re-derived: rev_gain_HR1_k1, rev_gain_HR1_k5, rev_gain_HR1_k11, rev_gain_HR1_band_min_low, rev_gain_HR1_band_max_high, rev_gain_HR1_band_halfwidth_max, rev_gain_HR1_band_min_low_k6to11, rev_gain_HR1_k6to11_mean, rev_gain_HR1_k6to11_ci_low, rev_gain_HR1_k6to11_ci_high, rev_gain_HR1_n_k_band_low_le0
- C4: The interval part of the registered criterion (|P slope CI end| below one tenth of the gain-slope lower bound) rests on rev_p_logscore_slope_ci_low, which was not re-derived; it is in C5 and passes by only 0.00026.
- C4: P's slope is negative with a CI excluding 0 (C5), so the position effect is not absent: up to about 8% of the rising gain may come from P getting worse.
- C4: The kurtosis check failed (8.29 vs 7), so the sign-flip fallback was used; h1b_p_adj 9.999e-5 is at the resolution floor 1/10,001.
- C4: k = 0 is 0 by construction; the informative range is k = 1 to 11.
- C4: The criterion does not separate information build-up from position effects acting on the individual model alone.
- C5: The rev_p_* numbers were not re-derived. The point ratio is supported by the matched p_logscore_slope and h1b_slope_HP (-0.045 in both scripts).
- C5: rev_p_slope_tenth_rule_ci codes the analyst's ratio-CI operationalisation, not the registered wording; the registered wording (report.md:100) is checked by hand here and is also met.
- C5: Margin on the registered interval check is 0.00026.
- C5 cites numbers that were not re-derived: rev_p_logscore_slope_ci_low, rev_p_logscore_slope_ci_high, rev_p_logscore_slope_perid_mean, rev_p_gain_slope_ratio, rev_p_gain_slope_ratio_ci_low, rev_p_gain_slope_ratio_ci_high, rev_p_slope_tenth_rule_point, rev_p_slope_tenth_rule_ci, rev_p_logscore_k1_ci_low, rev_p_logscore_k1_ci_high, rev_p_logscore_k11_ci_low, rev_p_logscore_k11_ci_high
- C6: Label: 'individual baseline or response style'. Mood level and slider-use style are not separable.
- C6: The H3 and H4 kurtosis checks failed, so the sign-flip fallback was used; p values are at the 1/10,001 floor.
- C6: U_H0 does not rise with k (0.320 at k5, 0.300 at k11).
- C6: The slider start rule is undocumented [unverified].
- C7: The plan.md:180 expectation failed in real data and under S0, which has no dynamics (permuted k6-11 gain 0.117, E low -0.160). E is strongly conservative: S1g does not clear it (0.014). The permutation share 0.771 is not an artefact share.
- C7: EM: 0 of 6 fits converged at cap 5,000 (max last change 9.9e-5 vs tolerance 1e-6); plan says 500 (deviation). HHwg is 0.0895 at cap 500 vs 0.0886 at cap 5,000: cap sensitivity, at most 0.0021 at k11.
- C7: H_wgm and pi_gs_mi are cap dependent and unconverged at both caps (HHwgm minus HHwg 0.028 vs 0.015; MI 1.034 vs 0.594, and 0.711 in S1g with independent sigma). They are listed only to state this; no claim rests on them, and pi_gs_mi is a tagged mismatch.
- C7: The 8 mismatched sim_* keys are removed from this claim. The rule-bearing sim codes match.
- C7: posthoc_*, cap500_* and rev_em_* numbers were not re-derived.
- C7: The rb4 code is not reproduced and is unstable, so it is not used.
- C7 cites numbers that were not re-derived: posthoc_h2_perm_share_k6to11, posthoc_sim_HHwgperm_k6to11_mean_S0, posthoc_sim_E_band_min_low_k6to11_S0, posthoc_sim_E_band_min_low_k6to11_S1, posthoc_sim_E_band_min_low_k6to11_S1g, cap500_h2_HHwg_mean, rev_em_n_converged, rev_em_n_fits, rev_em_iter_max, rev_em_dlast_max, chk_em_cap, desc_h2_HHwgm_minus_HHwg_mean, cap500_HHwgm_minus_HHwg_mean, pi_gs_mi, cap500_pi_gs_mi, sim_pi_gs_mi_S1g
- C8: Result is opposite to the plan's prediction.
- C8: The planned test has no E condition (plan.md:168) and cannot separate individual drift from within-play autocorrelation or response style (C10).
- C8: The band half-width maximum (0.0199) is close to 0.02.
- C8: The id unit and slider start stay [unverified].
- C9: The k6-11 band numbers were added after the paper review and were not re-derived; the decision code itself matched.
- C9: Wording stays 'individual drift or within-play autocorrelation or response style'.
- C9 cites numbers that were not re-derived: h5_H0sdH0sdw_band_min_low_k6to11, h5_H0sdH0sdw_band_max_high_k6to11, rev_h5_band_min_low_k6to11_minus_delta
- C10: Post hoc numbers were added after seeing results and were not re-derived.
- C10: rho 0.5 is arbitrary and overshoots the real lag-1 r (0.288 vs 0.132).
- C10: No synthetic scenario reproduces the positive real permuted H5 mean (+0.012).
- C10: The E band and the S0ar size are not used as evidence for or against drift.
- C10 cites numbers that were not re-derived: posthoc_sim_h5_code_S0ar, posthoc_sim_h5_E_band_min_low_k6to11_S0ar, posthoc_h5_E_band_min_low_k6to11, posthoc_h5_perm_mean, posthoc_sim_h5perm_mean_S0ar, posthoc_sim_lag1r_S0ar, posthoc_real_lag1r, posthoc_sim_upd_H0sdw_k5_S0ar, posthoc_sim_upd_H0sdw_k11_S0ar
- C11: The PIT equivalence was missed, so this is not a calibration claim.
- C11: Near-nominal coverage partly reflects offsetting errors.
- C11: Per-id coverage SD is 1.27 times binomial.
- C12: The kurtosis check failed (21.2), so the sign-flip fallback was used.
- C12: There is no CI or equivalence test for the rb1 variants, so 'near 0' is not a null claim.
- C13: Design family is confounded with period, app version, cohort, location coding and possible survey overwrites (README line 20); none is separable here.
- C13: A descriptive group difference, not a cause.
- C13: HHwg group values are cap sensitive (about 0.001 between scripts).
- C13: The group counts were not re-derived under their own names.
- C13 cites numbers that were not re-derived: n_heldout_design12, n_heldout_design35
- C14: The year-band numbers are not estimable in main.py (age coded 1 to 7, mapping undocumented); the re-derivation's year-band values are not quoted.
- C14: The pooled Q mixes design families.
- C14: Age may be measured differently in design 1-2 (survey overwrites).
- C14: The code-based numbers were not re-derived under their own names.
- C14 cites numbers that were not re-derived: gain_HP_age_code1to2_mean, gain_HP_age_code1to2_ci_low, gain_HP_age_code1to2_ci_high, gain_HP_age_code6to7_mean, gain_HP_age_code6to7_ci_low, gain_HP_age_code6to7_ci_high, n_heldout_age_code1to2, n_heldout_age_code6to7
- C15: The no-ends check removes end ratings as targets only.
- C15: No absolute rb4 log score is reported, so the likelihoods cannot be ranked.
- C15: The rb4 H2 code is not reproduced and is unstable; the floor test was not extended to rb4.
- C15 cites numbers that were not re-derived: posthoc_rb4_gain_HP_noends_mean, posthoc_rb4_HHwg_noends_mean
- C16: No equivalence test between variants.
- C16: The sens_* numbers were not re-derived.
- C16: rb6, rb7 and rb9 HHwg band misses: cap most likely, not tested.
- C16 cites numbers that were not re-derived: sens_incl_gain_HP_mean, sens_incl_gain_HP_ci_low, sens_incl_gain_HP_ci_high, sens_r1after_gain_HP_mean, sens_r1after_gain_HP_ci_low, sens_r1after_gain_HP_ci_high, sens_incl_h2_decision_code, sens_incl_h5_decision_code, sens_incl_h6_decision_code
- C17: h1_p_adj is stored as 0 because of underflow; it is reported only as the bound p < 1e-300. The normal-approximation log10 p (-1788) is anti-conservative and is not quoted.
- C17: rev_* numbers were not re-derived.
- C17: The duplicate share is not an estimate of leakage; no drop-duplicates sensitivity was run (lab head decision).
- C17 cites numbers that were not re-derived: rev_h1_ttest_t, rev_h1_ttest_df, chk_h1_skew, chk_h1_exkurt, rev_dup_profile_heldout_share, chk_dup_profile_heldout_in_train
- C18: The 10 tolerance-0 misses (gain_HP_k0, h2_HHwg_k0, h2_HHwgm_k0, gamma_HwHwg_k0, h2_Dm_k0, upd_k0_maxabs, hw/hwg/hwgm/h0sdw_prior_maxabs) are float noise below 3e-14 in both scripts: a plan wording defect, not a re-derivation failure.
- C18: rev_k0_* summaries were not re-derived.
- C18: This is a code check, not an equivalence test of a scientific null.
- C18 cites numbers that were not re-derived: rev_k0_identity_maxabs, rev_k0_identity_pass_1e9
- Exploratory carried gate (D-037): 63 key numbers differ from the blind re-derivation and 2 were not re-derived. Each is labelled where it is cited, and a tagged primary number supports no claim.
- Numbers added after the paper review (send back, point 1934), not in the plan and not re-derived: h5_H0sdH0sdw_band_max_high_k6to11, h5_H0sdH0sdw_band_min_low_k6to11, rev_dup_profile_heldout_share, rev_em_dlast_max, rev_em_iter_max, rev_em_n_converged, rev_em_n_fits, rev_gain_HR1_band_halfwidth_max, rev_gain_HR1_band_max_high, rev_gain_HR1_band_min_low, rev_gain_HR1_band_min_low_k6to11, rev_gain_HR1_k1, rev_gain_HR1_k11, rev_gain_HR1_k5, rev_gain_HR1_k6to11_ci_high, rev_gain_HR1_k6to11_ci_low, rev_gain_HR1_k6to11_mean, rev_gain_HR1_n_k_band_low_le0, rev_h1_p_adj_log10_upper, rev_h1_p_raw_log10, rev_h1_p_raw_log10_normal, rev_h1_ttest_df, rev_h1_ttest_t, rev_h5_band_min_low_k6to11_minus_delta, rev_k0_identity_maxabs, rev_k0_identity_pass_1e9, rev_p_gain_slope_ratio, rev_p_gain_slope_ratio_ci_high, rev_p_gain_slope_ratio_ci_low, rev_p_logscore_k11_ci_high, rev_p_logscore_k11_ci_low, rev_p_logscore_k1_ci_high, rev_p_logscore_k1_ci_low, rev_p_logscore_slope_ci_high, rev_p_logscore_slope_ci_low, rev_p_logscore_slope_perid_mean, rev_p_slope_tenth_rule_ci, rev_p_slope_tenth_rule_point
- critic at 5-analysis: The re-derivation failed: all_pass is false and only 143 of 512 numbers were derived. It assumed compute_level 0, but the result records compute_level = 4 (10-point gamma and sigma grids). That alone explains gamma_star 0.75 vs 0.80 and most downstream mismatches. As run, the re-derivation cannot confirm or refute the analysis.
- critic at 5-analysis: About 40 numbers are stored as the value -999.0: dev1-3, loc1-3, all het_Q, het_I2 and het_p_*_adj, and tb_rev_*. A later stage could read them as real values. Also, gain_HP_devother and gain_HP_locother equal the pooled result, because every id fell into 'other'.
- critic at 5-analysis: Age is coded 1 to 7 (chk_age_max 7). The script maps these codes to year bands (18-29 ... 60+) with no named source; the analyst handoff itself marks the map [unverified]. A group definition taken from no named source is at least major.
- critic at 5-analysis: The permutation null that was expected to be at or below 0 is +0.092, almost equal to the real h2_HHwg_mean of 0.099. E k6-11 mean is -0.0175. So on this pilot, the H over H_wg gain is not specific to the rating-trial link. This must be reported, not hidden behind code 2.
- critic at 5-analysis: The EM for H ran 499 iterations, which suggests it hit the iteration cap without converging. Every H, H_w, H_wg, H_wgm and pi_gs_mi number depends on this fit. Non-convergence may also explain part of the re-derivation gap.
- critic at 5-analysis: The mount gives only 200 pilot units (77 held-out ids), while the plan's power analysis, delta and sim reachability numbers assume about 11,300 held-out ids. For example, h2_HHwg_band_halfwidth_max is 0.31, against sim_band_halfwidth_HHwg_max of 0.0035. Results at this size are pipeline checks only.
- critic at 5-analysis: The two scripts analyse different plays. main.py:1553 tests the counter with all() over ids, so failures in any ids, possibly just one, switch every id to 'first element in data' (chk_timesPlayed_is_counter 0, n_ids_excluded 0). reviews/703/rederive.py:529 uses a 90% rule and drops ids with no timesPlayed == 1 (n_ids_excluded 2,783). Neither rule is in plan section 2 item 2, which does not define 'is a per-play counter'. This was resolved by silent assumption on both sides. The switch uses no outcome, so it is not a script branching on a result. It does change the estimand: in the pilot the counter check passed while 22 of 200 ids had no timesPlayed == 1, so their values were 2 or higher. On that evidence, about 9.8% of the 'first plays' are labelled by the deposit as later plays. README line 18 offers a mechanism: 'Data are only available for completed plays and when an internet connection was available'. The extra ids look different. My arithmetic, ignoring refits: 1,114 extra held-out ids have end-rating share 0.17 vs 0.069, end-heavy share 14% vs 4.1%, P 90% coverage 0.81 vs 0.89.
- critic at 5-analysis: The re-derivation failed, including the primary (h1_gain_HP_mean 0.6228 vs 0.6180, tolerance 0.002) and all sample counts. Known causes: (a) the first-play rule above, with exact count agreement otherwise (28,386 - 25,603 = 2,783; 1,114 + 1,669 = 2,783); (b) the EM cap, 5,000 in main.py:97 under a lab head decision vs 500 in rederive.py:135, which follows plan.md:57. The plan text was never amended, so a blind re-deriver cannot match. (c) 32 of the 325 failures are not real mismatches: 30 age slots at -999 and 2 not derived. The other mismatches cannot be attributed until the populations are aligned. No analyst reply on the mismatches is on record yet, so they cannot be judged final.
- critic at 5-analysis: Closed only vacuously. The fallback set first = 0 for all ids, so chk_n_ids_no_first_play and every chk_nofirst_* value are 0 and the timesPlayed minimum is undefined. The 2,783 ids the condition is about are unreported. The 'n_ids_excluded 0' in the result hides the selection question the condition raised.
- critic at 5-analysis: data/docs still holds only the README .md. This condition has been carried since stage 2 and now decides 9.8% of the sample. It also leaves the plan's condition on the play order only partly met: main.py:1565 checks that dayNumber does not decrease, which shows order, not that the play is the first one. The id structure question is still open too.
- critic at 5-analysis: Both scripts give code 1, but the planned test cannot separate individual drift from other mechanisms. It has no E condition (plan.md:168, not a deviation). In H2 the permutation null removed most of a similar gain, so this gap matters. The H5 gain is also concentrated late (k5 0.044, k11 0.232), and U_H0sd_w falls at k = 11 (0.45 at k5, 0.34 at k11). H0 over R1 also falls at k11 (0.094 at k5, 0.041 at k11). Both fit within-play autocorrelation, where a learned slope tracks the recent level. Between-id drift spread is a candidate finding (plan.md:23), so this limits a headline claim.
- critic at 5-analysis: The re-derivation was not aligned on the EM cap as lab head item 7 and item 4 required. reviews/733/rederive.py:467 has range(500); main.py:115 has EM_MAXIT 5000. pi_gs_mi is 1.034 vs 0.594 and h2_HHwgm_mean is 0.1167 vs 0.1044, six times the tolerance. The cap is the only EM difference I can find and is the likely cause, but this is inference. The possible floor bug at main.py:871 (log pi floored at 1e-300 where plan.md:88, 94 and 366 give pi(g,s), with subnormal cells noted at main.py:57) cannot be ruled out, because the only comparison mixes both differences. The re-derivation uses exact log pi (rederive.py:519), so an aligned run is a direct test.
- critic at 5-analysis: Named for stage 5 and still open. data/docs/gbe-dryad-prr4xgxkk/ holds only the README .md [V, listing]. The field definitions behind the primary first-play set (9.8% of ids excluded, 2,783 of 28,386) and the id unit (device, install or person) are undocumented. Impact on codes is limited: sens_incl gives H2 2, H5 1, H6 0, the same as primary. No agent in this project can fetch the files. dayNumber also cannot settle the reason: chk_nofirst_daynum is 0 for every excluded id, even with a timesPlayed minimum up to 83, so it seems to count from the first uploaded play.
- critic at 5-analysis: The planned tests do not separate individual drift or dynamics from within-play autocorrelation or response style, and the new post hoc numbers confirm it. S0ar (no drift spread, rho 0.5) gives code 1, with k5 0.034 and k11 0.127, against real 0.044 and 0.235. Its E band low is 0.104, so it clears +0.02 just as the real 0.069 does. The fall in U_H0sd_w seen in the real data (0.450 to 0.340) occurs under both S0ar (0.647 to 0.558) and S1d (0.502 to 0.393). The H5 permutation contrast therefore cannot discriminate. The real permuted H5 mean is +0.012, while S0ar, S1d and S0d are all negative (-0.072, -0.151, -0.0009), so no synthetic scenario reproduces this feature. Rho 0.5 is arbitrary and overshoots the real lag-1 value (0.288 vs 0.132).
- critic at 5-analysis: Lab head item 7 and the brief of r20261106092651-4ba11c were not carried out. reviews/756/rederive.py:344 has range(500) [V, read]; analysis/main.py:115 has 5000 [V, read]. pi_gs_mi 1.0339 vs 0.5939 and h2_HHwgm_mean 0.1167 vs 0.1044 remain out of tolerance. HHwgm minus HHwg is 0.0150 in the re-derivation, the known 500-cap value. So the cap and the floor at main.py:871 are still confounded and the mismatch is unresolved. Run handoff r20261106092741-bde193 does not state the cap, although it lists other choices.
- critic at 5-analysis: The brief asked for iterations, last change and counts of pi cells at 0 and below 1e-300 per fit, in a place the critic can read. The rederivation numbers contain no such names, and the em() function at reviews/756/rederive.py:339-351 returns only pi, with no diagnostics [V, read]. So the floor cannot be judged: nobody has a count of cells below 1e-300 (chk_pi_H_nonzero counts only cells above 1e-12).
- critic at 5-analysis: data/docs/gbe-dryad-prr4xgxkk/ still holds only the README .md [V, listing]. The primary set excludes 2,783 of 28,386 ids (9.8%) on timesPlayed, whose definition is undocumented, and the id unit is undocumented. Codes on the inclusive set are the same (H2 2, H5 1, H6 0), which limits the impact but does not close the condition. No owner decision is in this context.
- critic at 5-analysis: The planned tests do not separate individual dynamics from within-play autocorrelation or response style (item 3 below). S0ar, with no drift spread, gives H5 code 1 with E band low 0.104. Real E band low for H5 is 0.069. Already carried, restated here because the mandatory item requires it.
- critic at 5-analysis: Still open at its named stage. data/docs/gbe-dryad-prr4xgxkk/ holds only the README .md [V, glob], while README lines 22 and 27 name the PDF and the .m file [V, grep]. The definitions of timesPlayed, dayNumber, id (device, install or person) and slider start are undocumented. The primary set excludes 2,783 of 28,386 ids on timesPlayed. The Great Brain Experiment rating-1 convention also waits on these files. Impact on codes looks limited (sens_incl gives H2 2, H5 1, H6 0; sens_r1after gives HHwg 0.077 vs 0.089), but the estimand 'new id (install)' remains an assumption.
- critic at 5-analysis: The planned tests cannot separate individual dynamics from within-play autocorrelation or response style. S0ar (no drift spread) gives H5 code 1, with E low 0.104 against real 0.069. This round adds no new evidence on it. It is restated because the review structure requires it, and it does not by itself need a rerun.
- critic at 6-claims: The claim text says the gain is 'higher in older codes', and interpretation.md:18 says it 'rises from code 1-2 to code 6-7'. Both treat code order as age order. main.py marks the year bands not estimable because the code-to-year mapping is undocumented (chk_age_max 7, carried condition from stage 5). The same caveat in C10 says so. Reading higher codes as older is the same silent mapping that the stage 5 critic flagged in the re-derivation: a definition from no named source.
- memorisation risk medium for gbe-dryad-prr4xgxkk: I know the main GBE findings well: the CR/EV/RPE happiness model, the age effect on risk for gains, the time-of-day effect for losses, and mood drift. Any ladder step that rebuilds them (the drift or dynamics terms) could be 'found' from memory. I know no published new-person k curve, coverage or PIT calibration on these data, so the core targets of B22 are low risk.
- memorisation risk medium for gbe-dryad-prr4xgxkk: I know the main published GBE findings (the CR/EV/RPE happiness model, risk taking by age and by time of day, mood drift), so ladder steps that rebuild them, mainly the RPE-driven dynamics in H and the drift in H0sd, could be 'found' from memory. I do not remember any raw rows or per-person values, and I know no published new-device k curve, coverage or PIT result, so the core B22 targets are low risk.
- memorisation risk medium for gbe-dryad-prr4xgxkk: I know the main published GBE findings (the CR/EV/RPE happiness model with its app replication, the age effect, the time-of-day effect, and possibly mood drift), so model steps that rebuild them could be recalled instead of found in the data. I remember no raw rows and no new-device, coverage or PIT results, so the core B22 targets are low risk.

### Data

- gbe-dryad-prr4xgxkk: 4421847 version 4, licence CC0-1.0, store key zenodo-4421847-v4
- gbe-dryad-prr4xgxkk: 4421847 version 4, licence CC0-1.0, store key zenodo-4421847-v4

### Environment

- {'lock_sha': '9fa7c9357c55ba7a', 'python': '3.14.8', 'bwrap': 'bubblewrap 0.13.1'}

### Denominator

- numbers registered: 5289
- script runs: 18
- claims current: 18
- numbers used: 208

### Cost (USD at list price)

- adjudicator: 3.121
- analyst: 43.489
- convergence: 3.466
- critic: 57.452
- data_engineer: 7.028
- interpreter: 5.924
- lab_head: 7.856
- memorisation_checker: 0.499
- novelty_searcher: 0.772
- reviewer_primed: 5.107
- reviewer_unprimed: 4.042
- runner: 0
- scout: 0.881
- synthesizer: 1.593
- verifier: 0.701
- writer: 16.896
- total: 158.827

### Owner and builder decisions on this project

- decision 72: B22: For a new GBE device, how does the log predictive density gain of individual (hi: 2 REVISE verdicts at 0-question: allow 2 more rounds
- decision 82: task 320 hold -> cancelled: replaced by a data_plan with the Zenodo record (D-036)
- decision 91: task 361 hold -> queued: data readers v1 merged (d6c0f20): the data engineer can now declare a reader spec for non-table data
- decision 95: B22: For a new GBE device, how does the log predictive density gain of individual (hi: 2 REVISE verdicts at 2-data: allow 2 more rounds
- decision 96: task 462 quarantine -> queued: pin moved to 2.1.317 after the live isolation check (fa675c2)
- decision 103: task 478 hold -> queued: fix: every licence tagged V needs its quote from the fetched record or README
- decision 112: task 478 hold -> cancelled: replaced by a data_plan with the licence quote from the fetch record
- decision 113: task 479 queued -> cancelled: replaced by a data_plan with the licence quote from the fetch record
- decision 114: task 480 queued -> cancelled: replaced by a data_plan with the licence quote from the fetch record
- decision 115: task 481 queued -> cancelled: replaced by a data_plan with the licence quote from the fetch record
- decision 116: task 482 queued -> cancelled: replaced by a data_plan with the licence quote from the fetch record
- decision 117: task 483 queued -> cancelled: replaced by a data_plan with the licence quote from the fetch record
- decision 118: task 484 queued -> cancelled: replaced by a data_plan with the licence quote from the fetch record
- decision 119: task 503 hold -> cancelled: replaced: the licence quote must have at least 10 characters (builder note corrected)
- decision 120: task 504 queued -> cancelled: replaced: the licence quote must have at least 10 characters (builder note corrected)
- decision 121: task 505 queued -> cancelled: replaced: the licence quote must have at least 10 characters (builder note corrected)
- decision 122: task 506 queued -> cancelled: replaced: the licence quote must have at least 10 characters (builder note corrected)
- decision 123: task 507 queued -> cancelled: replaced: the licence quote must have at least 10 characters (builder note corrected)
- decision 124: task 508 queued -> cancelled: replaced: the licence quote must have at least 10 characters (builder note corrected)
- decision 125: task 509 queued -> cancelled: replaced: the licence quote must have at least 10 characters (builder note corrected)
- decision 135: task 524 hold -> queued: csv field limit raised (c89f759)
- decision 138: task 525 quarantine -> queued: pin moved to 2.1.318 after the live isolation check
- decision 142: B22: For a new GBE device, how does the log predictive density gain of individual (hi: round limit reached (5 lab head rounds): allow 5 more rounds
- decision 143: B22: For a new GBE device, how does the log predictive density gain of individual (hi: no work planned at 3-design: queue a lab head round
- decision 149: Task 525 (memorisation) is on quarantine: POLICY Claude Code version '2.1.318 (Claude Code)' is not the pinned 2.1.317; : other (builder: stale, the pin moved to 2.1.318 and the task was requeued)
- decision 150: B22: For a new GBE device, how does the log predictive density gain of individual (hi: 2 REVISE verdicts at 3-design: allow 2 more rounds (the owner allowed B22 to continue (decision 142, chat 2026-11
- decision 151: Task 524 (split) is on hold: DataError: table subjData.tsv cannot be read: field larger than field limit (131072): other (builder: stale, fixed by the csv field limit (c89f759) and requeued)
- decision 153: B22: For a new GBE device, how does the log predictive density gain of individual (hi: 4 REVISE verdicts at 3-design: allow 2 more rounds
- decision 156: B22: For a new GBE device, how does the log predictive density gain of individual (hi: round limit reached (10 lab head rounds): allow 5 more rounds
- decision 157: B22: For a new GBE device, how does the log predictive density gain of individual (hi: no work planned at 5-analysis: queue a lab head round (builder: B22 also gets the full exploration part (D-043), 
- decision 159: compute budget: one sandbox run may take 6 h
- decision 160: task 642 hold -> queued: owner set the sandbox budget to 6 h (chat 2026-11-05)
- decision 166: task 642 hold -> cancelled: replaced by an analyst fix round for pi_gs_mi = inf on the full data (fix loop used up)
- decision 167: task 643 queued -> cancelled: replaced by an analyst fix round for pi_gs_mi = inf on the full data (fix loop used up)
- decision 168: task 644 queued -> cancelled: replaced by an analyst fix round for pi_gs_mi = inf on the full data (fix loop used up)
- decision 169: task 645 queued -> cancelled: replaced by an analyst fix round for pi_gs_mi = inf on the full data (fix loop used up)
- decision 179: B22: For a new GBE device, how does the log predictive density gain of individual (hi: the lab head waits for the owner: continue with the planned tasks (Option (a): the runner extracts README_Rutledg
- decision 180: B22: For a new GBE device, how does the log predictive density gain of individual (hi: the lab head waits for the owner: continue with the planned tasks (Option (b), waive: carry the [unverified] tags
- decision 182: B22: For a new GBE device, how does the log predictive density gain of individual (hi: the lab head waits for the owner: continue with the planned tasks (Answered already by decision 180: waive. The s
- decision 183: B22: For a new GBE device, how does the log predictive density gain of individual (hi: 6 REVISE verdicts at 9-paper-review: send back to analysis (Owner agreed in chat 2026-11-12: send B22 back so sta
