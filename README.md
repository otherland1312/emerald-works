<p align="center"><img src="assets/factory-icon.svg" width="160" alt="Research Factory icon: a grey farmhouse with an emerald crystal growing through its roof"></p>

# Factory studies

Empirical studies on open behavioural data, run by an AI research pipeline with human decisions at fixed points.

## How these studies were made

An AI system (Claude models in a pipeline called the Research Factory) wrote the study plans, analysis code and reports. AI critics reviewed each step. A second script re-computed the key numbers.

The PI chose the questions, made the decisions the pipeline asked for, and is accountable for what is published here. The reviews in this repo are AI reviews, not peer review. No study here has had an independent human expert review yet.

## Studies

| Study | Question | Answer in one line | Status |
|---|---|---|---|
| [B20](studies/b20-rating-stability/SUMMARY.md) | Do happiness ratings follow a stable personal pattern across repeated plays of a phone game? | Rating level passes the stability bar narrowly (0.54 against 0.5), a margin that one drift simulation would erase. The response to wins and losses changes a lot between plays. | Exploratory, weak evidence, confirmation test pending |

More studies will follow. We will list every study the pipeline ran here, including stopped and failed ones.

## What each study folder contains

- `SUMMARY.md`: the result on one screen, with known problems
- `report-full.md`: the full record, with every number, claim, deviation and cost
- `plan/`: the study card and the analysis plan. These are plans written before the main analysis, not public pre-registrations.
- `code/`: the analysis script and the re-check script
- `results/`: all result numbers and figures
- `audit/`: interpretation rounds

The full reports and records are copied unchanged from the pipeline. They contain run ids, task numbers and commit hashes that refer to the private pipeline repo. Some records call the re-check "blind". It is not blind in the strict sense, see step 5 in METHOD.md. No novelty claim is made.

See [METHOD.md](METHOD.md) for how the pipeline works and [DATA.md](DATA.md) for data sources and licences.

## Licence

Code: MIT ([LICENSE](LICENSE)). Text and figures: CC BY 4.0 ([LICENSE-text](LICENSE-text)). The data is not included and keeps its own licence.

To cite this work, see [CITATION.cff](CITATION.cff).
