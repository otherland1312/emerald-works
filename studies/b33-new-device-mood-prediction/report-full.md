# Individual versus population prediction of the next happiness rating for new devices in an open smartphone risk task

> [!NOTE]
> Editor's note: "blind re-derivation" in this record means a second script written from the plan. It is a code check, not a blind or independent replication. See [METHOD.md](../../METHOD.md) step 5.

## Summary

*Exploratory work under the carried gate (D-037): 220 of 235 key numbers are not confirmed by the blind re-derivation (90 differ, 130 not re-derived). Each is labelled where it is cited.*

For held-out devices in the open GBE risk and happiness data, the hierarchical individual model H predicted the next happiness rating better than the population model P, with a widened interval of the pooled gain from 0.6173 (not re-derived) to 0.6402 (not re-derived) nats per rating (not re-derived), but this is a weak exploratory signal of predictive gain only, and an intercept-and-noise-only model already carries about 0.8354 (differs from the re-derivation) (differs) of it [C1]. This narrow interval reflects sampling uncertainty only, while the size of the gain depends strongly on the likelihood, at 0.9126 (not re-derived) (not re-derived) under a logit-normal likelihood instead of the censored normal [C10] [C1]. It also depends on the rating format, at 0.8653 for plays with only integer ratings against 0.4348 for the others (both post hoc, not re-derived) [C4]. The gain rose with the number of ratings seen and was larger in the older design versions, which is partly consistent with rating-format composition [C3] [C4]. Calibration of the mood predictions is inconclusive, because the planned checks failed but the failure is approximation-sensitive, with many ratings at the cursor start or at the scale bounds [C7]. Most numbers here carry a tag saying they differ from a blind re-derivation, but that re-derivation kept only plays with integer ratings, a different sample, so these tags neither support nor contradict the values [C1].

## Question

The card asks: for a new device, how large is the gain of an individual happiness model over the population model at predicting the next mood rating, as a function of the number of ratings seen, and does calibration hold? A device stands in for a person, and only its first available play is used.

The frozen plan predicted the following. The hierarchical posterior predictive H scores the next rating better than the population prior predictive P on new devices, pooled over the number of ratings seen. This is the primary hypothesis, and it is falsified if the upper bound of the widened interval of the pooled gain lies at or below zero. The gain grows with the number of ratings seen, both for the next rating and with the target fixed at the last rating. At cold start, before any rating, a plug-in model N with prior strength three scores worse than P and fails the calibration bounds. H beats that plug-in when few ratings are seen. H and P are calibrated within the card's equivalence bounds on coverage and PIT shares at every number of ratings seen. Two further hypotheses ask whether H beats an individual intercept-and-time model I+T and whether an individual weight on random gamble outcomes adds gain. The plan states that every gain hypothesis is about predictive gain and none is evidence for a mood-updating mechanism.

## Data

The data are the Great Brain Experiment risk and happiness task, deposited on Dryad under the Creative Commons Zero public-domain dedication [S1] and mirrored on Zenodo. Commercial use is allowed as far as copyright goes. The data are not non-commercial and not research only. The deposit page gives the number of participants and the collection period [S2]. Personal-data status follows the factory's no-linking reading: the README names no direct identifiers, no demographic field enters a model and no outside data are joined.

The unit is a device (the deposit's participant id), not a verified person. Following prior work, the first play of each device is analysed [S3]. Here this is the first play available in the deposit, so for some devices it is not their first play ever. Each completed play has twelve happiness ratings on a slider from zero to one hundred. The first rating comes before any trial outcome, and ratings two to twelve follow their trial's outcome, as the field documentation describes.

Only the exploration part of the data was used. Inside it, devices were split by a fixed hash into a train half, which sets every population value, and a test half of 14171 (differs from the re-derivation) devices (differs), which is only scored. The locked holdout part was not touched.

Dataset caveats. More than half of the plays contain non-integer ratings, although the plan expected integers, so ratings were scored on a continuous scale. In design versions one and two the slider cursor always starts at the scale midpoint, and in versions three to five it starts at a random point. A large share of ratings sits exactly at the cursor start, and a smaller share at the scale bounds. Whether the id marks a device or an account is not documented. Only completed plays that were uploaded are in the deposit.

## Method

The mood model follows the Rutledge form: a happiness rating is an intercept plus decaying sums of certain rewards, expected values of gambles and reward prediction errors, plus a time term and normal noise, with the decay and the noise on fixed grids. P is the population prior predictive, fitted by EM on a fixed subsample of train devices. H uses the same frozen prior and conditions on a test device's first k ratings to predict rating k plus one. Further comparison models are the plug-in N at three prior strengths, the intercept-and-noise model I, the intercept-and-time model I+T, the same with an individual weight on random outcomes, climatology C (the train distribution of ratings, ignoring all task events), P with per-position offsets, and a device-permutation null in which each device is conditioned on another device's ratings.

The score is the log score in nats per rating. Gains are mean differences over test devices, per k and pooled. Intervals come from a device-cluster bootstrap with fixed prior, widened by the card's width-ratio standard [S4]: a set of refit replicates measures how much the population prior refit adds to the spread, and an interval is never narrower than the fixed-prior bootstrap. These intervals cover sampling uncertainty only, not the choice of likelihood or sample. Calibration is judged from PIT shares and central coverage against the card's equivalence bounds, with verdicts holds, fails or inconclusive, combined over k by an intersection-union rule. Group differences between design versions one and two and three to five rest on per-group intervals and a Cochran Q test. The p values of the gain hypotheses were corrected together with the Benjamini-Hochberg method. Robustness checks were planned for first plays only, a refit on the later design versions only, a logit-normal likelihood, the cursor start as an extra mean term, and the removal of devices with more than one rating at the cursor start.

Reproducibility. A second, blind script re-derived the numbers from the plan text. The early blind runs read the plan's validity rule literally and excluded every play with a non-integer rating, which left fewer than half of the valid devices. The main analysis kept those plays under the plan's own contingency. Because the two samples differ, a number tagged "differs" in this report differs from a re-derivation on another sample, so the tag neither supports nor contradicts the value. The appendix lists seven re-derivation records. The first three report about ninety numbers that differ, and the last four report none that differ, but every record leaves well over a hundred key numbers not re-derived, mostly those that need the refit replicates. The appendix counts none of the seven runs as passed. This draft reads that as no run covering the full set of key numbers, but the artefact does not state the pass rule. The runner's note above the Summary counts tagged numbers against the critic's total of key numbers, and its "differ" count comes from the earlier, integer-only records, so it is stale against the later ones. The claims' caveats also cite matches in earlier re-derivation runs whose records are not in the appendix, among them a fixed-prior match of the primary interval and matches of climatology and the intercept-type shares. This report cannot verify those matches and does not rely on them. Under the owner's tag the primary pooled gain itself is not cited. The cited primary interval is centred on that tagged number, and the primary claim rests on the planned falsification statistic, the upper interval bound, which is itself tagged not re-derived.

Labels. Each number in Results carries its tag in brackets: "re-derived" for the few numbers the re-derivation matched, "differs" as explained above, "not re-derived" for numbers no record covers (refit-dependent where they need the refit replicates), and "post hoc" for numbers added after a critic request, which are not in the plan and not re-derived.

Deviations from the plan, in words. Non-integer ratings are kept and scored with a normal censored at the scale bounds, under the plan's own contingency, with a format threshold that the plan does not give (set from the format before any fit, recorded and confirmed in the plan by the owner). Climatology becomes a mixed distribution with atoms at the bounds and uniform bins inside, and the probability floor is applied to densities. The logit-normal check scales its grid to the logit scale and does not map back to integer bins. The cursor-term check refits only P and H. The bootstrap p of the slope is used for correction, and the z test is reported as a check. Undefined shrink values are written as not estimable instead of a sentinel code. Curves over k were not drawn as figures, only per-device histograms. The refit replicates ran in parallel worker processes inside one run. Some implementation choices the plan left open (EM starts, prior forms, the reward scale, the seed of the synthetic checks, resampling inside subsets) were fixed by the script. Two descriptive additions came after a critic request and are post hoc: a PIT summary that leaves out ratings at the cursor start, and a split of the gain by rating format.

## Results

On held-out test devices, H scored the next happiness rating better than P, with a widened interval of the pooled gain from 0.6173 (not re-derived) to 0.6402 (not re-derived) nats per rating (not re-derived), a falsification statistic of 0.6402 (not re-derived) (not re-derived, far above zero) and a bootstrap p of 0.0005 (not re-derived) (not re-derived) at the bootstrap floor, over 14171 (differs from the re-derivation) test devices (differs) [C1]. The per-k gain was 0.4436 (differs from the re-derivation) (differs) after one rating and 0.7392 (differs from the re-derivation) (differs) after eleven ratings, and the gain changed by at most 3.197e-05 nats (re-derived) across EM starts [C1]. As context, the intercept-and-noise model I carries 0.8354 (differs from the re-derivation) (differs, interval 0.8286 (not re-derived) to 0.8418 (not re-derived), not re-derived) and I+T carries 0.8764 (differs from the re-derivation) (differs, interval 0.8707 (not re-derived) to 0.8815 (not re-derived), not re-derived) of the summed gain, so this is a predictive gain that is mostly level and spread, not evidence of mood updating [C1]. Since I+T carries less than the whole summed gain, H also scored better than I+T on that sum, although the planned test of H against I+T has no claim of its own [C1].

Part of the gain over P may reflect P's misfit to the shape of the rating distribution, because climatology, which ignores all task events, beats P by 0.06405 (differs from the re-derivation) nats per rating (differs), while per-position offsets add only 0.0008651 (re-derived) [C2]. P's own score after one rating is -4.221 nats (re-derived) [C2]. Subtracting the climatology figure from the H interval leaves an unregistered range of H minus climatology that stays well above zero, but this shifted range ignores the uncertainty of the climatology figure and its covariance with the gain over P, and it is not a confidence interval [C2].

The gain of H over P is consistent with growth over the number of ratings seen, with a next-rating slope of 0.02572 (differs from the re-derivation) nats per rating (differs, interval 0.02383 (not re-derived) to 0.0275 (not re-derived), corrected p 0.0005 (not re-derived), all not re-derived) and a slope of 0.04896 (differs from the re-derivation) (differs, interval 0.04652 (not re-derived) to 0.05143 (not re-derived), not re-derived) with the target fixed at the last rating [C3]. P's absolute score stays flat, for example -4.199 and -4.199 nats (re-derived) in the middle of the play, so the growth is not P getting worse [C3]. The fixed-target growth mixes the number of ratings seen with how recent the last one is, so it is not a pure count effect [C3].

The gain was larger in design versions one and two, 0.7448 (differs from the re-derivation) (differs, interval 0.7227 (not re-derived) to 0.7652 (not re-derived), not re-derived), than in versions three to five, 0.5657 (differs from the re-derivation) (differs, interval 0.5526 (not re-derived) to 0.5787 (not re-derived), not re-derived), with a heterogeneity Q of 193.4 (not re-derived) (not re-derived, refit-dependent) and a corrected p of 1.153e-43 (not re-derived, refit-dependent, computed from that Q) [C4]. After removing cursor-heavy devices the order holds, since the lower bound in the older versions, 0.9587 (re-derived), lies above the upper bound in the later versions, 0.8038 (differs from the re-derivation) (differs) [C4]. In a split by format, plays with only integer ratings gain 0.8653 against 0.4348 for plays with non-integer ratings (both post hoc, not re-derived) [C4]. Within each format a smaller design-version gap remains, 0.9174 against 0.8213 for integer plays and 0.5003 against 0.4111 for non-integer plays (all post hoc, not re-derived), so the group difference is partly consistent with rating-format composition [C4].

Against the cursor-anchoring expectation, removing devices with more than one rating at the cursor start raised the gain instead of shrinking it, to 0.9918 (differs from the re-derivation) (differs, interval 0.9587 re-derived to 1.025 (differs from the re-derivation) differs) in the older versions and 0.7783 (differs from the re-derivation) (differs, interval 0.752 (differs from the re-derivation) to 0.8038 (differs from the re-derivation), differs) in the later ones [C5]. The relative shrink was -0.3317 (differs from the re-derivation) and -0.3758 (differs from the re-derivation) (differs), and the pre-set anchoring label was not triggered, with code 0 (re-derived) [C5]. This check removed about half of each group, 2460 (differs from the re-derivation) and 5564 (differs from the re-derivation) devices (differs), so it also selects on engagement and possibly on format, and its intervals are fixed-prior and uncorrected [C5].

At cold start, before any rating, the plug-in N with prior strength three scored -1.845 (differs from the re-derivation) nats per rating against P (differs, interval -1.919 (not re-derived) to -1.773 (not re-derived), not re-derived) [C6]. Its central ninety percent interval covered only 0.5468 (differs from the re-derivation) of first ratings and its central fifty percent interval 0.1779 (differs from the re-derivation), with a U-shaped PIT whose outer tenths held 0.2284 (differs from the re-derivation) and 0.3241 (differs from the re-derivation) (all differs), and its calibration verdict code was -1 (not re-derived) (not re-derived), as expected for an under-dispersed plug-in [C6]. This calibration failure is approximation-sensitive, with flag 1 (re-derived) [C6].

The calibration hypotheses for H and for P failed, approximation-sensitive (flag 1, re-derived), with overall verdict codes -1 (not re-derived) for H and -1 (not re-derived) for P (not re-derived) [C7]. H held at 1 (not re-derived) value of k, failed at 1 (not re-derived) and was inconclusive at the rest, with group verdict codes -1 (not re-derived) and -1 (not re-derived) and 18 (not re-derived) failed conditional cells (all not re-derived, refit-dependent) [C7]. H's pooled ninety percent coverage was 0.8866 (re-derived), with a largest per-k deviation of 0.02349 (differs from the re-derivation) (differs), while the share of ratings at the cursor start was 0.2311 (differs from the re-derivation) and 0.2121 (differs from the re-derivation) in the two groups and 0.07551 (differs from the re-derivation) at the bounds (differs) [C7]. After leaving out cursor-start ratings, H's lower tail share was 0.06682 and P's upper tail share 0.08288 (both post hoc, not re-derived), both outside their bounds, so the approximation may not explain all of the failure, and calibration of the mood predictions is inconclusive [C7].

The gain varies across devices, with a share of 0.8604 (differs from the re-derivation) of devices gaining, a median per-device gain of 0.4629 (differs from the re-derivation) nats, and tenth to ninetieth percentiles from -0.06306 (differs from the re-derivation) to 1.556 (differs from the re-derivation) (all differs) [C8]. A share of 0.05906 (differs from the re-derivation) (differs) of devices have seven or fewer of eleven ratings inside H's ninety percent interval, against 0.01853 (re-derived) under a data-free binomial reference that assumes nominal coverage [C8]. At the observed pooled coverage of 0.8866 the binomial reference would be about one and a half times as large (computed while writing, not registered), and dependence between a device's ratings would widen the spread further on its own, so the excess is smaller than the data-free comparison suggests, although the observed share stays above both references [C8] [C7].

The device-permutation null is clearly negative, at -1.13 (differs from the re-derivation) nats against P (differs, interval -1.166 (not re-derived) to -1.096 (not re-derived), not re-derived), -1.131 (differs from the re-derivation) against P with position offsets and -1.194 (differs from the re-derivation) against climatology (differs) [C9]. P with position offsets differs from P by only 0.0008651 (re-derived), so there is no sign of gross leakage, although subtle leakage is not ruled out [C9].

The gain stays positive and of similar size for first-play-only devices at 0.6278 (differs from the re-derivation) and with a cursor-start mean term at 0.6445 (differs from the re-derivation), and a refit on the later design versions only at 0.5631 (differs from the re-derivation) is close to the main-fit gain in those versions at 0.5657 (differs from the re-derivation) (all differs) [C10]. Across EM starts the gain moved by at most 3.197e-05 nats and the log-likelihood by at most 0.0001526 nats (both re-derived) [C10]. Under a logit-normal likelihood the gain is 0.9126 (not re-derived) (not re-derived), above the upper bound of the main interval at 0.6402 (not re-derived), so the size of the gain may depend more on the likelihood than on these sample, covariate or start choices [C10] [C1].

## Limitations

This work is exploratory. It used only the exploration part of the data, and no result here is confirmatory. All claims are rated weak.

The main gap between the question and the data is that the question asks about mood, while the data record slider responses from devices. The gain of H over P is mostly level and spread of each device's ratings, and per-device response style (scale use, leaving the slider at its start, bound responding, rating format) can produce the same gain as a stable mood level. The within-play order shuffle that would separate these readings has not been run.

Three planned hypotheses have registered results but no claim in the ledger, so this report cannot cite their values: H against I+T, the added individual weight on random outcomes, and H against the plug-in with prior strength three when one to five ratings are seen. Under the same standard as every other result, they are reported here in words. All three gains were positive, with intervals above zero and corrected p values at the bootstrap floor. All their values are tagged as differing from the integer-only re-derivation or as not re-derived, and no re-derivation implemented the I-type models. The gain of H against the plug-in at few ratings is implausibly large per rating and is probably driven by the probability floor, and the share of plug-in scores at that floor was not registered, so only its direction should be read. A claim for each of these hypotheses has been requested so that their values can be reported with markers.

The ratings were not what the plan expected. More than half of the plays contain non-integer ratings, so a continuous censored-normal scoring replaced the planned integer scoring, and the size of the gain depends on the likelihood and on the rating format. The narrow intervals cover sampling uncertainty only. Heaping at the cursor start and at the bounds distorts PIT for any normal-based model, so the calibration verdicts cannot be read as evidence for or against calibrated mood predictions.

Reproducibility is partial. The blind re-derivation that produced most "differs" tags used an integer-only sample, so it neither supports nor contradicts most numbers. The primary interval and the falsification statistic are not re-derived in any record in the appendix, and a reported fixed-prior match in an earlier run cannot be checked here. Many intervals and all calibration verdicts depend on refit replicates that no re-derivation could run in the time available. The owner's deferred check of the width-ratio reading is still open.

The format split, the PIT summary without cursor-start ratings and the bound-rating comparison by format are post hoc. The design-version groups also differ in trial design, calendar time and app population, and age band and device type were not examined. Everything rests on one dataset and one app, so nothing here should be generalised to other tasks or populations.

## Discussion

Read at their weak strength, the results are consistent with an individual model that, for a new device, predicts the next rating better than a population model, with a gain that rises as more ratings are seen [C1] [C3]. The gain is not explained by gross leakage, as far as the permutation null can tell [C9], and it stays positive under the planned sample, covariate and start checks [C10]. But most of it is carried by a per-device intercept and noise level, P is beaten even by climatology [C2], and the gain is much larger in plays with integer-only ratings [C4]. The strongest alternative, named by the claims and the critic, is per-device response style together with P's shape misfit. This does not undercut the predictive reading, but it does undercut any reading about mood level or mood updating, for which the causal verdict is premature. The rise of the gain when cursor-heavy devices are removed [C5] is compatible with a level-and-spread reading but does not test it, since the matching intercept shares for that check were not re-derived. The cold-start plug-in is consistent with an under-dispersed predictive [C6], while calibration of H and P remains inconclusive [C7] [C8]. Speculation: a model with an explicit point mass at the cursor start and at the bounds might remove much of both the calibration failure and the format split, but no claim tests this.

In plain language: this exploratory study looked at one open dataset of a short gambling game played on phones, in which players rated their happiness twelve times per play. Each "person" is really a device. It asked whether a model that learns from a device's own first few ratings predicts the next rating better than a model that only knows the average player. In this exploratory look at one dataset, it appeared to, and the gain grew with more ratings. The main result should be read as "knowing how someone uses the rating slider helps predict their next slider position". It does not tell us that the model has learned how this person's mood reacts to wins and losses, and it does not tell us whether the model's stated uncertainty is right, because the way people use the slider breaks the calibration checks.

Claim: [C1]
Hypothesis: part of H's gain over P depends on the order of the ratings within a play, beyond each device's level and spread.
If correct: the retained share, defined as the pooled gain of H over P on order-shuffled data divided by the pooled gain on the original data, has a device-cluster bootstrap interval whose upper bound lies below ninety percent, and the original gain interval lies above zero. The threshold sits between full retention and the share that I alone carries here (0.8354 (differs from the re-derivation)), which is roughly what would remain if all of H's gain beyond I needed the order.
If wrong: the lower bound of the retained-share interval lies at or above ninety-five percent, which would point to response style or a stable level only. A retained-share interval between these two thresholds is inconclusive, and so is a result in which the original gain interval reaches zero, which would instead refute the primary hypothesis.
Route: holdout
Design: the locked holdout part of the GBE data, same hash split and frozen model code. The shuffle permutes only the twelve ratings within each play, uniformly at random, and leaves the task events, the cursor start and the trial positions in place. It uses the numpy default generator with seed thirty-three, in a stream used only for the shuffle, and the permuted data are scored by both P and H. At least as many test devices as here (14171 (differs from the re-derivation)). The retained-share interval comes from the same device-cluster bootstrap and widening rule, with both gains computed on the same resampled devices.

Claim: [C3]
Hypothesis: the gain of H over P grows with the number of ratings seen, also with the target fixed at the last rating.
If correct: both slopes have interval lower bounds above zero in the holdout, with P's own score flat over k.
If wrong: the fixed-target slope interval includes zero or lies below it, so the growth is position-confounded.
Route: holdout
Design: the locked holdout part, same model fits and slope definitions. At least as many test devices as here (14171 (differs from the re-derivation)), with widened bootstrap intervals and the same correction.

Claim: [C4]
Hypothesis: a design-version difference in the gain remains within each rating format.
If correct: within integer-only and within non-integer plays, the older design versions gain more, with per-group intervals that do not overlap.
If wrong: within each format the per-group intervals overlap, so the pooled group difference is format composition.
Route: holdout
Design: the locked holdout part, split by design-version group and rating format with the format rule fixed in advance. Per-cell intervals and a Q test per format, each cell with at least as many devices as the matching cell in this split.

Claim: [C7]
Hypothesis: H is calibrated within the card's bounds once cursor-start and bound ratings are modelled as point masses.
If correct: under a mixed predictive with point masses and randomised PIT, the calibration verdicts hold at every k.
If wrong: the verdicts fail at one or more k with the point masses modelled, which would point to real miscalibration of the predictive spread.
If inconclusive at any k, with no fail: no resolution, and the share of k values per verdict is reported.
Route: holdout
Design: the locked holdout part, with the point-mass predictive written into a new frozen plan before the holdout is opened. Same equivalence bounds and intersection-union rule, and at least as many test devices as here (14171 (differs from the re-derivation)).

<!-- the runner appends everything below -->

## Appendix: provenance (generated by the runner)

### Numbers

| Number | Value | Run | Script sha256 | Environment | Inputs sha256 | Tag |
|---|---|---|---|---|---|---|
| clim_minus_p_pooled | 0.0640491042604291 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| cond_H_fail_cells | 18.0 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| em_start_maxdiff_h1 | 3.1974793828326575e-05 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| em_start_maxdiff_ll | 0.00015262197963039625 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| falsification_stat | 0.6401645523304841 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| ft_h_slope | 0.04895951237225532 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| ft_h_slope_ci_high | 0.051425147108168826 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| ft_h_slope_ci_low | 0.046523279214280656 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| gain_dev_median | 0.46293657962381213 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| gain_dev_pos_share | 0.8604191659021946 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| gain_dev_q10 | -0.06305652797552173 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| gain_dev_q90 | 1.5556194070047424 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| h1_gain_ci_high | 0.6401645523304841 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h1_gain_ci_low | 0.6173282618671423 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h1_gain_dv12 | 0.744772885367997 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| h1_gain_dv12_ci_high | 0.7651739705424415 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h1_gain_dv12_ci_low | 0.7227066824325765 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h1_gain_dv35 | 0.5657454600922956 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| h1_gain_dv35_ci_high | 0.5786981316223185 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h1_gain_dv35_ci_low | 0.5526267626340171 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h1_gain_k1 | 0.443556830918723 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| h1_gain_k11 | 0.7391561096026784 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| h1_het_Q | 193.39811981525514 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h1_het_p_adj | 1.1525466847240464e-43 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| h1_p | 0.0005 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h2_gain_slope | 0.025716111007032742 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| h2_p_adj | 0.0005 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h2_slope_ci_high | 0.02750193956866308 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h2_slope_ci_low | 0.0238311088336727 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h3_np0_ci_high | -1.7727523842957889 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h3_np0_ci_low | -1.9186015103907355 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h3_np0_gain | -1.8451592418662164 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| h5_H_cov90_maxdev | 0.023491637851951186 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| h5_H_cov90_pooled | 0.8865673173767168 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| h5_H_fails_count | 1.0 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h5_H_holds_count | 1.0 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h5_H_verdict_all | -1.0 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h5_H_verdict_dv12 | -1.0 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h5_H_verdict_dv35 | -1.0 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h5_approx_flag | 1.0 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| h6_P_verdict_all | -1.0 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| h_dev_cov90_low_expected | 0.01853476119999998 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| h_dev_cov90_low_share | 0.05906428621833321 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| n3_k0_cov50 | 0.1778985251570108 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| n3_k0_cov90 | 0.5467504057582386 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| n3_k0_pit_bin1 | 0.2284242467010091 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| n3_k0_pit_bin10 | 0.32411262437372096 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| n3_k0_verdict | -1.0 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| n_r9_excl_dv12 | 2460.0 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| n_r9_excl_dv35 | 5564.0 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| n_test | 14171.0 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| null_perm_gain_ci_high | -1.0957746412794773 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| null_perm_gain_ci_low | -1.1656503765559991 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| null_perm_gain_pooled | -1.130282778952466 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| null_perm_minus_c_pooled | -1.194331883212895 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| null_perm_minus_ppos_pooled | -1.1311479248006455 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| p_logscore_k1 | -4.2205512342634295 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| p_logscore_k5 | -4.198648297770099 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| p_logscore_k6 | -4.198843314372624 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| ppos_minus_p_pooled | 0.0008651458481794171 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| rob_cursor_gain_pooled | 0.6444865573782634 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| rob_dv35_only_gain_pooled | 0.5630627205613817 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| rob_fmt_int_gain_dv12 | 0.9173911150427333 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| rob_fmt_int_gain_dv35 | 0.8212988349302827 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| rob_fmt_int_gain_pooled | 0.8653354881147423 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| rob_fmt_nonint_gain_dv12 | 0.5003347826790988 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| rob_fmt_nonint_gain_dv35 | 0.41108135707682697 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| rob_fmt_nonint_gain_pooled | 0.4347821318352926 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| rob_logitnormal_gain_pooled | 0.9125908993778047 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| rob_pitx_H_lt05 | 0.06681949747251932 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| rob_pitx_P_gt95 | 0.08287667108274117 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| rob_r9_gain_dv12 | 0.9917865363905656 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| rob_r9_gain_dv12_ci_high | 1.0246446769322375 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| rob_r9_gain_dv12_ci_low | 0.9587173929629279 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| rob_r9_gain_dv35 | 0.7783472902679983 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| rob_r9_gain_dv35_ci_high | 0.8037867119505507 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| rob_r9_gain_dv35_ci_low | 0.7520198373912969 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| rob_r9_label | 0.0 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | none |
| rob_r9_rel_shrink_dv12 | -0.3316630557791018 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| rob_r9_rel_shrink_dv35 | -0.3757906075658457 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| rob_share_at_cursor_dv12 | 0.23111066613269257 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| rob_share_at_cursor_dv35 | 0.21207003014783335 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| rob_share_end_ratings | 0.075506315715193 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| rob_tp1_gain_pooled | 0.6278217712694082 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| share_IT_ci_high | 0.8815375241521793 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| share_IT_ci_low | 0.870726951657451 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| share_IT_pooled | 0.8764110599439432 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |
| share_I_ci_high | 0.8417679941143464 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| share_I_ci_low | 0.8286170551023005 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | not re-derived |
| share_I_pooled | 0.8354048376651356 | r20261116141002-5f22eb | ebfa09b887c97403 | 9fa7c9357c55ba7a | d3ba537b544d741b | differs from the re-derivation |

### Carried tags (D-037: labelled where cited, a tagged primary number supports no claim)

- clim_minus_p_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- cond_H_all_hold (run r20261116141002-5f22eb): not re-derived
- cond_H_fail_cells (run r20261116141002-5f22eb): not re-derived
- falsification_stat (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k1 (run r20261116141002-5f22eb): differs from the re-derivation
- ft_h_gain_k10 (run r20261116141002-5f22eb): differs from the re-derivation
- ft_h_gain_k10_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k10_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k1_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k1_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k2 (run r20261116141002-5f22eb): differs from the re-derivation
- ft_h_gain_k2_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k2_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k3 (run r20261116141002-5f22eb): differs from the re-derivation
- ft_h_gain_k3_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k3_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k4 (run r20261116141002-5f22eb): differs from the re-derivation
- ft_h_gain_k4_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k4_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k5 (run r20261116141002-5f22eb): differs from the re-derivation
- ft_h_gain_k5_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k5_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k6 (run r20261116141002-5f22eb): differs from the re-derivation
- ft_h_gain_k6_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k6_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k7 (run r20261116141002-5f22eb): differs from the re-derivation
- ft_h_gain_k7_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k7_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k8 (run r20261116141002-5f22eb): differs from the re-derivation
- ft_h_gain_k8_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k8_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k9 (run r20261116141002-5f22eb): differs from the re-derivation
- ft_h_gain_k9_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_k9_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_h_gain_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- ft_h_slope (run r20261116141002-5f22eb): differs from the re-derivation
- ft_h_slope_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_h_slope_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_i_gain_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_i_gain_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_i_gain_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- ft_it_gain_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_it_gain_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_it_gain_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- ft_itr_gain_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_itr_gain_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_itr_gain_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- ft_n3_gain_ci_high (run r20261116141002-5f22eb): not re-derived
- ft_n3_gain_ci_low (run r20261116141002-5f22eb): not re-derived
- ft_n3_gain_k0 (run r20261116141002-5f22eb): differs from the re-derivation
- ft_n3_gain_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- gain_dev_median (run r20261116141002-5f22eb): differs from the re-derivation
- gain_dev_pos_share (run r20261116141002-5f22eb): differs from the re-derivation
- gain_dev_q10 (run r20261116141002-5f22eb): differs from the re-derivation
- gain_dev_q90 (run r20261116141002-5f22eb): differs from the re-derivation
- h1_gain_ci_high (run r20261116141002-5f22eb): not re-derived
- h1_gain_ci_low (run r20261116141002-5f22eb): not re-derived
- h1_gain_dv12 (run r20261116141002-5f22eb): differs from the re-derivation
- h1_gain_dv12_ci_high (run r20261116141002-5f22eb): not re-derived
- h1_gain_dv12_ci_low (run r20261116141002-5f22eb): not re-derived
- h1_gain_dv35 (run r20261116141002-5f22eb): differs from the re-derivation
- h1_gain_dv35_ci_high (run r20261116141002-5f22eb): not re-derived
- h1_gain_dv35_ci_low (run r20261116141002-5f22eb): not re-derived
- h1_gain_k1 (run r20261116141002-5f22eb): differs from the re-derivation
- h1_gain_k10 (run r20261116141002-5f22eb): differs from the re-derivation
- h1_gain_k10_ci_high (run r20261116141002-5f22eb): not re-derived
- h1_gain_k10_ci_low (run r20261116141002-5f22eb): not re-derived
- h1_gain_k11 (run r20261116141002-5f22eb): differs from the re-derivation
- h1_gain_k11_ci_high (run r20261116141002-5f22eb): not re-derived
- h1_gain_k11_ci_low (run r20261116141002-5f22eb): not re-derived
- h1_gain_k1_ci_high (run r20261116141002-5f22eb): not re-derived
- h1_gain_k1_ci_low (run r20261116141002-5f22eb): not re-derived
- h1_gain_k2 (run r20261116141002-5f22eb): differs from the re-derivation
- h1_gain_k2_ci_high (run r20261116141002-5f22eb): not re-derived
- h1_gain_k2_ci_low (run r20261116141002-5f22eb): not re-derived
- h1_gain_k3 (run r20261116141002-5f22eb): differs from the re-derivation
- h1_gain_k3_ci_high (run r20261116141002-5f22eb): not re-derived
- h1_gain_k3_ci_low (run r20261116141002-5f22eb): not re-derived
- h1_gain_k4 (run r20261116141002-5f22eb): differs from the re-derivation
- h1_gain_k4_ci_high (run r20261116141002-5f22eb): not re-derived
- h1_gain_k4_ci_low (run r20261116141002-5f22eb): not re-derived
- h1_gain_k5 (run r20261116141002-5f22eb): differs from the re-derivation
- h1_gain_k5_ci_high (run r20261116141002-5f22eb): not re-derived
- h1_gain_k5_ci_low (run r20261116141002-5f22eb): not re-derived
- h1_gain_k6 (run r20261116141002-5f22eb): differs from the re-derivation
- h1_gain_k6_ci_high (run r20261116141002-5f22eb): not re-derived
- h1_gain_k6_ci_low (run r20261116141002-5f22eb): not re-derived
- h1_gain_k7 (run r20261116141002-5f22eb): differs from the re-derivation
- h1_gain_k7_ci_high (run r20261116141002-5f22eb): not re-derived
- h1_gain_k7_ci_low (run r20261116141002-5f22eb): not re-derived
- h1_gain_k8 (run r20261116141002-5f22eb): differs from the re-derivation
- h1_gain_k8_ci_high (run r20261116141002-5f22eb): not re-derived
- h1_gain_k8_ci_low (run r20261116141002-5f22eb): not re-derived
- h1_gain_k9 (run r20261116141002-5f22eb): differs from the re-derivation
- h1_gain_k9_ci_high (run r20261116141002-5f22eb): not re-derived
- h1_gain_k9_ci_low (run r20261116141002-5f22eb): not re-derived
- h1_gain_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- h1_het_Q (run r20261116141002-5f22eb): not re-derived
- h1_het_p (run r20261116141002-5f22eb): not re-derived
- h1_p (run r20261116141002-5f22eb): not re-derived
- h1_p_adj (run r20261116141002-5f22eb): not re-derived
- h2_gain_slope (run r20261116141002-5f22eb): differs from the re-derivation
- h2_p (run r20261116141002-5f22eb): not re-derived
- h2_p_adj (run r20261116141002-5f22eb): not re-derived
- h2_slope_ci_high (run r20261116141002-5f22eb): not re-derived
- h2_slope_ci_low (run r20261116141002-5f22eb): not re-derived
- h3_np0_ci_high (run r20261116141002-5f22eb): not re-derived
- h3_np0_ci_low (run r20261116141002-5f22eb): not re-derived
- h3_np0_gain (run r20261116141002-5f22eb): differs from the re-derivation
- h3_p (run r20261116141002-5f22eb): not re-derived
- h3_p_adj (run r20261116141002-5f22eb): not re-derived
- h4_hn_ci_high (run r20261116141002-5f22eb): not re-derived
- h4_hn_ci_low (run r20261116141002-5f22eb): not re-derived
- h4_hn_gain_k1to5 (run r20261116141002-5f22eb): differs from the re-derivation
- h4_p (run r20261116141002-5f22eb): not re-derived
- h4_p_adj (run r20261116141002-5f22eb): not re-derived
- h5_H_cov90_maxdev (run r20261116141002-5f22eb): differs from the re-derivation
- h5_H_fails_count (run r20261116141002-5f22eb): not re-derived
- h5_H_holds_count (run r20261116141002-5f22eb): not re-derived
- h5_H_verdict_all (run r20261116141002-5f22eb): not re-derived
- h5_H_verdict_dv12 (run r20261116141002-5f22eb): not re-derived
- h5_H_verdict_dv35 (run r20261116141002-5f22eb): not re-derived
- h6_P_holds_count (run r20261116141002-5f22eb): not re-derived
- h6_P_verdict_all (run r20261116141002-5f22eb): not re-derived
- h7_hit_gain_ci_high (run r20261116141002-5f22eb): not re-derived
- h7_hit_gain_ci_low (run r20261116141002-5f22eb): not re-derived
- h7_hit_gain_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- h7_p (run r20261116141002-5f22eb): not re-derived
- h7_p_adj (run r20261116141002-5f22eb): not re-derived
- h8_itr_gain_ci_high (run r20261116141002-5f22eb): not re-derived
- h8_itr_gain_ci_low (run r20261116141002-5f22eb): not re-derived
- h8_itr_gain_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- h8_p (run r20261116141002-5f22eb): not re-derived
- h8_p_adj (run r20261116141002-5f22eb): not re-derived
- h_dev_cov90_low_share (run r20261116141002-5f22eb): differs from the re-derivation
- n10_crossover_k (run r20261116141002-5f22eb): not re-derived
- n1_crossover_k (run r20261116141002-5f22eb): not re-derived
- n3_crossover_k (run r20261116141002-5f22eb): not re-derived
- n3_k0_cov50 (run r20261116141002-5f22eb): differs from the re-derivation
- n3_k0_cov90 (run r20261116141002-5f22eb): differs from the re-derivation
- n3_k0_cov90_ci_high (run r20261116141002-5f22eb): not re-derived
- n3_k0_cov90_ci_low (run r20261116141002-5f22eb): not re-derived
- n3_k0_pit_bin1 (run r20261116141002-5f22eb): differs from the re-derivation
- n3_k0_pit_bin10 (run r20261116141002-5f22eb): differs from the re-derivation
- n3_k0_verdict (run r20261116141002-5f22eb): not re-derived
- n_excluded_play (run r20261116141002-5f22eb): differs from the re-derivation
- n_first_tp_gt1 (run r20261116141002-5f22eb): differs from the re-derivation
- n_k_ft_agree (run r20261116141002-5f22eb): not re-derived
- n_k_hp_excl0 (run r20261116141002-5f22eb): not re-derived
- n_k_share_I_above08 (run r20261116141002-5f22eb): not re-derived
- n_r9_excl_dv12 (run r20261116141002-5f22eb): differs from the re-derivation
- n_r9_excl_dv35 (run r20261116141002-5f22eb): differs from the re-derivation
- n_refits (run r20261116141002-5f22eb): not re-derived
- n_test (run r20261116141002-5f22eb): differs from the re-derivation
- n_test_dv12 (run r20261116141002-5f22eb): differs from the re-derivation
- n_test_dv35 (run r20261116141002-5f22eb): differs from the re-derivation
- n_test_tp1 (run r20261116141002-5f22eb): differs from the re-derivation
- n_train (run r20261116141002-5f22eb): differs from the re-derivation
- n_valid_age_1to6 (run r20261116141002-5f22eb): differs from the re-derivation
- n_valid_explore (run r20261116141002-5f22eb): differs from the re-derivation
- null_perm_gain_ci_high (run r20261116141002-5f22eb): not re-derived
- null_perm_gain_ci_low (run r20261116141002-5f22eb): not re-derived
- null_perm_gain_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- null_perm_minus_c_ci_high (run r20261116141002-5f22eb): not re-derived
- null_perm_minus_c_ci_low (run r20261116141002-5f22eb): not re-derived
- null_perm_minus_c_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- null_perm_minus_ppos_ci_high (run r20261116141002-5f22eb): not re-derived
- null_perm_minus_ppos_ci_low (run r20261116141002-5f22eb): not re-derived
- null_perm_minus_ppos_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- p_ft_logscore (run r20261116141002-5f22eb): differs from the re-derivation
- p_k0_verdict (run r20261116141002-5f22eb): not re-derived
- p_logscore_k0 (run r20261116141002-5f22eb): differs from the re-derivation
- p_logscore_k10 (run r20261116141002-5f22eb): differs from the re-derivation
- p_logscore_k11 (run r20261116141002-5f22eb): differs from the re-derivation
- p_logscore_k2 (run r20261116141002-5f22eb): differs from the re-derivation
- p_logscore_k3 (run r20261116141002-5f22eb): differs from the re-derivation
- p_logscore_k4 (run r20261116141002-5f22eb): differs from the re-derivation
- p_logscore_k7 (run r20261116141002-5f22eb): differs from the re-derivation
- p_logscore_k8 (run r20261116141002-5f22eb): differs from the re-derivation
- p_logscore_k9 (run r20261116141002-5f22eb): differs from the re-derivation
- rob_cursor_gain_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- rob_dv35_only_gain_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- rob_logitnormal_gain_pooled (run r20261116141002-5f22eb): not re-derived
- rob_r9_gain_dv12 (run r20261116141002-5f22eb): differs from the re-derivation
- rob_r9_gain_dv12_ci_high (run r20261116141002-5f22eb): differs from the re-derivation
- rob_r9_gain_dv35 (run r20261116141002-5f22eb): differs from the re-derivation
- rob_r9_gain_dv35_ci_high (run r20261116141002-5f22eb): differs from the re-derivation
- rob_r9_gain_dv35_ci_low (run r20261116141002-5f22eb): differs from the re-derivation
- rob_r9_rel_shrink_dv12 (run r20261116141002-5f22eb): differs from the re-derivation
- rob_r9_rel_shrink_dv35 (run r20261116141002-5f22eb): differs from the re-derivation
- rob_r9_share_I_dv12 (run r20261116141002-5f22eb): not re-derived
- rob_r9_share_I_dv35 (run r20261116141002-5f22eb): differs from the re-derivation
- rob_share_at_cursor_dv12 (run r20261116141002-5f22eb): differs from the re-derivation
- rob_share_at_cursor_dv35 (run r20261116141002-5f22eb): differs from the re-derivation
- rob_share_end_ratings (run r20261116141002-5f22eb): differs from the re-derivation
- rob_tp1_gain_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- s_reward (run r20261116141002-5f22eb): differs from the re-derivation
- shareI_het_p (run r20261116141002-5f22eb): not re-derived
- share_ITR_ci_high (run r20261116141002-5f22eb): not re-derived
- share_ITR_ci_low (run r20261116141002-5f22eb): not re-derived
- share_ITR_pooled (run r20261116141002-5f22eb): not re-derived
- share_IT_ci_high (run r20261116141002-5f22eb): not re-derived
- share_IT_ci_low (run r20261116141002-5f22eb): not re-derived
- share_IT_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- share_I_ci_high (run r20261116141002-5f22eb): not re-derived
- share_I_ci_low (run r20261116141002-5f22eb): not re-derived
- share_I_dv12 (run r20261116141002-5f22eb): differs from the re-derivation
- share_I_dv35 (run r20261116141002-5f22eb): differs from the re-derivation
- share_I_pooled (run r20261116141002-5f22eb): differs from the re-derivation
- width_ratio_ft (run r20261116141002-5f22eb): not re-derived
- width_ratio_h1 (run r20261116141002-5f22eb): not re-derived
- width_ratio_h2 (run r20261116141002-5f22eb): not re-derived
- width_ratio_h3 (run r20261116141002-5f22eb): not re-derived
- width_ratio_h4 (run r20261116141002-5f22eb): not re-derived
- width_ratio_h7 (run r20261116141002-5f22eb): not re-derived
- width_ratio_h8 (run r20261116141002-5f22eb): not re-derived
- width_ratio_share_I (run r20261116141002-5f22eb): not re-derived
- width_ratio_share_IT (run r20261116141002-5f22eb): not re-derived

Re-derivation attempts:

- re-derivation record 2227 of run r20261114120224-5b9cc0: 89 differ, 129 not re-derived (an earlier result, not the main one)
- re-derivation record 2260 of run r20261116141002-5f22eb: 89 differ, 129 not re-derived
- re-derivation record 2290 of run r20261116141002-5f22eb: 90 differ, 128 not re-derived
- re-derivation record 2404 of run r20261116141002-5f22eb: 0 differ, 128 not re-derived
- re-derivation record 2421 of run r20261116141002-5f22eb: 0 differ, 134 not re-derived
- re-derivation record 2436 of run r20261116141002-5f22eb: 0 differ, 127 not re-derived
- re-derivation record 2501 of run r20261116141002-5f22eb: 0 differ, 141 not re-derived

### Claims

| Claim | Strength | Rule | Numbers | Not re-derived | Tagged numbers |
|---|---|---|---|---|---|
| C1 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261116141002-5f22eb:h1_gain_ci_low, r20261116141002-5f22eb:h1_gain_ci_high, r20261116141002-5f22eb:falsification_stat, r20261116141002-5f22eb:h1_p, r20261116141002-5f22eb:h1_gain_k1, r20261116141002-5f22eb:h1_gain_k11, r20261116141002-5f22eb:em_start_maxdiff_h1, r20261116141002-5f22eb:share_I_pooled, r20261116141002-5f22eb:share_I_ci_low, r20261116141002-5f22eb:share_I_ci_high, r20261116141002-5f22eb:share_IT_pooled, r20261116141002-5f22eb:share_IT_ci_low, r20261116141002-5f22eb:share_IT_ci_high, r20261116141002-5f22eb:n_test | r20261116141002-5f22eb:h1_gain_ci_low, r20261116141002-5f22eb:h1_gain_ci_high, r20261116141002-5f22eb:falsification_stat, r20261116141002-5f22eb:h1_p, r20261116141002-5f22eb:h1_gain_k1, r20261116141002-5f22eb:h1_gain_k11, r20261116141002-5f22eb:em_start_maxdiff_h1, r20261116141002-5f22eb:share_I_pooled, r20261116141002-5f22eb:share_I_ci_low, r20261116141002-5f22eb:share_I_ci_high, r20261116141002-5f22eb:share_IT_pooled, r20261116141002-5f22eb:share_IT_ci_low, r20261116141002-5f22eb:share_IT_ci_high, r20261116141002-5f22eb:n_test | h1_gain_ci_low (not re-derived), h1_gain_ci_high (not re-derived), falsification_stat (not re-derived), h1_p (not re-derived), h1_gain_k1 (differs from the re-derivation), h1_gain_k11 (differs from the re-derivation), share_I_pooled (differs from the re-derivation), share_I_ci_low (not re-derived), share_I_ci_high (not re-derived), share_IT_pooled (differs from the re-derivation), share_IT_ci_low (not re-derived), share_IT_ci_high (not re-derived), n_test (differs from the re-derivation) |
| C10 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261116141002-5f22eb:rob_tp1_gain_pooled, r20261116141002-5f22eb:rob_dv35_only_gain_pooled, r20261116141002-5f22eb:h1_gain_dv35, r20261116141002-5f22eb:rob_cursor_gain_pooled, r20261116141002-5f22eb:rob_logitnormal_gain_pooled, r20261116141002-5f22eb:em_start_maxdiff_h1, r20261116141002-5f22eb:em_start_maxdiff_ll | r20261116141002-5f22eb:rob_tp1_gain_pooled, r20261116141002-5f22eb:rob_dv35_only_gain_pooled, r20261116141002-5f22eb:h1_gain_dv35, r20261116141002-5f22eb:rob_cursor_gain_pooled, r20261116141002-5f22eb:rob_logitnormal_gain_pooled, r20261116141002-5f22eb:em_start_maxdiff_h1, r20261116141002-5f22eb:em_start_maxdiff_ll | rob_tp1_gain_pooled (differs from the re-derivation), rob_dv35_only_gain_pooled (differs from the re-derivation), h1_gain_dv35 (differs from the re-derivation), rob_cursor_gain_pooled (differs from the re-derivation), rob_logitnormal_gain_pooled (not re-derived) |
| C4 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261116141002-5f22eb:h1_gain_dv12, r20261116141002-5f22eb:h1_gain_dv12_ci_low, r20261116141002-5f22eb:h1_gain_dv12_ci_high, r20261116141002-5f22eb:h1_gain_dv35, r20261116141002-5f22eb:h1_gain_dv35_ci_low, r20261116141002-5f22eb:h1_gain_dv35_ci_high, r20261116141002-5f22eb:h1_het_Q, r20261116141002-5f22eb:h1_het_p_adj, r20261116141002-5f22eb:rob_r9_gain_dv12_ci_low, r20261116141002-5f22eb:rob_r9_gain_dv35_ci_high, r20261116141002-5f22eb:rob_fmt_int_gain_pooled, r20261116141002-5f22eb:rob_fmt_nonint_gain_pooled, r20261116141002-5f22eb:rob_fmt_int_gain_dv12, r20261116141002-5f22eb:rob_fmt_int_gain_dv35, r20261116141002-5f22eb:rob_fmt_nonint_gain_dv12, r20261116141002-5f22eb:rob_fmt_nonint_gain_dv35 | r20261116141002-5f22eb:h1_gain_dv12, r20261116141002-5f22eb:h1_gain_dv12_ci_low, r20261116141002-5f22eb:h1_gain_dv12_ci_high, r20261116141002-5f22eb:h1_gain_dv35, r20261116141002-5f22eb:h1_gain_dv35_ci_low, r20261116141002-5f22eb:h1_gain_dv35_ci_high, r20261116141002-5f22eb:h1_het_Q, r20261116141002-5f22eb:h1_het_p_adj, r20261116141002-5f22eb:rob_r9_gain_dv12_ci_low, r20261116141002-5f22eb:rob_r9_gain_dv35_ci_high, r20261116141002-5f22eb:rob_fmt_int_gain_pooled, r20261116141002-5f22eb:rob_fmt_nonint_gain_pooled, r20261116141002-5f22eb:rob_fmt_int_gain_dv12, r20261116141002-5f22eb:rob_fmt_int_gain_dv35, r20261116141002-5f22eb:rob_fmt_nonint_gain_dv12, r20261116141002-5f22eb:rob_fmt_nonint_gain_dv35 | h1_gain_dv12 (differs from the re-derivation), h1_gain_dv12_ci_low (not re-derived), h1_gain_dv12_ci_high (not re-derived), h1_gain_dv35 (differs from the re-derivation), h1_gain_dv35_ci_low (not re-derived), h1_gain_dv35_ci_high (not re-derived), h1_het_Q (not re-derived), rob_r9_gain_dv35_ci_high (differs from the re-derivation) |
| C3 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261116141002-5f22eb:h2_gain_slope, r20261116141002-5f22eb:h2_slope_ci_low, r20261116141002-5f22eb:h2_slope_ci_high, r20261116141002-5f22eb:h2_p_adj, r20261116141002-5f22eb:ft_h_slope, r20261116141002-5f22eb:ft_h_slope_ci_low, r20261116141002-5f22eb:ft_h_slope_ci_high, r20261116141002-5f22eb:p_logscore_k1, r20261116141002-5f22eb:p_logscore_k5, r20261116141002-5f22eb:p_logscore_k6 | r20261116141002-5f22eb:h2_gain_slope, r20261116141002-5f22eb:h2_slope_ci_low, r20261116141002-5f22eb:h2_slope_ci_high, r20261116141002-5f22eb:h2_p_adj, r20261116141002-5f22eb:ft_h_slope, r20261116141002-5f22eb:ft_h_slope_ci_low, r20261116141002-5f22eb:ft_h_slope_ci_high, r20261116141002-5f22eb:p_logscore_k1, r20261116141002-5f22eb:p_logscore_k5, r20261116141002-5f22eb:p_logscore_k6 | h2_gain_slope (differs from the re-derivation), h2_slope_ci_low (not re-derived), h2_slope_ci_high (not re-derived), h2_p_adj (not re-derived), ft_h_slope (differs from the re-derivation), ft_h_slope_ci_low (not re-derived), ft_h_slope_ci_high (not re-derived) |
| C7 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261116141002-5f22eb:h5_approx_flag, r20261116141002-5f22eb:h5_H_cov90_pooled, r20261116141002-5f22eb:h5_H_cov90_maxdev, r20261116141002-5f22eb:h5_H_verdict_all, r20261116141002-5f22eb:h5_H_holds_count, r20261116141002-5f22eb:h5_H_fails_count, r20261116141002-5f22eb:h5_H_verdict_dv12, r20261116141002-5f22eb:h5_H_verdict_dv35, r20261116141002-5f22eb:h6_P_verdict_all, r20261116141002-5f22eb:cond_H_fail_cells, r20261116141002-5f22eb:rob_share_at_cursor_dv12, r20261116141002-5f22eb:rob_share_at_cursor_dv35, r20261116141002-5f22eb:rob_share_end_ratings, r20261116141002-5f22eb:rob_pitx_H_lt05, r20261116141002-5f22eb:rob_pitx_P_gt95 | r20261116141002-5f22eb:h5_approx_flag, r20261116141002-5f22eb:h5_H_cov90_pooled, r20261116141002-5f22eb:h5_H_cov90_maxdev, r20261116141002-5f22eb:h5_H_verdict_all, r20261116141002-5f22eb:h5_H_holds_count, r20261116141002-5f22eb:h5_H_fails_count, r20261116141002-5f22eb:h5_H_verdict_dv12, r20261116141002-5f22eb:h5_H_verdict_dv35, r20261116141002-5f22eb:h6_P_verdict_all, r20261116141002-5f22eb:cond_H_fail_cells, r20261116141002-5f22eb:rob_share_at_cursor_dv12, r20261116141002-5f22eb:rob_share_at_cursor_dv35, r20261116141002-5f22eb:rob_share_end_ratings, r20261116141002-5f22eb:rob_pitx_H_lt05, r20261116141002-5f22eb:rob_pitx_P_gt95 | h5_H_cov90_maxdev (differs from the re-derivation), h5_H_verdict_all (not re-derived), h5_H_holds_count (not re-derived), h5_H_fails_count (not re-derived), h5_H_verdict_dv12 (not re-derived), h5_H_verdict_dv35 (not re-derived), h6_P_verdict_all (not re-derived), cond_H_fail_cells (not re-derived), rob_share_at_cursor_dv12 (differs from the re-derivation), rob_share_at_cursor_dv35 (differs from the re-derivation), rob_share_end_ratings (differs from the re-derivation) |
| C2 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261116141002-5f22eb:clim_minus_p_pooled, r20261116141002-5f22eb:ppos_minus_p_pooled, r20261116141002-5f22eb:h1_gain_ci_low, r20261116141002-5f22eb:h1_gain_ci_high, r20261116141002-5f22eb:p_logscore_k1 | r20261116141002-5f22eb:clim_minus_p_pooled, r20261116141002-5f22eb:ppos_minus_p_pooled, r20261116141002-5f22eb:h1_gain_ci_low, r20261116141002-5f22eb:h1_gain_ci_high, r20261116141002-5f22eb:p_logscore_k1 | clim_minus_p_pooled (differs from the re-derivation), h1_gain_ci_low (not re-derived), h1_gain_ci_high (not re-derived) |
| C5 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261116141002-5f22eb:rob_r9_gain_dv12, r20261116141002-5f22eb:rob_r9_gain_dv12_ci_low, r20261116141002-5f22eb:rob_r9_gain_dv12_ci_high, r20261116141002-5f22eb:rob_r9_gain_dv35, r20261116141002-5f22eb:rob_r9_gain_dv35_ci_low, r20261116141002-5f22eb:rob_r9_gain_dv35_ci_high, r20261116141002-5f22eb:rob_r9_rel_shrink_dv12, r20261116141002-5f22eb:rob_r9_rel_shrink_dv35, r20261116141002-5f22eb:rob_r9_label, r20261116141002-5f22eb:n_r9_excl_dv12, r20261116141002-5f22eb:n_r9_excl_dv35 | r20261116141002-5f22eb:rob_r9_gain_dv12, r20261116141002-5f22eb:rob_r9_gain_dv12_ci_low, r20261116141002-5f22eb:rob_r9_gain_dv12_ci_high, r20261116141002-5f22eb:rob_r9_gain_dv35, r20261116141002-5f22eb:rob_r9_gain_dv35_ci_low, r20261116141002-5f22eb:rob_r9_gain_dv35_ci_high, r20261116141002-5f22eb:rob_r9_rel_shrink_dv12, r20261116141002-5f22eb:rob_r9_rel_shrink_dv35, r20261116141002-5f22eb:rob_r9_label, r20261116141002-5f22eb:n_r9_excl_dv12, r20261116141002-5f22eb:n_r9_excl_dv35 | rob_r9_gain_dv12 (differs from the re-derivation), rob_r9_gain_dv12_ci_high (differs from the re-derivation), rob_r9_gain_dv35 (differs from the re-derivation), rob_r9_gain_dv35_ci_low (differs from the re-derivation), rob_r9_gain_dv35_ci_high (differs from the re-derivation), rob_r9_rel_shrink_dv12 (differs from the re-derivation), rob_r9_rel_shrink_dv35 (differs from the re-derivation), n_r9_excl_dv12 (differs from the re-derivation), n_r9_excl_dv35 (differs from the re-derivation) |
| C6 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261116141002-5f22eb:h3_np0_gain, r20261116141002-5f22eb:h3_np0_ci_low, r20261116141002-5f22eb:h3_np0_ci_high, r20261116141002-5f22eb:n3_k0_cov90, r20261116141002-5f22eb:n3_k0_cov50, r20261116141002-5f22eb:n3_k0_pit_bin1, r20261116141002-5f22eb:n3_k0_pit_bin10, r20261116141002-5f22eb:n3_k0_verdict, r20261116141002-5f22eb:h5_approx_flag | r20261116141002-5f22eb:h3_np0_gain, r20261116141002-5f22eb:h3_np0_ci_low, r20261116141002-5f22eb:h3_np0_ci_high, r20261116141002-5f22eb:n3_k0_cov90, r20261116141002-5f22eb:n3_k0_cov50, r20261116141002-5f22eb:n3_k0_pit_bin1, r20261116141002-5f22eb:n3_k0_pit_bin10, r20261116141002-5f22eb:n3_k0_verdict, r20261116141002-5f22eb:h5_approx_flag | h3_np0_gain (differs from the re-derivation), h3_np0_ci_low (not re-derived), h3_np0_ci_high (not re-derived), n3_k0_cov90 (differs from the re-derivation), n3_k0_cov50 (differs from the re-derivation), n3_k0_pit_bin1 (differs from the re-derivation), n3_k0_pit_bin10 (differs from the re-derivation), n3_k0_verdict (not re-derived) |
| C8 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261116141002-5f22eb:gain_dev_median, r20261116141002-5f22eb:gain_dev_q10, r20261116141002-5f22eb:gain_dev_q90, r20261116141002-5f22eb:gain_dev_pos_share, r20261116141002-5f22eb:h_dev_cov90_low_share, r20261116141002-5f22eb:h_dev_cov90_low_expected | r20261116141002-5f22eb:gain_dev_median, r20261116141002-5f22eb:gain_dev_q10, r20261116141002-5f22eb:gain_dev_q90, r20261116141002-5f22eb:gain_dev_pos_share, r20261116141002-5f22eb:h_dev_cov90_low_share, r20261116141002-5f22eb:h_dev_cov90_low_expected | gain_dev_median (differs from the re-derivation), gain_dev_q10 (differs from the re-derivation), gain_dev_q90 (differs from the re-derivation), gain_dev_pos_share (differs from the re-derivation), h_dev_cov90_low_share (differs from the re-derivation) |
| C9 | weak | min(proposed, weak): exploratory, cites numbers that were not re-derived | r20261116141002-5f22eb:null_perm_gain_pooled, r20261116141002-5f22eb:null_perm_gain_ci_low, r20261116141002-5f22eb:null_perm_gain_ci_high, r20261116141002-5f22eb:null_perm_minus_ppos_pooled, r20261116141002-5f22eb:null_perm_minus_c_pooled, r20261116141002-5f22eb:ppos_minus_p_pooled | r20261116141002-5f22eb:null_perm_gain_pooled, r20261116141002-5f22eb:null_perm_gain_ci_low, r20261116141002-5f22eb:null_perm_gain_ci_high, r20261116141002-5f22eb:null_perm_minus_ppos_pooled, r20261116141002-5f22eb:null_perm_minus_c_pooled, r20261116141002-5f22eb:ppos_minus_p_pooled | null_perm_gain_pooled (differs from the re-derivation), null_perm_gain_ci_low (not re-derived), null_perm_gain_ci_high (not re-derived), null_perm_minus_ppos_pooled (differs from the re-derivation), null_perm_minus_c_pooled (differs from the re-derivation) |

### Sources (verified: fetched, with a quote)

- [S1] Licence CC0 1.0 on Dryad doi:10.5061/dryad.prr4xgxkk. https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.prr4xgxkk. Quote: "license: CC0-1.0 (https://spdx.org/licenses/CC0-1.0.html)"
- [S2] 47,067 participants. https://datadryad.org/stash/dataset/doi:10.5061/dryad.prr4xgxkk. Quote: "Data were collected from 47,067 participants aged 18+ between March 8, 2013 and October 5, 2015."
- [S3] Prior work used the first play from each participant (Rutledge 2016). https://pmc.ncbi.nlm.nih.gov/articles/PMC4920952. Quote: "We analyzed the first play from each participant"
- [S4] What cards/B33.md:37 fixes about the B32 standard: R = 400 refits, prior refitted, 'lower-bound rule' named but not defined. cards/B33.md. Quote: "including the B32 width-ratio standard and refit-width check (400 replicates with the lower-bound rule, population prior refitted)"

### Deviations from the plan

- h2_p: 'Raw two-sided bootstrap p of h2_gain_slope = 2*min(share of width-ratio scaled replicates <= 0, share >= 0)' vs assumption_rule 'the bootstrap-SE z for the slopes h2_gain_slope and ft_h_slope': The plan contradicts itself here. The key-number definition (bootstrap p) is used for h2_p and goes into BH. The z-test p and its checks (skewness, finite share) are reported as chk_h2_slope_* and chk_ft_slope_*.
- rob_r9_rel_shrink_g: '1 - rob_r9_gain_g / h1_gain_g if h1_gain_g > 0, else 99': Factory rule: write NaN, never a sentinel, for an undefined number. The undefined case is written as NaN (None), and the label rule treats NaN as 'not defined'. rob_r9_label -9 and crossover 99 are kept, because the plan defines them as category codes.
- R2: 'hyperparameters refitted on dv 3-5 train devices': The plan gives no fit sample or start. I used the plan's fit-subsample rule restricted to dv3-5 train devices: min(6000, n), smallest sha256('b33-fit-v1:'+id). EM uses the profile start only, with at most 60 iterations.
- R3: logit-normal on Smithson-Verkuilen squeezed ratings; sigma grid '12 log-spaced values from 2 to 40 rating points': A grid in rating points does not fit the logit scale. For R3 the sigma grid and the start covariance are scaled by rho = SD(logit ratings)/SD(raw ratings) on the fit devices (rho is reported as chk_r3_rho). n for the squeeze is 12 * n_test ('number of scored ratings').
- R4: 'cursor start ... as a sixth mean term (random in H, fixed in I, I+T and I+T+RPE)': The plan's only R4 number is rob_cursor_gain_pooled (H minus P), so only P/H are refitted with 6 terms. The start covariance adds 1 for the cursor term, as for the reward terms. If any cursor value is non-finite, R4 is written as not estimable.
- Figures F1, F1b, F1c, F2, F3, F5 (curves over k): factoryplot requires the plotted n to equal n_inferential, and the inference is across test devices. A curve plots 12 points, so it cannot pass that check. Only per-device figures are drawn: F6 (per-device mean gain histogram) and F4 (PIT histograms for N(3) and P at k=0 and for H at k=1, y label 'Devices'), each with n = n_test. All curve values are in results.json and width_ratios.csv.
- Section 4.3 synthetic checks (no seed or procedure given): Seed 20261115 (script choice). The calibration verdicts use the fixed-prior bootstrap (B=2000, rng 33) of P at k=0 on data simulated from the fitted P. The I-share check fixes gamma at the modal grid point and makes only the intercept and noise vary.
- Exclusion counts: only 'tie' and 'first play not valid': Rows whose timesPlayed/designVersion arrays do not match the number of plays, or whose data field has no matrix structure, are counted in n_excluded_play. Separate counters are chk_cnt_len_mismatch and chk_cnt_structure_bad. If any valid first play has non-finite task events or choice codes outside 0/1, the script stops, because the plan is silent on this.
- Bootstrap of strata and per-group calibration (resampling unit not stated for S1, S3): Every subset statistic is resampled within its subset with a fresh rng(33). The plan says this for designVersion groups and R9. In refit replicates the subsets are resampled from the same replicate rng after the test draw. S1/S3 membership stays fixed from the main fit, in line with 'cut points fixed'. A stratum with fewer than 20 devices makes cond_H_* not estimable.
- Not specified: I-type EM starts, N(c) grid prior form, s_reward SD form: Implementation choices that do not depend on data: I-type starts are the pooled OLS at that gamma, with covariance diag(100,1,1,1,100) restricted to the random terms. The N(c) priors are normal log densities on the logit/log scale, evaluated at grid points. s_reward is the population SD (ddof 0) over all 30 trials.
- Section 1.2: 'Valid first play: matrix is 30x15, column 10 has exactly 12 finite values, all integers in 0 to 100' (and n_valid_explore: 'exactly 12 finite integer ratings 0..100'): Section 2.2 says 'non-integer ratings switch scoring to a normal censored at 0 and 100. Nothing else changes.' If the integer clause still applied, all non-integer plays would be excluded and the contingency could never take effect. So under the contingency the integer clause is dropped and the 0..100 range is kept. Under the integer scale, 1.2 applies as written.
- Section 2.2: 'Stage 5 contingency: non-integer ratings switch scoring' (no threshold given): The plan does not say how many non-integer plays trigger the switch. The script uses a fixed rule based only on the rating format, set before any fit and not on any result: more than 1% of otherwise valid first plays with a non-integer rating means the continuous scale. Otherwise the scale is integer and those plays are excluded per 1.2. The 1% cut-off is carried over from the first script.
- Section 2.2: 'Probabilities floored at 1e-12 before the log'; section 2.3 C: 'train empirical distribution over 0..100 with +0.5 added to every count'; R3 'mapped back to integer bins': Under the censored-normal contingency, ratings between 0 and 100 have densities, not bin probabilities. The script applies the same 1e-12 floor to the density. C becomes a mixed distribution: atoms at exactly 0 and 100 plus 101 interior bins [b-0.5, b+0.5), +0.5 per cell, uniform density inside a bin, so it is scored on the same footing as the censored normal. R3 is scored as the logit-normal density of the squeezed rating with the change-of-scale term. These are the closest versions of the planned rules on a continuous scale. They are used only if the contingency triggers.
- Section 4 item 3: synthetic checks 'Data simulated from the fitted model form': Under the contingency, the synthetic ratings are censored at 0 and 100 instead of rounded, and they are scored with the contingency scoring. That way the checks test the scoring code actually in use. Under the integer scale nothing changes.
- rob_r9_rel_shrink_dv12 / rob_r9_rel_shrink_dv35: "1 - rob_r9_gain / h1_gain if h1_gain > 0, else 99": Carried over from earlier rounds, not new in this round. The factory rules forbid sentinel values, so the script writes NaN (not estimable) where the plan says 99. The rob_r9_label logic treats the NaN the way the plan treats 99 (shrink undefined).
- Lab head default: "step 4 refits split over about 20 sandbox runs with R = 400 fixed": The runner does not resume a run that stops on its time budget; it counts the stop as a failure. So the refits now run in parallel worker processes inside one sandbox run. R = 400, the seeds 100000+b, the 15-iteration cap and the warm starts are unchanged, so this changes how the work is executed, not what is computed.
- rob_r9_rel_shrink_dv12 / rob_r9_rel_shrink_dv35: '1 - rob_r9_gain / h1_gain if h1_gain > 0, else 99': Carried unchanged from earlier rounds, not introduced in this fix. The factory rules forbid sentinel values, so the script writes NaN (not estimable) where the plan says 99. The label logic treats NaN as 'shrink undefined', as the plan intends.
- rob_r9_rel_shrink_dv12 / rob_r9_rel_shrink_dv35: "1 - rob_r9_gain / h1_gain if h1_gain > 0, else 99": This was carried over from earlier rounds and is not new in this round. The script writes NaN (recorded as not estimable) instead of the sentinel 99, because the factory rules forbid sentinel values in results. The R9 label logic treats a NaN shrink exactly as the plan treats 'undefined'.
- plan.md:28 "all integers in 0 to 100" (validity rule) together with plan.md:62 "non-integer ratings switch scoring to a normal censored at 0 and 100. Nothing else changes": Stage 5 deviation, recorded on the lab head's instruction (r20261114121621-e4eb79). The script uses a 1% rule that is not in the plan. If more than 1% of otherwise valid first plays have a non-integer rating, the plan 2.2 contingency applies: keep the plays and score with the censored normal. At or below 1%, those plays are excluded under plan 1.2. Line 62 triggers on any non-integer rating. The threshold was set from the rating format only, before any model fit. At the observed 55.0% non-integer share it changes nothing. Lab head ruling: the specific clause at line 62 governs, so the primary reading keeps non-integer plays (28,384 valid devices). The owner may overrule this.
- Plan has no PIT summary that leaves out ratings at the cursor start: Exploratory deviation, optional item from the lab head (critic major 4). The rob_pitx_* numbers give pooled PIT shares for H (k = 1..11) and P (k = 0..11) without ratings equal to the cursor start. This conditions on the outcome, so a uniform PIT is not the reference. Descriptive only, no verdict.
- Format-split and integer-only numbers (rob_fmt_*, rob_intpmf_*, chk_fmt_*) are not in the plan: Asked for by the critic (major 3) and the lab head as descriptive sensitivity. They use the main fit and fixed-prior CIs (B = 2000, fresh rng 33 per cell), with no correction and no refit. rob_intpmf_* scores integer-only test devices with the planned integer pmf under the main fit. It does not refit P on integer-only train devices, because the lab head asked for cheap numbers with no refits, given the time budget.
- rob_r9_rel_shrink_*: "1 - rob_r9_gain / h1_gain if h1_gain > 0, else 99": Not changed in this round, only disclosed. The script writes NaN (not estimable) instead of the code 99, following the factory rule against sentinel values. It is not triggered in this data, because both group gains are > 0.
- vocabulary.csv 'rating' entry: "data matrix column 10: happiness rating, integer 0 to 100 rating points, NaN if not asked; trial 1 rating made before trial 1": Stage 5 deviation, approved by lab head r20261116142431-6154e7. The stage 5 rating-scale check (chk_rating_share_nonint_plays = 0.550) shows that the deposit holds non-integer ratings, so the entry now reads 'number 0 to 100, integer on most ratings; non-integer on 55% of plays (scored with censored normal, plan.md:62)'. Only the meaning text changed. The label is the same, so the column mapping in main.py does not change.
- plan.md:28 "all integers in 0 to 100" (validity rule), superseded in practice by plan.md:62 (stage 5 contingency): This is the deviation that is already in place (lab head ruling r20261114121621-e4eb79, recorded in the main.py header). This round was meant to write it into plan.md as a dated note, but plan.md is outside this role's write scope (the guard hook refused the edit). The proposed note text is in the handoff, ready for the lab head to add.
- plan.md:28 'column 10 has exactly 12 finite values, all integers in 0 to 100': Already recorded. The owner put it into plan.md:29 on 2026-11-16. Plays with non-integer ratings are kept and scored with the plan 2.2 contingency (censored normal). The 1% format rule in the main.py header was set from the format before any fit. main.py:999-1038 matches the note.
- plan.md:210 R3: 'Smithson-Verkuilen squeezed ratings ((y/100*(n-1)+0.5)/n, n = number of scored ratings, then logit), mapped back to integer bins': Recorded now from reading main.py, not from any result. n is one constant, 12 * n_test = 170,052, used for both fit and test ratings. Because the 2.2 contingency is active (continuous scale), main.py scores R3 with the logit-normal density plus the log Jacobian on the 0..100 scale for every rating, 0 and 100 included. It does not map back to integer bins. The bin mapping is used only on the integer scale. The sigma grid and the Sigma start are scaled by rho and rho^2 (chk_r3_rho). R3 is descriptive. The paste-ready plan note is in the handoff, because plan.md is outside my write scope.
- rob_r9_rel_shrink_g meaning: '1 - rob_r9_gain_g / h1_gain_g if h1_gain_g > 0, else 99': main.py writes NaN instead of the sentinel 99, as the factory rules require (no sentinel values). Not triggered on this sample: both group gains are > 0.
- vocabulary.csv 'rating' meaning 'integer 0 to 100': Already recorded in r20261116142508-a04907 and approved by the lab head. The meaning text says ratings are non-integer on 55% of plays and scored with the censored normal. The label is unchanged.

### Attempts

- analysis_script runs passed: 8
- converge runs passed: 1
- critic runs passed: 18
- critic_rederive runs passed: 7
- interpret runs failed: 3
- interpret runs passed: 3
- run_rederive runs passed: 7
- run_script runs failed: 5
- run_script runs passed: 2
- fix rounds: 28
- re-derivations (passed of all): 0 of 7

### Limitations found by the factory

- Exploratory work on the exploration part of the data only. No claim here is confirmatory.
- C1: CI bounds, falsification_stat and h1_p were re-derived from fixed-prior replicates under the plan.md:188 note. They are valid given the claimed width ratio < 1 (0.96), which is not independently re-derived (refit-dependent). Both scripts share the planned rng stream, so the match checks only the arithmetic.
- C1: share_I_pooled and share_IT_pooled are labelled context, not C1's key number. They were matched in r20261116180229 and r20261116191346 per the stage 5 carried record, not in the latest comparison, and their CIs are refit-dependent. Those comparison records are not in this worktree.
- C1: The primary h1_gain_pooled is tagged (D-250) and not cited, although the latest comparison shows it matched. Lifting the tag is an owner decision.
- C1: 55% of plays have non-integer ratings. The continuous-censored contingency replaces the planned integer pmf, so the magnitude depends on the likelihood (R3 gives 0.913).
- C1: Response-style alternative: per-device scale use, heaping, bound responding and format can produce the same level-and-spread gain as a stable mood level. The within-play order shuffle (follow-up 3) is the test that would separate response style or stable level from order-dependent mood dynamics. It has not been run.
- C1: Rating 1 comes before any outcome; ratings 2 to 12 follow their trial's outcome (PDF p.4).
- C1: Untested confounders: age band and device type composition of the test sample.
- C1 cites numbers that were not re-derived: r20261116141002-5f22eb:h1_gain_ci_low, r20261116141002-5f22eb:h1_gain_ci_high, r20261116141002-5f22eb:falsification_stat, r20261116141002-5f22eb:h1_p, r20261116141002-5f22eb:h1_gain_k1, r20261116141002-5f22eb:h1_gain_k11, r20261116141002-5f22eb:em_start_maxdiff_h1, r20261116141002-5f22eb:share_I_pooled, r20261116141002-5f22eb:share_I_ci_low, r20261116141002-5f22eb:share_I_ci_high, r20261116141002-5f22eb:share_IT_pooled, r20261116141002-5f22eb:share_IT_ci_low, r20261116141002-5f22eb:share_IT_ci_high, r20261116141002-5f22eb:n_test
- C2: clim_minus_p_pooled was matched in r20261116180229 and r20261116191346 per the stage 5 carried record, not in the latest re-derivation. It rests on a reader choice the plan does not fix: climatology binning for continuous ratings.
- C2: The 0.553 to 0.576 range is computed from the cited CI and clim_minus_p_pooled, not from the tagged primary. It is unregistered and has no CI of its own.
- C2: No CI is registered for clim_minus_p_pooled.
- C2 cites numbers that were not re-derived: r20261116141002-5f22eb:clim_minus_p_pooled, r20261116141002-5f22eb:ppos_minus_p_pooled, r20261116141002-5f22eb:h1_gain_ci_low, r20261116141002-5f22eb:h1_gain_ci_high, r20261116141002-5f22eb:p_logscore_k1
- C3: The h2 CI and p_adj are refit-dependent and not independently re-derived. The ft_h_slope CI was re-derived from fixed-prior replicates; that is valid given width_ratio_ft = 0.98 < 1, which is not re-derived.
- C3: h2_gain_slope and ft_h_slope matched in r20261116225419-10f75d but are tagged mismatch (tag conflict).
- C3: Not a pure count effect: recency is confounded with k.
- C3: The same pattern is expected if devices differ only in response style, because more ratings also estimate a device's style better.
- C3 cites numbers that were not re-derived: r20261116141002-5f22eb:h2_gain_slope, r20261116141002-5f22eb:h2_slope_ci_low, r20261116141002-5f22eb:h2_slope_ci_high, r20261116141002-5f22eb:h2_p_adj, r20261116141002-5f22eb:ft_h_slope, r20261116141002-5f22eb:ft_h_slope_ci_low, r20261116141002-5f22eb:ft_h_slope_ci_high, r20261116141002-5f22eb:p_logscore_k1, r20261116141002-5f22eb:p_logscore_k5, r20261116141002-5f22eb:p_logscore_k6
- C4: The group CIs and h1_het_Q = 193 are refit-dependent and not independently re-derived. The group point values matched in the latest comparison (tag conflict).
- C4: rob_fmt_* are post hoc, exploratory and not re-derived. They are not primary support.
- C4: R9 CIs are fixed-prior with no widening, and R9 removes about half of each group.
- C4: Untested confounders: trial design differences between versions, calendar time and the app population of each version, age band and device type.
- C4: Bound ratings are more common in integer plays (0.127 vs 0.076). That figure is a stage 5 critic figure and is not registered.
- C4 cites numbers that were not re-derived: r20261116141002-5f22eb:h1_gain_dv12, r20261116141002-5f22eb:h1_gain_dv12_ci_low, r20261116141002-5f22eb:h1_gain_dv12_ci_high, r20261116141002-5f22eb:h1_gain_dv35, r20261116141002-5f22eb:h1_gain_dv35_ci_low, r20261116141002-5f22eb:h1_gain_dv35_ci_high, r20261116141002-5f22eb:h1_het_Q, r20261116141002-5f22eb:h1_het_p_adj, r20261116141002-5f22eb:rob_r9_gain_dv12_ci_low, r20261116141002-5f22eb:rob_r9_gain_dv35_ci_high, r20261116141002-5f22eb:rob_fmt_int_gain_pooled, r20261116141002-5f22eb:rob_fmt_nonint_gain_pooled, r20261116141002-5f22eb:rob_fmt_int_gain_dv12, r20261116141002-5f22eb:rob_fmt_int_gain_dv35, r20261116141002-5f22eb:rob_fmt_nonint_gain_dv12, r20261116141002-5f22eb:rob_fmt_nonint_gain_dv35
- C5: R9 is descriptive, with fixed-prior CIs and no correction.
- C5: About half of each group was excluded (2,460 of 4,994 and 5,564 of 9,177), so R9 also selects on engagement and possibly format. Its format composition was not reported.
- C5: This does not rule out other response-style sources (bound responding, scale range).
- C5 cites numbers that were not re-derived: r20261116141002-5f22eb:rob_r9_gain_dv12, r20261116141002-5f22eb:rob_r9_gain_dv12_ci_low, r20261116141002-5f22eb:rob_r9_gain_dv12_ci_high, r20261116141002-5f22eb:rob_r9_gain_dv35, r20261116141002-5f22eb:rob_r9_gain_dv35_ci_low, r20261116141002-5f22eb:rob_r9_gain_dv35_ci_high, r20261116141002-5f22eb:rob_r9_rel_shrink_dv12, r20261116141002-5f22eb:rob_r9_rel_shrink_dv35, r20261116141002-5f22eb:rob_r9_label, r20261116141002-5f22eb:n_r9_excl_dv12, r20261116141002-5f22eb:n_r9_excl_dv35
- C6: The h3 CI and the n3_k0 verdict are refit-dependent and not independently re-derived.
- C6: Tag conflict: h3_np0_gain and n3_k0_cov90, cov50, pit_bin1 and pit_bin10 show match:true in r20261116225419-10f75d but are tagged mismatch.
- C6: Cursor heaping and bound ratings distort PIT for any normal-based model, so the size of the coverage gap is partly approximation-sensitive. How much of the U-shape heaping explains was not tested.
- C6: The share of N(3) scores at the 1e-12 floor was not registered (waived by the lab head; follow-up 2).
- C6 cites numbers that were not re-derived: r20261116141002-5f22eb:h3_np0_gain, r20261116141002-5f22eb:h3_np0_ci_low, r20261116141002-5f22eb:h3_np0_ci_high, r20261116141002-5f22eb:n3_k0_cov90, r20261116141002-5f22eb:n3_k0_cov50, r20261116141002-5f22eb:n3_k0_pit_bin1, r20261116141002-5f22eb:n3_k0_pit_bin10, r20261116141002-5f22eb:n3_k0_verdict, r20261116141002-5f22eb:h5_approx_flag
- C7: The verdict codes, holds and fails counts and fail cells are refit-dependent and not independently re-derived. Inconclusive at 9 k is 11 minus the two counts.
- C7: Under the continuous contingency, interior point masses get no randomised PIT, so heaping is expected to distort the bin shares of any normal-based model.
- C7: Post hoc and not re-derived: even after removing cursor-start ratings, H's lower tail share is 0.0668 against an upper bound of 0.065, and P's upper tail is 0.083. So the approximation may not explain all of the failure.
- C7: The null hypothesis is not supported. Only the attribution of the failure to the approximation is offered, and it is not proven. Do not read this as miscalibration either.
- C7 cites numbers that were not re-derived: r20261116141002-5f22eb:h5_approx_flag, r20261116141002-5f22eb:h5_H_cov90_pooled, r20261116141002-5f22eb:h5_H_cov90_maxdev, r20261116141002-5f22eb:h5_H_verdict_all, r20261116141002-5f22eb:h5_H_holds_count, r20261116141002-5f22eb:h5_H_fails_count, r20261116141002-5f22eb:h5_H_verdict_dv12, r20261116141002-5f22eb:h5_H_verdict_dv35, r20261116141002-5f22eb:h6_P_verdict_all, r20261116141002-5f22eb:cond_H_fail_cells, r20261116141002-5f22eb:rob_share_at_cursor_dv12, r20261116141002-5f22eb:rob_share_at_cursor_dv35, r20261116141002-5f22eb:rob_share_end_ratings, r20261116141002-5f22eb:rob_pitx_H_lt05, r20261116141002-5f22eb:rob_pitx_P_gt95
- C8: The only number in carried_tags.confirmed here is h_dev_cov90_low_expected, a data-free Binomial(11, 0.9) reference. The data numbers (gain_dev_*, h_dev_cov90_low_share) showed match:true in r20261116225419-10f75d but are tagged mismatch (tag conflict).
- C8: Descriptive; no CI is registered for these spreads.
- C8: The binomial reference assumes independence across a device's ratings. Autocorrelated PIT within a device would widen the expected spread on its own.
- C8: The excess of low-coverage devices may come from devices with heaped or bound ratings rather than from misfit of mood.
- C8 cites numbers that were not re-derived: r20261116141002-5f22eb:gain_dev_median, r20261116141002-5f22eb:gain_dev_q10, r20261116141002-5f22eb:gain_dev_q90, r20261116141002-5f22eb:gain_dev_pos_share, r20261116141002-5f22eb:h_dev_cov90_low_share, r20261116141002-5f22eb:h_dev_cov90_low_expected
- C9: The CIs are refit-dependent. The point values were re-derived under a reader choice the plan does not fix (the derangement algorithm). null_perm_minus_c_pooled matched only in r20261116180229 and r20261116191346, per the stage 5 carried record.
- C9: A negative null rules out gross leakage only, not subtle leakage.
- C9 cites numbers that were not re-derived: r20261116141002-5f22eb:null_perm_gain_pooled, r20261116141002-5f22eb:null_perm_gain_ci_low, r20261116141002-5f22eb:null_perm_gain_ci_high, r20261116141002-5f22eb:null_perm_minus_ppos_pooled, r20261116141002-5f22eb:null_perm_minus_c_pooled, r20261116141002-5f22eb:ppos_minus_p_pooled
- C10: The robustness checks are descriptive with no CIs.
- C10: R2, R3 and R4 matched only in r20261116180229 and r20261116191346 (per the stage 5 carried record). R4 was reproduced at the planned start variance 1 and is about 0.002 nats sensitive to the start variance.
- C10: For R3, the dated note at plan.md:213 governs over line 212.
- C10: rob_tp1_gain_pooled and h1_gain_dv35 matched in the latest comparison but are tagged mismatch (tag conflict).
- C10 cites numbers that were not re-derived: r20261116141002-5f22eb:rob_tp1_gain_pooled, r20261116141002-5f22eb:rob_dv35_only_gain_pooled, r20261116141002-5f22eb:h1_gain_dv35, r20261116141002-5f22eb:rob_cursor_gain_pooled, r20261116141002-5f22eb:rob_logitnormal_gain_pooled, r20261116141002-5f22eb:em_start_maxdiff_h1, r20261116141002-5f22eb:em_start_maxdiff_ll
- Exploratory carried gate (D-037): 90 key numbers differ from the blind re-derivation and 130 were not re-derived. Each is labelled where it is cited, and a tagged primary number supports no claim.
- critic at 5-analysis: The re-derivation fails on almost every derived number: 17 of 235 match. Examples: h1_gain_pooled 0.629 vs 0.819, n_valid_explore 28,384 vs 12,764, n_excluded_play 0 vs 15,620. The cause is a sample-definition split, not arithmetic. The re-deriver excluded every play with a non-integer rating (plan.md:28, 'all integers in 0 to 100'). Its n_excluded_play of 15,620 equals the analyst's chk_cnt_nonint of 15,620. The analyst kept those plays under the plan.md:62 contingency. Because the samples differ, the comparison neither confirms nor refutes any key number.
- critic at 5-analysis: The plan contradicts itself. Line 28 makes integer ratings a validity condition. Line 62 says non-integer ratings 'switch scoring to a normal censored at 0 and 100. Nothing else changes.' The script (main.py:973-1009) settles this with its own rule: if more than 1% of plays are non-integer, keep all plays; otherwise exclude them. The 1% threshold comes from no named source, and dropping the integer validity rule is not stated in the plan. The rule is written in a comment and depends only on the data format, not on outcomes, so it is not a result branch. It is still a silently derived definition, and nobody asked the lab head or the owner.
- critic at 5-analysis: There is no number that tells the format alternative apart from a real gain. The non-integer share by designVersion is not reported. Neither is the gain on integer-only vs non-integer devices under the same fitted model and the same scoring. The re-deriver's subset suggests a large difference (dv3-5 gain about 0.80 on integer-only vs 0.57 overall), and h1_het_Q = 193.
- critic at 5-analysis: h5_approx_flag = 1. 21-23% of ratings sit exactly at the cursor start (heaping ratio 73.0 and 73.4), and 7.6% sit at 0 or 100. Under the continuous contingency, interior point masses are scored with a density, and their PIT is not randomised (cont_score gives wid = 0 inside the scale). So any normal-based model must fail the PIT bin bounds. The H5 and H6 'fails' (h5_H_verdict_all -1, h6_P_holds_count 0, 18 failed conditional cells) are therefore mainly a measurement-format result, not evidence that the model's mood uncertainty is wrong.
- critic at 5-analysis: The re-derivation again uses the integer-only reading, against the lab head's ruling (task 3: keep non-integer plays and score them with the censored normal per plan.md:62). reviews/1071/rederive.py:149 keeps a play only if `np.all(v == np.round(v))`, so n_excluded_play = 15620 again, which equals chk_cnt_nonint. The match count is the same as last round (17 of 235). The primary number h1_gain_pooled = 0.629 is still not re-derived. The fixed-prior h1 and ft CIs and the format-split numbers the lab head asked for were not derived either. Root cause: the re-deriver works blind from analysis/plan.md, and plan.md still holds both line 28 (integers required) and line 62. The ruling exists only in handoffs and in the main.py header, which the blind re-deriver does not read.
- critic at 5-analysis: The two readings can only be tied together in part. The integer-subset counts match exactly: re-derived n_test 6387, n_test_dv12 2927 and n_test_dv35 3460 equal chk_fmt_n_int_pooled, chk_fmt_n_int_dv12 and chk_fmt_n_int_dv35. That supports the analyst's sample filter. The gains are not comparable, though. rob_intpmf_int_gain_pooled = 0.868 uses the main P fit (non-integer train devices included), while the re-deriver refits P on integer-only train devices and gets 0.819. So no gain or model code has been cross-checked by an independent script yet.
- critic at 5-analysis: The re-derivation failed again for the same reason. reviews/1127/rederive.py:153 excludes any play with a non-integer rating (vals != np.round(vals)), so n_excluded_play = 15620 against the claimed 0, n_valid_explore = 12764 against 28384, and h1_gain_pooled = 0.819 against 0.629. Only 17 of 235 numbers match, the same as in the last two rounds. The primary number and its CI are still not independently confirmed.
- critic at 5-analysis: The lab head's ruling (plan.md:62 governs) is still not in any document the blind re-deriver reads. The analysis_script role could not write plan.md: the guard refused it, because the write scope is only 'analysis/*.py' and 'analysis/vocabulary.csv'. The critic_rederive handoff does not mention the ruling. plan.md now contradicts itself: line 28 requires 'all integers', line 62 says non-integer ratings only switch scoring and 'Nothing else changes'. One more critic_rederive round without fixing this will give 17/235 again.
- critic at 5-analysis: The re-deriver lists every widened CI as not derivable because it needs R = 400 refits. That is not true for H1 and the fixed target: width_ratio_h1 = 0.960 and width_ratio_ft = 0.981 are below 1, so max(1, ratio) = 1 and the widened CI equals the fixed-prior bootstrap CI (B = 2000, rng 33). The lab head asked for these in r20261116142431-6154e7, and they were not delivered. Without them, the decision statistic of the project is never re-derived.
- critic at 5-analysis: The falsification statistic and the primary CI are still not re-derived. The re-deriver computes the fixed-prior h1 CI (rederive.py:715, 'fixed-prior h1 CI (not reported)') but does not report it. Under the plan's rule, width_ratio_h1 = 0.96 gives max(1, ratio) = 1, so the widened CI equals the fixed-prior CI. The planned numbers are therefore re-derivable as long as the claimed ratio really is below 1. The H1 decision cannot plausibly flip (estimate 0.629, CI half-width about 0.011), but the rule 'a missing re-derivation is at least major' applies to the falsification statistic.
- critic at 5-analysis: The carried condition for stage 5 (R3 clarification in plan.md) is still open. plan.md:210 still reads 'n = number of scored ratings ... mapped back to integer bins'. The analyst's note says main.py uses one constant n = 170,052 and does not map back to bins under the continuous contingency. So the plan text contradicts main.py, and the re-deriver could not derive R3.
- critic at 5-analysis: The falsification statistic has still not been independently re-derived. Run r20261116184427-4eb973 lists these numbers as refit-dependent. reviews/1247/rederive.py has no fixed-prior bootstrap of h1_gain_pooled at all: a grep for ci_low finds only the R9 lines 586 and 591. The shortcut set by critic r20261116180653 and lab head r20261116180824 was not carried out. Because width_ratio_h1 = 0.96 < 1, the widened CI equals the fixed-prior CI, so this number can be re-derived without the 400 refits.
- critic at 5-analysis: These are a required condition inside H2. They were not derived, although width_ratio_ft = 0.98 < 1 makes them derivable from the fixed-prior replicates.
- critic at 5-analysis: The carried stage 5 condition on the plan text is now closed: plan.md:211 has the dated note with n = 170,052, the rho-scaled grid, the rho^2 Sigma start, a single profile-start EM, and scoring by logit-normal density with no bin mapping. But the re-deriver still lists R3 as 'could not pin down safely', so the claimed 0.9126 is not re-derived.
- critic at 5-analysis: The primary falsification statistic and its CI are still not independently re-derived. reviews/1251/rederive.py has no fixed-prior h1 bootstrap: grep for ci_low finds only the R9 lines 754 and 763. The comparison lists these names as 'not derived'. This is the second round in a row where the lab head's explicit task (r20261116185731) did not reach the re-deriver. The handoff of r20261116185753 describes a fresh blind pipeline. The conclusion itself is not at risk: the estimate is 0.629 with a CI half-width of about 0.011, so only a width ratio near 55, against the claimed 0.96, could push the CI to 0. But the check is missing.
- critic at 6-claims: D-037 is met in form only. The only number_ref that any re-derivation confirms is em_start_maxdiff_h1, an EM start diagnostic that does not support the claim text (H7 = 0.078 and H8 = 0.041). No run in the record re-derives h7_hit_gain_pooled or h8_itr_gain_pooled. The re-deriver handoff says I, I+T and I+T+RPE were not implemented.
- critic at 6-claims: (a) The carried stage 6 condition 'report the share of N(3) scores at the floor' is still open. The interpretation says the number was never registered. (b) The caveat says an earlier re-derivation got 'the same order of magnitude, 6.90'. Against 8.02 and a tolerance of 0.002, that is a mismatch, not an agreement. (c) The only confirmed refs are p_logscore_k1 and p_logscore_k5, which do not support the claim.
- critic at 6-claims: C10 is a null claim, but it says H's intervals are 'close to nominal on average' without any CI inside the bound. Pooled coverage is a descriptive number, and the verdict codes fail. It also attributes the failure to cursor heaping as DATA. The post hoc PIT that drops cursor-start ratings still breaks a bound for H: rob_pitx_H_lt05 = 0.0668 against 0.05 +/- 0.015. P also breaks one: rob_pitx_P_gt95 = 0.083. So the data do not show that the failure is only an approximation artefact.
- critic at 6-claims: Revision 2 uses two evidence standards. Section 6 (interpretation-rev2.md:76) accepts clim_minus_p_pooled, null_perm_minus_c_pooled, R2, R3 and R4 as 'matched in r20261116180229 and r20261116191346, as the stage 5 critic and lab head record', without seeing those records. C2, C9 and C10 rely on this. Section 0 (line 9) refuses the I-type shares because no record is in the worktree. But the same stage 5 carried condition in the ledger names them in the same sentence: 'This run left out R2, R3, R4, clim_minus_p_pooled, null_perm_minus_c_pooled and the I-type shares. Those matched in earlier runs (r20261116180229, r20261116191346).' Dropping share_I_pooled (0.835) removes the main quantitative support for the response-style caution. Section 0 line 10 admits this. The result is that C1 reads less conservatively than the data allow.
- memorisation risk medium for gbe-risk-happiness: I know the well-known summary results moderately well: the CR/EV/RPE happiness model and the age effect on gain-gamble risk taking. I do not know the per-k individual-vs-population curve or calibration that B33 targets, or any raw rows. The danger is that agents set population parameters or 'findings' from remembered model forms instead of from the exploration split.

### Data

- gbe-risk-happiness: 4421847 version 4, licence CC0-1.0, store key zenodo-4421847-v4

### Environment

- {'lock_sha': '9fa7c9357c55ba7a', 'python': '3.14.8', 'bwrap': 'bubblewrap 0.13.1'}

### Denominator

- numbers registered: 759
- script runs: 14
- claims current: 10
- numbers used: 90

### Cost (USD at list price)

- adjudicator: 0.55
- analyst: 18.636
- convergence: 1.043
- critic: 29.034
- data_engineer: 0.833
- interpreter: 7.997
- lab_head: 5.11
- memorisation_checker: 0.167
- novelty_searcher: 0.657
- reviewer_primed: 0.54
- reviewer_unprimed: 0.538
- runner: 0
- synthesizer: 0.503
- verifier: 0.935
- writer: 3.396
- total: 69.939

### Owner and builder decisions on this project

- decision 194: task 1070 hold -> queued: rerun unchanged, resume 390/400 refits from /ckpt (script stopped on its own time margin, checkpoint kept)
- decision 198: B33: For a new device, how large is the gain of an individual happiness model over th: the lab head waits for the owner: continue with the planned tasks (Owner: (a). Keep plays with non-integer rating
- decision 199: B33: For a new device, how large is the gain of an individual happiness model over th: the lab head waits for the owner: continue with the planned tasks (Option (a) done: R3 note pasted after the R3 l
- decision 205: B33: For a new device, how large is the gain of an individual happiness model over th: 6 REVISE verdicts at 5-analysis: allow 6 more rounds (Standing owner rule: extend exploratory REVISE limits and l
- decision 211: B33: For a new device, how large is the gain of an individual happiness model over th: the lab head waits for the owner: continue with the planned tasks (Option a' done: verification note pasted into 
- decision 247: B33: For a new device, how large is the gain of an individual happiness model over th: no work planned at 5-analysis: queue a lab head round (Default option. The tag on h1_gain_pooled stays; the lab h
- decision 250: primary number h1_gain_pooled differs from the blind re-derivation: carry it as a tag (Owner: I take your recommendation. Carry h1_gain_pooled as a tag under D-037. The report labels it and no claim r
- decision 258: task 1416 hold -> queued: retry after the factory fix 70ed05c: the prompt now carries the hold reason and the confirmed key numbers
