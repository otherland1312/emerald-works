<div align="center">

<img src="assets/factory-icon.svg" width="150" alt="Emerald Works icon: a grey farmhouse with an emerald crystal growing through its roof">

# Emerald Works

**Experiments on how AI agents and teams of agents behave, made by an AI research pipeline.**

[![Tests](https://github.com/otherland223/emerald-works/actions/workflows/tests.yml/badge.svg)](https://github.com/otherland223/emerald-works/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/otherland223/emerald-works)](https://github.com/otherland223/emerald-works/releases)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![Text: CC BY 4.0](https://img.shields.io/badge/text-CC%20BY%204.0-lightgrey)](LICENSE-text)
[![Status: exploratory](https://img.shields.io/badge/status-exploratory-orange)](#what-to-trust-and-what-not)

</div>

Each study asks one question that somebody who builds agents has to decide. An AI research pipeline planned, ran and wrote the studies. No human expert has reviewed them yet, and each one lists its weak points.

[AI agent studies](#ai-agent-studies) · [Running and next](#running-and-next) · [Other studies](#other-studies) · [What to trust and what not](#what-to-trust-and-what-not) · [How the pipeline works](METHOD.md)

## AI agent studies

### C40: Do the names of agents change how a team of agents works?

**Names changed neither code review nor how often an agent gave in. The test of team accuracy was too small to tell.**

Many teams give their agents names like "Zeus" or "Athena". This study changed only the names and kept every role text the same.

- **The agents did use the names.** Teams with mythic names mentioned a name or a myth in 52% of their messages, the other teams in 1 to 4%.
- **Giving in.** An agent with the right answer met a peer with a wrong one. It took over the wrong answer in 8 to 9% of the trials, whatever the peer was called.
- **Code review.** A reviewer's precision stayed between 75 and 77% under all six sets of names, on 300 code modules each.

<p align="center">
<img src="studies/c40-agent-names/results/figures/giving-in-by-peer-name.svg" width="760" alt="How often an agent took over the wrong answer of a peer: 8.4% when the peer was called Zeus, 9.0% for Echo, 8.2% for Agent-2 and 8.8% without a name. The single groups lie between 7.1% and 10.6%.">
</p>

Of 22 planned comparisons, none showed a difference after the correction for so many comparisons. 2 were shown to be equal within 5 points, and 20 stayed open. The study made 4,332 model calls for about 207 USD.

Why it matters: if names mattered, every comparison of two agent set-ups would have to control them. In this test they did not.

Biggest limits: one model (claude-sonnet-5-5 in Claude Code), only one name with authority, and no test that this set-up can detect an effect of a label at all. Team accuracy had 26 items, which is too few to say anything.

[C40 summary](studies/c40-agent-names/SUMMARY.md)

## Running and next

| Study | Question | Status |
|---|---|---|
| C44 | An agent on a long task fills its context. At what point should it shorten it? | Running: 250 trials, the pilot passed. No result yet |
| C41 | Does the format or the content of a handover help a team of agents more? | Pilots and a first test run are done. The main study waits for the PI |
| C43 | For which problems does a weaker model with more effort beat a stronger model with less? | The pilot ran 18 of 24 trials and stopped at its spend limit. The main study waits for the PI |

## Other studies

**Did not answer its question: [C39](studies/c39-agent-message-counts/SUMMARY.md).** It asked whether agents from different vendors cost different amounts on the same problems. The analysis could read only the message records, so it counted messages and not tokens or money. On 24 benchmark problems, claude-sonnet-4 and o3 wrote about the same number of messages (within a factor of 1.5, averaged over two prompt variants). For the pairs with gemini-2.5-pro, the two prompt variants do not agree. Which agent is cheaper stays open. Biggest limit: 24 problems with one run per vendor and prompt variant, and all problems were used, so nothing is left to confirm the result on.

**Five studies on human behaviour**, from open data on mood ratings and price lists. B22 is the strongest: a model that learns from the earlier ratings of a player predicts the next rating better than one model for all players, on 10,159 test ids.

<details>
<summary><b>The five studies on human behaviour</b></summary>

<br>

These studies use open data on mood ratings and choices of people. B22, B20, B36 and B33 use the same deposit from one phone game, in which players rated their happiness 12 times per play. B33 and B36 are not independent checks of B22.

- **[B22](studies/b22-new-id-mood-prediction/SUMMARY.md): mood prediction for a new player id.** Does a model that learns from the earlier ratings of an id predict the next rating better than one model for all ids? It does, on 10,159 test ids, and it also beats the rule that the next rating equals the last one. Biggest limit: the gain can come from how an id uses the slider, not from mood.
- **[B20](studies/b20-rating-stability/SUMMARY.md): rating stability.** Do the ratings follow a stable personal pattern when the same id plays again? The usual level of the ratings is about half personal, which only just clears the bar in the plan (0.54 against 0.5). Biggest limit: in the one drift simulation the bias is larger than this margin, so slow drift could erase the pass.
- **[Q04](studies/q04-price-list-factors/SUMMARY.md): price lists.** In a survey, do a person's answers on some kinds of price lists help to predict the answers on a different kind? Only a little, and the wider error margin includes zero, so the result is borderline. Biggest limit: a pilot with 200 persons.
- **[B36](studies/b36-learned-person-latent/SUMMARY.md): a learned model against the formula of B22.** Does a small neural network that learns its own summary of each id predict the next rating better than the hand-built model of B22? No, this network predicted worse. Biggest limit: the network also failed the checks with known answers, so the result is about this network and not about learned models in general.
- **[B33](studies/b33-new-device-mood-prediction/SUMMARY.md): mood prediction for a new device.** A similar question to B22 on the same data, with more checks. The individual model again predicts better, and a model that learns only the usual level and the spread of each device's ratings gets 0.84 of the gain. Biggest limit: the re-check worked on different data, see [METHOD.md](METHOD.md#the-re-checks-study-by-study).

</details>

## What to trust and what not

**Who did the work.** An AI pipeline (Claude models in the Research Factory) made the plans, the code and the reports. The PI chose the questions, made the decisions and is accountable for this repo.

**Who reviewed it.** AI critics reviewed most steps, and two AI reviewers and an adjudicator reviewed each final report. These are AI reviews, not peer review. No study here has had an independent human expert review yet. C40 is an exception with less review: only its card had AI reviews.

**How strong the evidence is.** Every study is exploratory, and no confirmation test has run yet. The pipeline rates the evidence as weak, except for parts of B22 and B36, which it rates as moderate. Some rules were set while results were visible, the plans are not public pre-registrations, and no novelty claim is made.

**What was computed twice.** For six studies a second script, written from the same plan, computed part of the key numbers again. This is a check of the code and not an independent replication. The main number matched in five studies. No re-check computed every key number, and the one of B33 compared different data. [The re-checks study by study](METHOD.md#the-re-checks-study-by-study).

## All runs

<details>
<summary><b>All study projects in the pipeline (status on 22 Dec 2026, C44 on 30 Dec 2026)</b></summary>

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
| C44 | Follow-up to C42: at what point should an AI agent compact its context? | Pilot run passed. The main study runs now. No result yet. |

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
