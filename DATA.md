# Data

> [!IMPORTANT]
> This repo includes no data. Download it from the source.

| Study | Dataset | Source | Licence |
|---|---|---|---|
| B20 | Rutledge, Risky decision and happiness task (The Great Brain Experiment smartphone app), version 4 | [Zenodo record 4421847](https://zenodo.org/records/4421847) | CC0 1.0 |
| B22 | Same deposit as B20 (also Dryad doi 10.5061/dryad.prr4xgxkk) | [Zenodo record 4421847](https://zenodo.org/records/4421847) | CC0 1.0 |
| Q04 | Econographics replication data (YouGov, one wave), version 1 | [Harvard Dataverse, doi 10.7910/DVN/IGVOFO](https://doi.org/10.7910/DVN/IGVOFO) | CC0 1.0 |

## The GBE deposit

The deposit is public under CC0. It uses anonymous sequential ids. It also has a file with depression questionnaire data (`depData`). B20 and B22 do not use that file. We give no legal opinion on the data protection status of the deposit.

## Exploration and confirmation split (B20 and B22)

The pipeline split the ids once, at random, 60 to 40. The exploration part has 28,386 ids. The confirmation part has 18,681 ids. B20 and B22 used only the exploration part. B22 split the exploration ids again, by a fixed hash, into training ids and test ids.

> [!WARNING]
> The confirmation data is public in the deposit. It is sealed only inside our pipeline. We will publish the split when we run the confirmation test. Until then, a run on the full deposit gives different numbers.

## The Econographics deposit (Q04)

The deposit is public under CC0. YouGov collected the data in one wave. The pipeline did not check the YouGov contract terms. Read the terms tab on Dataverse before any product use. We give no legal opinion on the data protection status of the deposit.

The pipeline split the persons once, at random, 60 to 40, into an exploration part and a confirmation part. A first split was withdrawn. The data file wrote the person id (caseid) in scientific notation, so the same persons were in both parts. The pipeline replaced the split, and no agent read the first split. Q04 used only a pilot of 200 persons from the exploration part. The confirmation part stays locked. The pipeline has not used it.

> [!WARNING]
> The split is not public. A run on the full deposit draws a different pilot and gives different numbers.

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

## Run the B22 scripts

1. Get `subjData.tsv` as for B20. The scripts expect it at `/data/gbe-dryad-prr4xgxkk/subjData.tsv`. It has only the exploration ids.
2. Get `code/vocabulary.csv`. The analysis script expects it at `/job/vocabulary.csv`.
3. In `code/analysis.py`, set `DATA` and `VOCAB` at the top to your copies.
4. In `code/rederive.py`, change `ROOT` at the top.
5. Set the environment variable `FACTORY_SANDBOX_S` to a time budget in seconds. The pipeline allowed one run up to 6 hours. `analysis.py` applies its time check only when this variable is set. `rederive.py` uses 21600 seconds if it is not set.
6. To keep checkpoints and allow a resume, set `FACTORY_CKPT=/ckpt`.
7. Run `analysis.py`, then `rederive.py`. Both write `/out/results.json`, so copy it away between the two runs. The output folder `/out/` is fixed in `analysis.py` and `code/factoryplot.py`.

> [!NOTE]
> Until the split is public, you cannot reproduce the numbers exactly. A run on the full deposit mixes in the held-back ids.

## Run the Q04 scripts

1. Get `econographics.tab` from the deposit. The scripts expect it at `/data/econographics/econographics.tab`. The pipeline gave the script only the exploration persons.
2. Get `code/vocabulary.csv`. The analysis script expects it at `/job/vocabulary.csv`.
3. In `code/analysis.py`, set `TABLE_PATH`, `VOCAB_PATH` and `OUT_DIR` at the top to your copies.
4. In `code/rederive.py`, change `DATA` at the top.
5. Set the environment variable `FACTORY_SANDBOX_S` to a time budget in seconds. The analysis script stops if it is not set. The full run is long. The pipeline allowed one run up to 20 hours.
6. Run the scripts. They write results and figures to `/out/`.

> [!NOTE]
> The script draws the 200-person pilot from the persons in the table. With the full deposit, it draws a different pilot.
