# B20: Do happiness ratings follow a stable personal pattern across repeated plays?

**Status:** exploratory. The evidence is weak. The held-back confirmation data has not been touched.

## In short

The Great Brain Experiment app had people play a short gambling game on their phones. They rated their happiness 12 times per play. The main sample has 8,867 player ids with two or more valid plays. Another 375 ids that switched game version were set aside. The deposit does not say whether an id is one person, one install or one device.

For each play we fitted a simple model that gives two numbers:

- **rating level:** the baseline where a player puts the happiness slider
- **feedback weight:** how strongly recent wins and losses move the rating

About half of the variation in rating level comes from the player and half from play to play (0.54, 95% CI 0.52 to 0.56). This only just clears the bar of 0.5 set in the plan. In the one simulation with slow drift over time, the bias was larger than this margin, so drift could erase the pass.

The feedback weight also has a stable personal part. But it changes from play to play much more than the plan predicted, and slider habits alone could produce changes of that size.

A stable rating level is not the same as a stable mood. It may show how people use the slider.

## The four planned predictions

| # | Prediction | Result | Verdict | Main caveat |
|---|---|---|---|---|
| 1 | Rating level is stable within a player (ICC corrected for estimation noise, above 0.5) | 0.54 (95% CI 0.52 to 0.56) | passed, narrowly | The one drift simulation erases the margin |
| 2 | Rating level varies between plays more than a no-change null | SD 10.8 points (95% CI 10.5 to 11.1), null 0.30 | passed | Part of it may be people pushing the slider to the scale ends |
| 3 | Feedback weight has a stable personal part | ICC of a single play, not noise-corrected: 0.50. Shuffled-player null: 0.004 | passed | The source is unknown: person, device or slider habit |
| 4 | Feedback weight barely changes between plays (share of its variance that is play to play, at most 0.10) | share 0.31 (90% CI 0.29 to 0.33) | failed | The size cannot be separated from slider artefacts |

## Known problems

- **Simulation calibration fault.** With no real play-to-play change, our plain test still finds one in most simulated runs. Every simulation-based check in the report depends on this code, so the size of those caveats is itself uncertain.
- **The re-check is a code check, not a replication.** A second script re-computed the main numbers. Choices were aligned between the two scripts over several rounds, and they appear to share random draws. 125 of 139 key numbers match. The 14 that do not are mostly counts that differ by one play.
- **Some rules were set while results were visible.** The plan was last changed on 4 Nov 2026. The validity rule and the calibrated tests were fixed later, in fix rounds after results had been seen. The report lists every deviation from the plan.
- **Mixed time spans.** Most back-to-back plays were on the same day, but about 4 in 10 of the pairs behind the ICC are more than two weeks apart. The model does not separate the two, and the correlation over more than two weeks is lower (0.30).

## What comes next

The main predictions will be tested once, with fixed rules, on the held-back part of the data (18,681 ids, including those with a single play).

## Read more

| Layer | File |
|---|---|
| This page | `SUMMARY.md` |
| Full record (about 24,000 words, written for the pipeline, see the glossary in [METHOD.md](../../METHOD.md)) | [`report-full.md`](report-full.md) |
| Study card and analysis plan | [`plan/`](plan/) |
| Analysis script and re-check script | [`code/`](code/) |
| All 876 result numbers and one figure (the null distribution of play-to-play SD of rating level, from 200 simulated datasets with no real play-to-play change) | [`results/`](results/) |
| Interpretation rounds and convergence | [`audit/claims/`](audit/claims/) |

**Data:** Rutledge, Great Brain Experiment risky decision and happiness task, Zenodo record 4421847, version 4, CC0 1.0. It is not included in this repo. See [`../../DATA.md`](../../DATA.md).
