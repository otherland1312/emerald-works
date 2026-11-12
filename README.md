<div align="center">

<img src="assets/factory-icon.svg" width="150" alt="Emerald Works icon: a grey farmhouse with an emerald crystal growing through its roof">

# Emerald Works

**Empirical studies on open behavioural data, made by an AI research pipeline.**

[![Code: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![Text: CC BY 4.0](https://img.shields.io/badge/text-CC%20BY%204.0-lightgrey)](LICENSE-text)
[![Status: exploratory](https://img.shields.io/badge/status-exploratory-orange)](studies/b20-rating-stability/SUMMARY.md)

</div>

> [!IMPORTANT]
> An AI pipeline (Claude models in the Research Factory) made the plans, code and reports. AI critics reviewed each step. A second script re-checked the key numbers. The PI chose the questions, made the decisions and is accountable for this repo.
>
> These are AI reviews, not peer review. No study here has had an independent human expert review yet.

## Studies

| Study | Question | Result | Status |
|---|---|---|---|
| [B20](studies/b20-rating-stability/SUMMARY.md) | Do happiness ratings follow a stable personal pattern across repeated plays of a phone game? | Rating level passes the stability bar narrowly (0.54 against 0.5). One drift simulation would erase this margin. The response to wins and losses changes a lot between plays. | Exploratory. Weak evidence. Confirmation test pending. |

This list will show every study that the pipeline runs. This includes stopped and failed studies.

> [!WARNING]
> The re-check is a code check. It is not an independent replication. Some B20 rules were set while results were visible. The study plans are not public pre-registrations. No novelty claim is made.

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

The full reports and records are copied unchanged from the pipeline. They contain run ids, task numbers and commit hashes. These refer to the private pipeline repo. Some records describe the re-check in stronger words than this page. Step 5 in [METHOD.md](METHOD.md) gives its exact meaning.

</details>

## Licence

Code: MIT ([LICENSE](LICENSE)). Text and figures: CC BY 4.0 ([LICENSE-text](LICENSE-text)). The data is not included. It keeps its own licence.
