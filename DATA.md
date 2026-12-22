# Data

> [!IMPORTANT]
> This repo includes no data. Download it from the source.

| Study | Dataset | Source | Licence |
|---|---|---|---|
| B20 | Rutledge, Risky decision and happiness task (The Great Brain Experiment smartphone app), version 4 | [Zenodo record 4421847](https://zenodo.org/records/4421847) | CC0 1.0 |
| B22 | Same deposit as B20 (also Dryad doi 10.5061/dryad.prr4xgxkk) | [Zenodo record 4421847](https://zenodo.org/records/4421847) | CC0 1.0 |
| B33 | Same deposit as B20 | [Zenodo record 4421847](https://zenodo.org/records/4421847) | CC0 1.0 |
| B36 | Same deposit as B20 | [Zenodo record 4421847](https://zenodo.org/records/4421847) | CC0 1.0 |
| Q04 | Econographics replication data (YouGov, one wave), version 1 | [Harvard Dataverse, doi 10.7910/DVN/IGVOFO](https://doi.org/10.7910/DVN/IGVOFO) | CC0 1.0 |
| C39 | Anonymous, AutumnBench Experiments, version 3 (agent message histories) | [Zenodo, doi 10.5281/zenodo.17728515](https://doi.org/10.5281/zenodo.17728515) | CC BY 4.0 |
| C40 | Own test items, made by a script with fixed seeds (no outside data, no human data) | [`gen_items_main.py`](studies/c40-agent-names/code/gen_items_main.py) | Items CC BY 4.0, code MIT |

## The GBE deposit

The deposit is public under CC0. It uses anonymous sequential ids. It also has a file with depression questionnaire data (`depData`). B20, B22, B33 and B36 do not use that file. We give no legal opinion on the data protection status of the deposit.

## Exploration and confirmation split (B20, B22, B33 and B36)

The pipeline split the ids once, at random, 60 to 40. The exploration part has 28,386 ids. The confirmation part has 18,681 ids. B20, B22, B33 and B36 used only the exploration part. B22, B33 and B36 split the exploration ids again, by a fixed hash, into training ids and test ids. B33 has its own validity rules and hash split, so its test set (14,171 devices) differs from the B22 test set (10,159 ids). B36 uses the B22 split rule and validity rules. The pipeline checked that its test set has the B22 count (10,159 ids).

> [!WARNING]
> The confirmation data is public in the deposit. It is sealed only inside our pipeline. We will publish the split when we run the confirmation test. Until then, a run on the full deposit gives different numbers.

## The Econographics deposit (Q04)

The deposit is public under CC0. YouGov collected the data in one wave. The pipeline did not check the YouGov contract terms. Read the terms tab on Dataverse before any use beyond research. We give no legal opinion on the data protection status of the deposit.

The pipeline split the persons once, at random, 60 to 40, into an exploration part and a confirmation part. A first split was withdrawn. The data file wrote the person id (caseid) in scientific notation, so the same persons were in both parts. The pipeline replaced the split, and no agent read the first split. Q04 used only a pilot of 200 persons from the exploration part. The confirmation part stays locked. The pipeline has not used it.

> [!WARNING]
> The split is not public. A run on the full deposit draws a different pilot and gives different numbers.

## The C40 items

C40 uses no outside data. A script makes all items and computes every answer in code. The items are test items for analysis only. The item files are not in this repo. The script makes them again with the sha256 hashes in the C40 plan. The public copy cannot repeat the overlap check against the pilot items, because those items are not in this repo. The raw call records with the model outputs are not in this repo.

## The AutumnBench Experiments deposit (C39)

The deposit is public under CC BY 4.0. Zenodo lists the creator as "Anonymous". It holds message histories of AI agent runs and their prompt variants. It contains no human players. C39 read only a table of message records that the pipeline made from the deposit. It did not read the result files, the server logs or the action files. C39 used all 24 problems, so there is no confirmation part.

## Rules for use

- Do not try to re-identify a person in the data.
- Do not link the data to other data about the same people.

## Run the B20 scripts

1. Get `subjData.tsv`. The pipeline converted this table from the `subjData` structure in the deposit. It has only the exploration ids. The scripts expect it at `/data/gbe-risk-happiness/subjData.tsv`.
2. Get `vocabulary.csv` from `code/vocabulary.csv`. The scripts expect it at `/job/vocabulary.csv`.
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

## Run the B33 scripts

1. Get `subjData.tsv` as for B20. The scripts expect it at `/data/gbe-risk-happiness/subjData.tsv`. It has only the exploration ids.
2. Get `code/vocabulary.csv`. The analysis script expects it at `/job/vocabulary.csv`.
3. In `code/analysis.py`, set `TABLE` and `VOCAB` near the top to your copies. In `code/rederive.py`, change `ROOT`.
4. Set the environment variable `FACTORY_SANDBOX_S` to a time budget in seconds. The analysis script stops if it is not set. `rederive.py` uses 1800 seconds if it is not set. The refit runs are long and use several processes.
5. Keep `code/factoryplot.py` next to the scripts. The scripts write results and figures to `/out/`. To keep checkpoints and allow a resume, set `FACTORY_CKPT=/ckpt` and `FACTORY_CKPT_RUN` to a run name.
6. Run `analysis.py`, then `rederive.py`. Both write `/out/results.json`, so copy it away between the two runs.

> [!NOTE]
> Until the split is public, you cannot reproduce the numbers exactly. A run on the full deposit mixes in the held-back ids.

## Run the B36 scripts

1. Get `subjData.tsv` as for B20. The analysis script expects it at `/data/gbe/subjData.tsv`. It has only the exploration ids.
2. Get `code/vocabulary.csv`. The analysis script expects it at `/job/vocabulary.csv`.
3. In `code/analysis.py`, set `DATA` and `VOCAB` near the top to your copies. In `code/rederive.py`, change `DATA` (the folder with the table) and `DUMP` (the folder with the saved arrays of the analysis run).
4. Set the environment variable `FACTORY_SANDBOX_S` to a time budget in seconds. The analysis script stops if it is not set. `rederive.py` uses 1800 seconds if it is not set.
5. Keep `code/factoryplot.py` next to the scripts. The scripts write results and figures to `/out/`. To keep checkpoints and allow a resume, set `FACTORY_CKPT=/ckpt` and `FACTORY_CKPT_RUN` to a run name.
6. Run `analysis.py`. The full run is long. When the time budget is used, the script stops with exit code 75. Run it again to continue from the checkpoints.
7. Copy the `dump_*` files from `/out/` to the `DUMP` folder. Copy `/out/results.json` away. Then run `rederive.py`.
8. The word "blind" in the code means a second, separately written script. It is a code check (see step 5 in [METHOD.md](METHOD.md)).

> [!NOTE]
> Until the split is public, you cannot reproduce the numbers exactly. A run on the full deposit mixes in the held-back ids. `rederive.py` checks the saved arrays against the sha256 values of the pipeline run. With other data, this check stops the script. The saved arrays contain the test ids. They are not in this repo.

## Run the C39 scripts

1. Get the deposit from Zenodo. The scripts expect a table of message records at `/data/autumnbench-experiments/records.tsv`. The pipeline made this table from the deposit. The table is not in this repo.
2. Get `code/vocabulary.csv`. The analysis script expects it at `/job/vocabulary.csv`.
3. In `code/analysis.py`, set `DATA_ROOT` and `VOCAB` near the top. In `code/rederive.py`, change `ROOT`.
4. Keep `code/factoryplot.py` next to the scripts. Run `analysis.py`, then `rederive.py`. Both write `/out/results.json`, so copy it away between the two runs. The folder `/out/` is fixed in `code/factoryplot.py`.

> [!NOTE]
> Without the pipeline's records table you must build it from the deposit first. The column names are in `code/vocabulary.csv`. `analysis.py` stops if the table does not have exactly 21,546 rows (`EXPECTED_ROWS`). To get the published numbers, put only `records.tsv` under the data folder. If raw deposit files are there too, the scripts run extra checks and the numbers change.

## Run the C40 scripts

1. In `code/`, run `python3 gen_items_main.py --seed 5040 --prefix items_main --na 26 --nb 300 --nc 170`. It writes the 3 item files next to the script.
2. Get Claude Code 2.1.319 and log in. Give the path of the binary with `--claude-bin` or the environment variable `FACTORY_CLAUDE_BIN`.
3. Run `python3 run_c40_main.py --dry-run`. It shows the planned calls and makes no call.
4. Run `python3 run_c40_main.py`. The main run made 4,313 call attempts and cost about 206 USD. The script stops new calls at 248 USD (`--max-usd`). The main run added the calibration spend with `--spent-before 0.268`. The script writes `runs/<YYYYMMDD>-main/calls.jsonl` in the current folder.
5. Run `python3 analyze_c40_main.py runs/<YYYYMMDD>-main/calls.jsonl --out results > results.md`. The script writes `results.json`. It prints the tables, and the redirect saves them as `results.md`.

> [!NOTE]
> Model outputs change from run to run. A new run gives new numbers, not the same numbers. The scripts changed only in their local paths for publication.
