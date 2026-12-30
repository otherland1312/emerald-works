# B20 · Rating stability across repeated plays

**In plain words.** A phone game asked its players 12 times per play how happy they were. The study asked if these ratings follow a stable personal pattern when the same id plays again. The usual level of the ratings is about half personal, which only just clears the bar in the plan (0.54 against 0.5), and the response to wins and losses changes between plays much more than the plan predicted. This matters because a personal mood model is only useful if its numbers stay similar from one play to the next.

**Biggest limit.** The pass is narrow. In the one drift simulation, the bias is larger than the margin, so slow drift could erase the pass. A stable rating level can also show how people use the slider, not a stable mood.

**Do happiness ratings follow a stable personal pattern when people play the same phone game again?**

![status: exploratory](https://img.shields.io/badge/status-exploratory-lightgrey)
![evidence: weak](https://img.shields.io/badge/evidence-weak-orange)
![confirmation: pending](https://img.shields.io/badge/confirmation-pending-blue)

## In short

- **Data.** Players of the Great Brain Experiment app played a short gambling game on their phones. They rated their happiness 12 times per play. The main sample has 8,867 ids with two or more valid plays. We set aside 375 ids that changed game version.
- **Model.** For each play, a simple model from Rutledge et al. (2014) gives two numbers. The **rating level** is the baseline position of the happiness slider. The **feedback weight** shows how much recent wins and losses move the rating.
- **Rating level.** About half of its variation comes from the id. The other half comes from play to play. The value is 0.54 (95% CI 0.52 to 0.56). This only just clears the bar of 0.5 in the plan. In the one drift simulation, the bias is larger than this margin. Thus slow drift could erase the pass.
- **Feedback weight.** It has a stable personal part. But it changes between plays much more than the plan predicted. Slider habits alone can cause changes of this size.
- **Meaning.** A stable rating level is not a stable mood. It can show how people use the slider.

## The four predictions in the plan

| # | Prediction | Result | Verdict | Main caveat |
|:-:|---|---|:-:|---|
| 1 | Rating level is stable within an id (ICC corrected for estimation noise, above 0.5) | 0.54 (95% CI 0.52 to 0.56) | **passed, narrowly** | The one drift simulation erases the margin |
| 2 | Rating level varies between plays more than a no-change null | SD 10.8 points (95% CI 10.5 to 11.1), null 0.30 | **passed** | Part of it can come from people who push the slider to the scale ends |
| 3 | Feedback weight has a stable personal part | Single-play ICC, not noise-corrected: 0.50. Shuffled null: 0.004 | **passed** | The source is not known: person, device or slider habit |
| 4 | Feedback weight barely changes between plays (play-to-play share of its variance at most 0.10) | Share 0.31 (90% CI 0.29 to 0.33) against 0.10 | **failed** | We cannot separate the size from slider artefacts |

> [!WARNING]
> **Known problems**
>
> - **Simulation calibration fault.** Our plain test finds play-to-play change in every simulated run that has no real change. The test is void and is not used as evidence. A variant with the true residual SD still finds change in most of these runs. Every simulation-based check in the report uses this code. Thus the size of those caveats is also uncertain.
> - **The re-check is a code check, not a replication.** A second script computed the main numbers again. The two scripts aligned their choices over several rounds. They also appear to share random draws. 125 of 139 key numbers match. Most of the 14 others are counts that differ by one play.
> - **Some rules were set while results were visible.** The last change to the plan was on 4 Nov 2026. We fixed the validity rule and the calibrated tests later, in fix rounds after we saw results. The full report lists every deviation from the plan.
> - **Mixed time spans.** Most back-to-back plays were on the same day. But about 4 in 10 of the pairs behind the ICC are two weeks or more apart. The model does not separate the two. Over more than two weeks, the correlation is lower (0.30).
> - **What an id is.** The deposit does not say if an id is one person, one install or one device.
> - **Lower match counts in the full record.** Some critic lines in `report-full.md` give lower match counts, such as 36 of 139. These lines come from earlier pilot rounds on 200 ids. The final re-check matches 125 of 139.

## Next step

The confirmation test is still to come. It will test the main predictions one time, with fixed rules, on the held-back data (18,681 ids, also ids with one play only). The pipeline has not used that data yet.

## Read more

| What | Where |
|---|---|
| Full record (about 24,000 words, written for the pipeline, glossary in [METHOD.md](../../METHOD.md)) | [`report-full.md`](report-full.md) |
| Study card and analysis plan | [`plan/`](plan/) |
| Analysis script and re-check script | [`code/`](code/) |
| All 876 result numbers and one figure | [`results/`](results/) |
| Interpretation rounds and convergence | [`audit/claims/`](audit/claims/) |
| Data source and licence | [`../../DATA.md`](../../DATA.md) |

<details>
<summary>About the data and the figure</summary>

**Data.** Rutledge, Great Brain Experiment risky decision and happiness task, Zenodo record 4421847, version 4, CC0 1.0. This repo does not include the data.

**Model.** The happiness model follows Rutledge, Skandali, Dayan and Dolan (2014), A computational and neural model of momentary subjective well-being, PNAS 111(33), 12252-12257.

**Related work.** Carrillo et al. (2026), Assessing the validity and reliability of computational phenotyping of mood, PLOS Computational Biology 22(8), doi 10.1371/journal.pcbi.1014597. They tested 163 volunteers twice, two weeks apart, and report adequate test-retest reliability for baseline mood and feedback weight. The pipeline did not check this work, and this study does not compare its values with theirs.

**Figure.** The figure in `results/` shows the null distribution of the play-to-play SD of rating level. It comes from 200 simulated datasets with no real play-to-play change.

</details>
