<div align="center">

<img src="assets/factory-icon.svg" width="150" alt="Emerald Works icon: a grey farmhouse with an emerald crystal growing through its roof">

# Emerald Works

**Empirical studies on open behavioural data and on AI agent behaviour, made by an AI research pipeline.**

[![Tests](https://github.com/otherland223/emerald-works/actions/workflows/tests.yml/badge.svg)](https://github.com/otherland223/emerald-works/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/otherland223/emerald-works)](https://github.com/otherland223/emerald-works/releases)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![Text: CC BY 4.0](https://img.shields.io/badge/text-CC%20BY%204.0-lightgrey)](LICENSE-text)
[![Status: exploratory](https://img.shields.io/badge/status-exploratory-orange)](#studies)

</div>

> [!IMPORTANT]
> An AI pipeline (Claude models in the Research Factory) made the plans, code and reports. AI critics reviewed most steps, and two AI reviewers and an adjudicator reviewed each final report. A second script re-checked part of the key numbers (see each study). No re-check passed in full. A re-check passes only if it computes every key number. C40 is an exception. Only its card had AI reviews, and no second script re-checked its numbers. The PI chose the questions, made the decisions and is accountable for this repo.
>
> These are AI reviews, not peer review. No study here has had an independent human expert review yet.

## Studies

### AI agent studies (Lab C)

These studies test how AI agents and teams of agents behave.

| Headline result | Study | Question | Details | Status |
|---|---|---|---|---|
| **claude-sonnet-4 and o3 wrote message counts within a factor of 1.5 of each other, averaged over two prompt variants (log ratio -0.09, 90% CI -0.29 to 0.11).** | [C39](studies/c39-agent-message-counts/SUMMARY.md) | On the same benchmark problems, do AI agents from different vendors write different numbers of messages? | The card asked about tokens and cost, but only message records could be read. On 24 AutumnBench problems, claude-sonnet-4 and o3 lie within the planned bound of a factor of 1.5. For the pairs with Gemini, the two prompt variants do not agree. A message count is not effort, tokens or cost. All 24 problems were used, so there is no holdout. | Exploratory. Weak evidence. Confirmation needs new data. |
| **A change of agent names showed no clear effect (0 of 22 contrasts).** | [C40](studies/c40-agent-names/SUMMARY.md) | If only the names of AI agents change and their role texts stay the same, do accuracy, critique and deference change? | No contrast shows a difference after Holm correction (0 of 22). An authority label ("Zeus") did not raise deference (-0.6 points, 95% CI -3.9 to 2.5). Two deference contrasts are equivalent within 5 points, one just inside. The accuracy part is too small to show an effect or its absence. Inconclusive does not mean no effect. One Claude model only. No re-check script. | Exploratory. Weak evidence. Confirmation not started. |


**In progress.** These agent studies run now. They have no results yet.

| Study | Question | Stage |
|---|---|---|
| C41 | Does the format or the content of handovers help a team of AI agents? | Pilots and a first test run done. The main study waits for the PI. |
| C43 | For which problems does a weaker model with more effort beat a stronger model with less effort? | Plan reviewed. Pilot run 18 of 24 trials, stopped at its spend limit. The main study waits for the PI. |
| C44 | At what point should an AI agent compact its context? Follow-up to the C42 pilot. | Plan reviewed. The pilot run passed. The main study (250 trials) waits for the PI. |

### Human behaviour studies (Lab B and Q04)

These studies use open data on mood ratings and choices of people.

| Headline result | Study | Question | Details | Status |
|---|---|---|---|---|
| **The rating level is stable, but only just (0.54 against a bar of 0.5).** | [B20](studies/b20-rating-stability/SUMMARY.md) | Do happiness ratings follow a stable personal pattern across repeated plays of a phone game? | Rating level passes the stability bar narrowly (0.54 against 0.5). One drift simulation would erase this margin. The response to wins and losses changes a lot between plays. | Exploratory. Weak evidence. Confirmation test pending. |
| **One person factor gives a small, borderline gain (0.019 nats per screen).** | [Q04](studies/q04-price-list-factors/SUMMARY.md) | Do a person's answers on some price-list screens help to predict where the person switches on a different family of screens? | One person factor adds a small gain (0.019 nats per screen, fixed-gain 90% CI 0.002 to 0.035). This CI is likely too narrow. After refit widening it includes zero, so the result is borderline. Men show 0.043 and women -0.003, but this difference is not shown (Holm p 0.077, and it does not survive refit widening). The predicted probabilities are too sharp. The second script did not confirm 121 of 253 key numbers. | Exploratory pilot (200 persons). Weak evidence. Confirmation not started. |
| **Individual models predict the next mood rating better than population models (0.62 nats per rating).** | [B22](studies/b22-new-id-mood-prediction/SUMMARY.md) | For a new id in the phone game, how much do individual happiness models gain over population models when they predict the next mood rating? | The individual model beats its population model by 0.62 nats per rating (95% CI 0.60 to 0.63). It also beats a rule that expects the last rating again, by 0.41. The gain grows with ratings seen. It can come from slider habits, not mood. Up to 0.57 of test ids share a profile with a training id. | Exploratory. The pipeline rates 6 of 8 prediction rows as moderate evidence (one of them a failed prediction), weak for dynamics and calibration. Confirmation not started. |
| **The individual model beats the population model (0.62 to 0.64 nats per rating), but most of the gain is each device's rating level and spread, and the re-check confirms few numbers.** | [B33](studies/b33-new-device-mood-prediction/SUMMARY.md) | For a new device in the phone game, how much does an individual happiness model gain over a population model, and are its predictions calibrated? | Same deposit and a similar question as B22, so not an independent check. The individual model beats the population model (widened 95% interval 0.62 to 0.64 nats per rating). A model with only an individual level and spread carries 0.84 of the gain. The calibration checks are inconclusive. 220 of 235 key numbers are not confirmed by the re-check. Most of these tags come from a re-check on a different sample. | Exploratory. Weak evidence. Confirmation not started. |
| **A learned person summary (JEPA) predicted the next mood rating worse than the individual model of B22 (-0.36 nats per rating), but the network also failed the checks with known answers.** | [B36](studies/b36-learned-person-latent/SUMMARY.md) | Does a person summary learned with a JEPA objective predict the next mood rating better than the individual model of B22? | The gain of the learned model J over the individual model H is -0.36 nats per rating (95% CI -0.37 to -0.35). J also lost to H on ratings that H generated, so the result is about this network, not about learned models in general. The note at the top of the full report is out of date: the latest re-check matched all 125 of 219 key numbers that it computed. Same deposit and split rule as B22, so this is a set-up check, not a confirmation of B22. | Exploratory. Weak evidence, moderate for 2 claims. Confirmation not started. |

See Runs below for every study, including stopped ones.

> [!WARNING]
> The re-check is a code check. It is not an independent replication. In all studies, some rules were set while results were visible. The study plans are not public pre-registrations. No novelty claim is made.

## Runs

<details>
<summary><b>All study projects in the pipeline (status on 22 Dec 2026)</b></summary>

<br>

**AI agent studies (Lab C)**

| Card | Question | Status |
|---|---|---|
| C33 | In AI agent logs, does the risk of the earliest step error rise as the context fills? | Paused at the question stage. |
| C35 | On AutumnBench, is Gemini 2.5 Flash worse than Gemini 2.5 Pro by more than a fixed margin? | Paused at the question stage. |
| C36 | Exploratory version of C33. | Stopped. Main number not estimable from the data. |
| C37 | Exploratory version of C35. | Paused at the data stage. |
| C38 | Earlier card for the C39 question. | Stopped. Duplicate of C39. |
| C39 | On AutumnBench deposit B, how does spend differ by challenge type across vendors? Descriptive only. | Reported for message counts only. Spend could not be read. [Published](studies/c39-agent-message-counts/SUMMARY.md). |
| C40 | If only the names of AI agents change and their role texts stay the same, do accuracy, critique and deference change? | Reported. [Published](studies/c40-agent-names/SUMMARY.md). |
| C41 | Does the format or the content of handovers help a team of AI agents? | Pilots done. The first test run of the main study passed. The main study waits for the PI. |
| C42 | When should an AI agent compact its context? | Pilot done. Follow-up is C44. |
| C43 | For which problems does a weaker model with more effort beat a stronger model with less effort? | Pilot run 18 of 24 trials. The main study waits for the PI. |
| C44 | Follow-up to C42: at what point should an AI agent compact its context? | Pilot run passed. The main study waits for the PI. |

**Human behaviour studies (Lab B and Q04)**

| Card | Question | Status |
|---|---|---|
| B20 | Do happiness ratings follow a stable personal pattern across repeated plays of a phone game? | Reported. [Published](studies/b20-rating-stability/SUMMARY.md). |
| Q04 | Do a person's answers on some price-list screens help to predict where the person switches on a different family of screens? | Reported. [Published](studies/q04-price-list-factors/SUMMARY.md). |
| B22 | For a new id in the phone game, how much do individual happiness models gain over population models when they predict the next mood rating? | Reported. [Published](studies/b22-new-id-mood-prediction/SUMMARY.md). |
| B31 | How stable are happiness-model parameters across repeated plays, and how much change is more than estimation noise? | Stopped at the analysis stage. It failed its own sanity check after two plan changes. |
| B33 | For a new device in the phone game, how much does an individual happiness model gain over a population model, and are its predictions calibrated? | Reported. [Published](studies/b33-new-device-mood-prediction/SUMMARY.md). |
| B36 | Does a person summary learned with a JEPA objective predict the next mood rating better than the individual model of B22? | Reported. [Published](studies/b36-learned-person-latent/SUMMARY.md). |
| Study 1 (no card id) | How does mood couple to later choices? Planned as a confirmatory study. | Paused at the design stage. |

The labs also hold candidate cards. These have not started as studies, so the table does not show them.

</details>

## Read more

- [METHOD.md](METHOD.md): how the pipeline works, its limits and a glossary
- [DATA.md](DATA.md): data sources, licences and how to run the scripts
- [CHANGES.md](CHANGES.md): what changed in each version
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

The full reports and records are copied from the pipeline. They are unchanged except for a few operational lines, marked "[operational detail removed]", and a few small edits for this repo. These edits are an editor's note on the word "blind", file paths changed to this repo's layout, and placeholders in angle brackets put in code format so that GitHub shows them. Some record lines are cut mid-word in the source. They contain run ids, task numbers and commit hashes. These refer to the private pipeline repo. Some records describe the re-check in stronger words than this page. Step 5 in [METHOD.md](METHOD.md) gives its exact meaning.

</details>

## Checks and releases

Each push runs quick checks on GitHub. They test that links work, that the pages follow the house style, that JSON and Python files can be read, and that no local paths, emails or keys are in the files. They do not run the analyses, because the data is not in this repo. Each version is a [release](https://github.com/otherland223/emerald-works/releases) with its notes from [CHANGES.md](CHANGES.md).

## Licence

Code: MIT ([LICENSE](LICENSE)). Text and figures: CC BY 4.0 ([LICENSE-text](LICENSE-text)). The data is not included. It keeps its own licence.
