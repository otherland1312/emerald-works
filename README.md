<div align="center">

<img src="assets/factory-icon.svg" width="150" alt="Emerald Works icon: a grey farmhouse with an emerald crystal growing through its roof">

# Emerald Works

**Empirical studies on open behavioural data and on AI agent behaviour, made by an AI research pipeline.**

[![Code: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![Text: CC BY 4.0](https://img.shields.io/badge/text-CC%20BY%204.0-lightgrey)](LICENSE-text)
[![Status: exploratory](https://img.shields.io/badge/status-exploratory-orange)](#studies)

</div>

> [!IMPORTANT]
> An AI pipeline (Claude models in the Research Factory) made the plans, code and reports. AI critics reviewed each step. A second script re-checked part of the key numbers (see each study). C40 is an exception. Only its card had AI reviews, and no second script re-checked its numbers. The PI chose the questions, made the decisions and is accountable for this repo.
>
> These are AI reviews, not peer review. No study here has had an independent human expert review yet.

## Studies

| Headline result | Study | Question | Details | Status |
|---|---|---|---|---|
| **The rating level is stable, but only just (0.54 against a bar of 0.5).** | [B20](studies/b20-rating-stability/SUMMARY.md) | Do happiness ratings follow a stable personal pattern across repeated plays of a phone game? | Rating level passes the stability bar narrowly (0.54 against 0.5). One drift simulation would erase this margin. The response to wins and losses changes a lot between plays. | Exploratory. Weak evidence. Confirmation test pending. |
| **One person factor gives a small, borderline gain (0.019 nats per screen).** | [Q04](studies/q04-price-list-factors/SUMMARY.md) | Do a person's answers on some price-list screens help to predict where the person switches on a different family of screens? | One person factor adds a small gain (0.019 nats per screen, fixed-gain 90% CI 0.002 to 0.035). This CI is likely too narrow. After refit widening it includes zero, so the result is borderline. Men and women differ (0.043 against -0.003). The predicted probabilities are too sharp. The second script did not confirm 121 of 253 key numbers. | Exploratory pilot (200 persons). Weak evidence. Confirmation not started. |
| **Individual models predict the next mood rating better than population models (0.62 nats per rating).** | [B22](studies/b22-new-id-mood-prediction/SUMMARY.md) | For a new id in the phone game, how much do individual happiness models gain over population models when they predict the next mood rating? | The individual model beats its population model by 0.62 nats per rating (95% CI 0.60 to 0.63). It also beats a rule that expects the last rating again, by 0.41. The gain grows with ratings seen. It can come from slider habits, not mood. Up to 0.57 of test ids share a profile with a training id. | Exploratory. Moderate evidence for 6 of 8 predictions, weak for dynamics and calibration. Confirmation not started. |
| **A change of agent names showed no clear effect (0 of 22 contrasts).** | [C40](studies/c40-agent-names/SUMMARY.md) | If only the names of AI agents change and their role texts stay the same, do accuracy, critique and deference change? | No contrast shows a difference after Holm correction (0 of 22). An authority label ("Zeus") did not raise deference (-0.6 points, 95% CI -3.9 to 2.5). Two deference contrasts are equivalent within 5 points, one just inside. The accuracy part is too small to show an effect or its absence. Inconclusive does not mean no effect. One Claude model only. No re-check script. | Exploratory. Weak evidence. Confirmation not started. |

See Runs below for every study, including stopped ones.

> [!WARNING]
> The re-check is a code check. It is not an independent replication. In all studies, some rules were set while results were visible. The study plans are not public pre-registrations. No novelty claim is made.

## Runs

<details>
<summary><b>All study projects in the pipeline (status on 12 Nov 2026, B22 and C40 on 16 Nov 2026)</b></summary>

<br>

| Card | Question | Status |
|---|---|---|
| B20 | Do happiness ratings follow a stable personal pattern across repeated plays of a phone game? | Reported. [Published](studies/b20-rating-stability/SUMMARY.md). |
| Q04 | Do a person's answers on some price-list screens help to predict where the person switches on a different family of screens? | Reported. [Published](studies/q04-price-list-factors/SUMMARY.md). |
| B22 | For a new id in the phone game, how much do individual happiness models gain over population models when they predict the next mood rating? | Reported. [Published](studies/b22-new-id-mood-prediction/SUMMARY.md). |
| B31 | How stable are happiness-model parameters across repeated plays, and how much change is more than estimation noise? | Running at the data stage. |
| C33 | In AI agent logs, does the risk of the earliest step error rise as the context fills? | Paused at the question stage. |
| C35 | On AutumnBench, is Gemini 2.5 Flash worse than Gemini 2.5 Pro by more than a fixed margin? | Paused at the question stage. |
| C36 | Exploratory version of C33. | Stopped. Main number not estimable from the data. |
| C37 | Exploratory version of C35. | Paused at the data stage. |
| C38 | Earlier card for the C39 question. | Stopped. Duplicate of C39. |
| C39 | On AutumnBench deposit B, how does spend differ by challenge type across vendors? Descriptive only. | Running, just started. |
| C40 | If only the names of AI agents change and their role texts stay the same, do accuracy, critique and deference change? | Reported. [Published](studies/c40-agent-names/SUMMARY.md). |
| Study 1 (no card id) | How does mood couple to later choices? Planned as a confirmatory study. | Paused at the design stage. |

The labs also hold candidate cards. These have not started as studies, so the table does not show them.

</details>

## Read more

- [METHOD.md](METHOD.md): how the pipeline works, its limits and a glossary
- [DATA.md](DATA.md): data sources, licences and how to run the scripts
- [CITATION.cff](CITATION.cff): how to cite this work

<details>
<summary><b>What a study folder contains</b></summary>

<br>

| Path | Content |
|---|---|
| `SUMMARY.md` | The result on one screen, with known problems |
| `report-full.md` | The full record: every number, claim, deviation and cost |
| `plan/` | The study card and the analysis plan, written before the main analysis |
| `code/` | The analysis script and the re-check script |
| `results/` | All result numbers and figures |
| `audit/` | The interpretation rounds |

The full reports and records are copied from the pipeline. They are unchanged except for a few operational lines. These are marked "[operational detail removed]". Some record lines are cut mid-word in the source. They contain run ids, task numbers and commit hashes. These refer to the private pipeline repo. Some records describe the re-check in stronger words than this page. Step 5 in [METHOD.md](METHOD.md) gives its exact meaning.

</details>

## Licence

Code: MIT ([LICENSE](LICENSE)). Text and figures: CC BY 4.0 ([LICENSE-text](LICENSE-text)). The data is not included. It keeps its own licence.
