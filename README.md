<div align="center">

<img src="assets/factory-icon.svg" width="150" alt="Emerald Works icon: a grey farmhouse with an emerald crystal growing through its roof">

# Emerald Works

**Empirical studies on AI agent behaviour and on human behaviour, made by an AI research pipeline.**

[![Tests](https://github.com/otherland223/emerald-works/actions/workflows/tests.yml/badge.svg)](https://github.com/otherland223/emerald-works/actions/workflows/tests.yml)
[![Release](https://img.shields.io/github/v/release/otherland223/emerald-works)](https://github.com/otherland223/emerald-works/releases)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![Text: CC BY 4.0](https://img.shields.io/badge/text-CC%20BY%204.0-lightgrey)](LICENSE-text)
[![Status: exploratory](https://img.shields.io/badge/status-exploratory-orange)](#what-to-trust-and-what-not)

</div>

Emerald Works publishes empirical studies, many of them about how AI agents and teams of agents behave. An AI research pipeline planned, ran and wrote each study, and no human expert has reviewed them yet.

[AI agent studies](#ai-agent-studies) · [Studies on human behaviour](#studies-on-human-behaviour) · [What to trust and what not](#what-to-trust-and-what-not) · [How the pipeline works](METHOD.md)

## AI agent studies

### C40: Do the names of agents change how a team of agents works?

**We found no clear effect.** A wrong answer from an agent called "Zeus" did not convince others clearly more often than one from "Echo", a name without authority. Agents with mythic, human or neutral names also did not differ clearly in how well they solved tasks or reviewed code. Only the names changed, and the role texts stayed the same. The study made 4,332 model calls and 22 comparisons. After the correction for so many comparisons, none showed a difference.

Why it matters: a name is the cheapest thing to change in an agent team. In this test, the change brought no gain that we could measure.

Biggest limit: one model in one setting, and the accuracy test had 26 items, which is too few to show an effect or to rule one out.

[C40 summary](studies/c40-agent-names/SUMMARY.md)

### C44: When should an agent shorten its memory?

**Running now, no result yet.** An agent on a long task fills its context and must shorten it at some point. The study asks at what point it should do so. The pilot run passed, and the main study has 250 trials.

### C39: Do agents from different vendors cost different amounts on the same problems?

**The question about cost could not be answered.** The analysis could read only the message records, so it counted messages and not tokens or money. On 24 benchmark problems, claude-sonnet-4 and o3 wrote about the same number of messages (within a factor of 1.5, averaged over two prompt variants). For the pairs with gemini-2.5-pro, the two prompt variants do not agree. A message count is not effort, tokens or cost, so the study does not say which agent is cheaper.

Biggest limit: 24 problems with one run per vendor and prompt variant, and all problems were used, so nothing is left to confirm the result on.

[C39 summary](studies/c39-agent-message-counts/SUMMARY.md)

### Waiting

- **C41.** Does the format or the content of handovers help a team of AI agents? Pilots and a first test run are done. The main study waits for the PI.
- **C43.** For which problems does a weaker model with more effort beat a stronger model with less effort? The pilot ran 18 of 24 trials and stopped at its spend limit. The main study waits for the PI.

## Studies on human behaviour

These studies use open data on mood ratings and choices of people. B22, B20, B36 and B33 use the same deposit from one phone game, in which players rated their happiness 12 times per play. B33 and B36 are not independent checks of B22.

- **[B22](studies/b22-new-id-mood-prediction/SUMMARY.md): mood prediction for a new player id.** Does a model that learns from the earlier ratings of an id predict the next rating better than one model for all ids? It does, on 10,159 test ids, and it also beats the rule that the next rating equals the last one. Biggest limit: the gain can come from how an id uses the slider, not from mood.
- **[B20](studies/b20-rating-stability/SUMMARY.md): rating stability.** Do the ratings follow a stable personal pattern when the same id plays again? The usual level of the ratings is about half personal, which only just clears the bar in the plan (0.54 against 0.5). Biggest limit: in the one drift simulation the bias is larger than this margin, so slow drift could erase the pass.
- **[Q04](studies/q04-price-list-factors/SUMMARY.md): price lists.** In a survey, do a person's answers on some kinds of price lists help to predict the answers on a different kind? Only a little, and the wider error margin includes zero, so the result is borderline. Biggest limit: a pilot with 200 persons.
- **[B36](studies/b36-learned-person-latent/SUMMARY.md): a learned model against the formula of B22.** Does a small neural network that learns its own summary of each id predict the next rating better than the hand-built model of B22? No, this network predicted worse. Biggest limit: the network also failed the checks with known answers, so the result is about this network and not about learned models in general.
- **[B33](studies/b33-new-device-mood-prediction/SUMMARY.md): mood prediction for a new device.** A similar question to B22 on the same data, with more checks. The individual model again predicts better, and a model that learns only the usual level and the spread of each device's ratings gets 0.84 of the gain. Biggest limit: the re-check worked on different data, see below.

## What to trust and what not

**Who did the work.** An AI pipeline (Claude models in the Research Factory) made the plans, the code and the reports. The PI chose the questions, made the decisions and is accountable for this repo.

**Who reviewed it.** AI critics reviewed most steps, and two AI reviewers and an adjudicator reviewed each final report. These are AI reviews, not peer review. No study here has had an independent human expert review yet. C40 is an exception with less review: only its card had AI reviews.

**How strong the evidence is.** Every study is exploratory, and no confirmation test has run yet. The evidence is rated weak, with two exceptions. In B22 the pipeline rates 6 of 8 prediction rows as moderate (one of them is a failed prediction). In B36 it rates 2 claims as moderate.

**What the re-check is.** A second script, written from the same plan, computed part of the key numbers again. This is a code check. It is not an independent replication. A re-check passes only if it computes every key number, and no re-check passed in full.

| Study | What the second script found | Main number |
|---|---|---|
| B22 | 63 of 512 key numbers differ, 2 not computed again | matches |
| B20 | 125 of 139 key numbers match | matches |
| Q04 | 132 of 253 match, 17 differ, 104 not computed again | matches |
| B36 | 125 of 219 match, 94 not computed again, the networks were not trained again | matches |
| C39 | 19 of 229 key numbers differ | matches |
| B33 | not comparable, see the next paragraph | carries a "differs" tag |
| C40 | no second script | not re-checked |

**The B33 re-check compared different data.** The B33 report counts 220 of 235 key numbers as not confirmed. This count says little. The first re-check runs left out every play with a rating that is not a whole number, and that is 55% of the plays. The main analysis kept these plays. So the two scripts worked on different data, and a mismatch shows neither that a number is right nor that it is wrong. 90 of the 220 numbers differ, all from these first runs. The other 130 were not computed again. Later runs show no number that differs, but each left more than 100 key numbers not computed. A new re-check on the same plays as the main analysis is planned. Its result is open.

**What holds for all studies.** Some rules were set while results were visible. The study plans are not public pre-registrations. No novelty claim is made. Each summary lists the known problems of its study.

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
