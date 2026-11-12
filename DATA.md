# Data

> [!IMPORTANT]
> This repo includes no data. Download it from the source.

| Study | Dataset | Source | Licence |
|---|---|---|---|
| B20 | Rutledge, Risky decision and happiness task (The Great Brain Experiment smartphone app), version 4 | [Zenodo record 4421847](https://zenodo.org/records/4421847) | CC0 1.0 |

## The GBE deposit

The deposit is public under CC0. It uses anonymous sequential ids. It also has a file with depression questionnaire data (`depData`). B20 does not use that file. We give no legal opinion on the data protection status of the deposit.

## Exploration and confirmation split

The pipeline split the ids once, at random, 60 to 40. The exploration part has 28,386 ids. The confirmation part has 18,681 ids. B20 used only the exploration part.

> [!WARNING]
> The confirmation data is public in the deposit. It is sealed only inside our pipeline. We will publish the split when we run the confirmation test. Until then, a run on the full deposit gives different numbers.

## Rules for use

- Do not try to re-identify a person in the data.
- Do not link the data to other data about the same people.

## Run the B20 scripts

1. Get `subjData.tsv`. The pipeline converted this table from the `subjData` structure in the deposit. It has only the exploration ids. The scripts expect it at `/data/gbe-risk-happiness/subjData.tsv`.
2. Get `vocabulary.csv`. The scripts expect it at `/job/vocabulary.csv`.
3. In `code/analysis.py`, set `DATA_PATH` and `VOCAB_PATH` at the top to your copies.
4. `code/rederive.py` has the data folder in its code. Change it there too.
5. Set the environment variable `FACTORY_SANDBOX_S` to a time budget in seconds, for example `21600`.
6. Run the scripts. They write figures and results to `/out/`.

> [!NOTE]
> Until the split is public, you cannot reproduce the numbers exactly. A run on the full deposit mixes in the held-back ids.
