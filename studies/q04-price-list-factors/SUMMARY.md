# Q04 · Person factors in price-list choices

**In plain words.** In a survey, people went down price lists and switched at one row from one option to the other. The study asked if a person's answers on some kinds of lists help to predict the switch row on a different kind. They help only a little, and the wider error margin includes zero, so the result is borderline. A clear gain would point to something personal that carries over between kinds of choices, and this pilot does not show a clear gain.

**Biggest limit.** This is a pilot with 200 persons, and the second script did not confirm 121 of the 253 key numbers.

**Do a person's answers on some price-list screens help to predict where the person switches on a different family of screens?**

![status: exploratory pilot](https://img.shields.io/badge/status-exploratory%20pilot-lightgrey)
![evidence: weak](https://img.shields.io/badge/evidence-weak-orange)
![confirmation: not started](https://img.shields.io/badge/confirmation-not%20started-blue)

> [!CAUTION]
> This is a pilot with 200 persons. The second script did not confirm 121 of the 253 key numbers. Of these, 17 differ and 104 were not computed again. The result is weak.

## In short

- **Data.** Econographics survey (YouGov, one wave). Each person was shown 26 multiple price-list screens in 7 families. On each screen, the person goes down a list of rows and switches from one option to the other at one row. The outcome is this **switch row**. Q04 used a pilot of 200 persons from the exploration part of the data.
- **Model.** Ordinal latent-factor models. The baseline uses demographics and 5 response-style and ability indices. The main model adds 1 **cross-family factor**, a person score from the other screen families. Each family is held out in turn. The **gain** is the mean held-out log score per screen, in nats, of the main model over the baseline.
- **Gain.** The factor adds 0.019 nats per held-out screen (fixed-gain 90% CI 0.002 to 0.035). This CI is likely too narrow. After refit widening it includes zero, so the result is borderline. Men show 0.043 and women -0.003, but this difference is not shown (Holm p 0.077, and it does not survive refit widening). This is small. It stays inside the planned bound of plus or minus 0.05. Thus the selected number of factors is 0. This does not mean that the gain is zero.
- **Calibration.** The predicted row probabilities are too sharp. The calibration slope is 0.79 (90% CI 0.73 to 0.85) for the one-factor model, against a target of 1.
- **Meaning.** The signal can be a general habit to switch early or late on a list. It can also come from a few persons who answer almost the same way on every screen. The study cannot separate these from a stable preference.

## The 7 predictions in the plan

| # | Prediction | Result | Verdict | Main caveat |
|:-:|---|---|:-:|---|
| 1 | One factor improves held-out prediction (lower end of the gain CI above +0.05 nats) | Gain 0.019 (fixed-gain 90% CI 0.002 to 0.035) | **failed** | The CI is a fixed-gain bootstrap and is likely too narrow |
| 2 | Null: the whole gain CI lies inside plus or minus 0.05 nats | Inside the bound under the fixed-gain CI | **passed, borderline** | Widened at the upper refit ratio of 2.05 (the central 1.81 stays inside), the upper end passes 0.05 |
| 3 | Factor count: the gain of the next factor stays inside the bound (0 or 1 factor expected) | 0 factors selected | **passed, borderline (same finding as row 2)** | Same step and same CI as row 2. It counts as one finding. The next step was not tested |
| 4 | Calibration null: the 90% CI of the calibration slope lies inside 0.9 to 1.1 | Slope 0.79 (90% CI 0.73 to 0.85). Baseline 0.83 (0.78 to 0.88) | **failed** | The slope bootstrap does not refit the models |
| 5 | Groups: every gain difference between demographic bands stays inside the bound | Men 0.043 (0.027 to 0.059, n 98). Women -0.003 (-0.032 to 0.022, n 102). Holm p 0.077 (differs in the re-check, description only) | **not shown** | Description only. After refit widening, the two intervals overlap. Education, age and income bands are inconclusive |
| 6 | Content label: the signal follows option content (needs a negative correlation in an identified layout model) | Willingness to accept against willingness to pay: r 0.086 (90% CI -0.051 to 0.225). Layout model not identified | **not given** | At 200 persons the layout model cannot be fitted reliably |
| 7 | Habit label: a row-position factor gains more than +0.05 nats (lower CI end) | Gain 0.058 (fixed-gain 90% CI 0.031 to 0.088) | **not given** | The lower end is below the bound. The baseline differs from row 1, so the two gains cannot be ranked |

> [!WARNING]
> **Known problems**
>
> - **Pilot only.** The study used 200 persons from the exploration part. Nothing here is confirmatory. Do not apply the result outside this dataset and sample.
> - **The re-check is a code check, not a replication.** A second script computed the numbers again from the same plan. It uses aligned choices and shared random draws. It computed only 149 of the 253 key numbers again, and 132 of them match. The primary gain and its CI match. 17 key numbers differ and 104 were not computed again. These include the layout model, the refit ratio and the later factor steps. The full report labels each one where it appears.
> - **The CIs are likely too narrow.** A refit check gives a width ratio of 1.81 (up to 2.05). It was measured only for the main contrast and was not computed again. After widening, most "excludes zero" statements no longer hold.
> - **A few persons can carry the signal.** The per-person gains are strongly skewed to the negative side (skewness -4.16, median 0.035 against mean 0.019). Thus a few persons with very poor fits pull the mean down. Only 4 persons were removed as constant responders. After this removal the gain is 0.016 (90% CI -0.002 to 0.031). The re-check gives 0.0048 to 0.0325, so the sign of the lower end depends on the script. The trims that would test the few-persons reading were not run.
> - **Open data checks.** The planned table of row codes was not run. On one screen family, a skipped answer looks the same as "never switch". The screen orientations come from one walk-through of the survey screens. The deployed screen order is not verified. The full report lists every deviation from the plan.
> - **Plan deviation: timing gate.** The plan did not know the sandbox time limit. The script added a second timing gate with the same stop rule. It stops before any real fit if the projected time is more than the budget left. This came from the sandbox limit, not from a result. See the full report.
> - **No public plan and no novelty claim.** The plans are not public pre-registrations. This study makes no novelty claim.

## Next step

The confirmation part of the data stays locked. The pipeline has not used it. A confirmation test needs a fixed plan that the PI approves. The report proposes 4 tests for it: the size of the gain, the calibration, the difference between men and women, and the switch-habit reading. Each test uses refit CIs and a trim of near-constant responders with a cut fixed in advance.

## Read more

| What | Where |
|---|---|
| Full record (about 12,700 words, written for the pipeline, glossary in [METHOD.md](../../METHOD.md)) | [`report-full.md`](report-full.md) |
| Study card and analysis plan | [`plan/`](plan/) |
| Analysis script and re-check script | [`code/`](code/) |
| All 344 result numbers and 4 figures | [`results/`](results/) |
| Interpretation rounds and convergence | [`audit/claims/`](audit/claims/) |
| Data source and licence | [`../../DATA.md`](../../DATA.md) |

<details>
<summary>About the data and the figures</summary>

**Data.** Econographics replication data, Harvard Dataverse, doi 10.7910/DVN/IGVOFO, version 1, CC0 1.0. YouGov collected the data in one wave. This repo does not include the data.

**Figures.** All 4 figures in `results/figures/` come from the 200 pilot persons. No figure shows an id.

| Figure | What it shows |
|---|---|
| `r1_gain_hist.png` | Histogram of the per-person gain of the one-factor model. Most values are near zero. A few persons have large negative gains. |
| `r1_family_bars.png` | Mean gain for each held-out screen family. Description only. After widening, every family CI includes zero. |
| `r_V_scatter.png` | One point per pilot person, without labels. Each point is the mean relative switch position (0 to 1) of one person. The x axis shows the willingness-to-accept screens. The y axis shows the willingness-to-pay screens. The values are residuals after demographics. The figure shows the weak correlation of row 6. |
| `rho_L_bootstrap.png` | Refit bootstrap values of the correlation between the two factors of the layout model. The model is not identified at this sample size. Thus the figure supports no direction. |

</details>
