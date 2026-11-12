# Data

No data is included in this repo. Download it from the source.

| Study | Dataset | Source | Licence |
|---|---|---|---|
| B20 | Rutledge, Risky decision and happiness task (The Great Brain Experiment smartphone app), version 4 | [Zenodo record 4421847](https://zenodo.org/records/4421847) | CC0 1.0 |

## About the GBE data

The deposit is public under CC0 and uses anonymous sequential ids. It also contains a file with depression questionnaire data (`depData`). B20 does not use that file. We give no legal opinion on the data protection status of the deposit.

## The exploration and confirmation split

The pipeline split the ids once, at random, 60 to 40, into an exploration part (28,386 ids) and a confirmation part (18,681 ids). B20 used only the exploration part. The confirmation data is public in the deposit, so it is sealed only inside our pipeline. We will publish the split when we run the confirmation test. Until then, someone who runs the scripts on the full deposit will get different numbers.

## Rules for use

- Do not try to re-identify anyone in the data.
- Do not link the data to other data about the same people.

## Running the B20 scripts

The scripts expect the file `subjData.tsv`, a table converted by the pipeline from the `subjData` structure in the deposit and limited to the exploration ids, at `/data/gbe-risk-happiness/subjData.tsv`. They also expect the file `vocabulary.csv` at `/job/vocabulary.csv`. Edit `DATA_PATH` and `VOCAB_PATH` at the top of `code/analysis.py` to point at your copies. `code/rederive.py` has the data folder written into its code, so edit it there as well. Until the split is published, the numbers cannot be reproduced exactly, and running on the full deposit mixes in the held-back ids. Set the environment variable `FACTORY_SANDBOX_S` to a time budget in seconds, for example `21600`. Figures and results are written to `/out/`.
