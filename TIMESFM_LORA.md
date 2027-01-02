# Does low-rank adaptation improve TimesFM 2.5 on the IBEX 35?

[Daily results](https://storstark3000.github.io/ibex35-forecasting/#timesfm-lora) · [Monthly results](https://storstark3000.github.io/ibex35-forecasting/monthly.html#timesfm-lora) · [Python experiment](timesfm_lora.py) · [Paired results](timesfm_lora.csv)

We fitted two separate adapters to the price index, using closing prices only. The daily model forecasts the next session. The monthly model forecasts two horizons together from the same origin. Each original and adapted pair receives identical windows and is evaluated on identical dates.

## Design

| Frequency | Fit period | Examples | Forecast input |
|---|---|---|---|
| Daily | 2 Jan 2024 to 29 Dec 2025 · 509 closes | 259 overlapping sequences of 250 plus one | Last 250 closes |
| Monthly | 30 Dec 2011 to 30 Nov 2021 · 120 closes | 23 overlapping sequences of 96 plus two | Last 120 closes |

Shorter monthly training contexts leave targets inside the initial period. We freeze the parent network, insert rank-four adapters with multiplier two on the attention output projections of the final four transformer layers and initialise the second factor to zero. Each run updates 40,960 parameters with 12 AdamW steps, learning rate 0.0002, weight decay 0.01, gradient norm cap 1, batches of eight with replacement and seed 35. This is a fixed exploratory configuration with no search over evaluation outcomes.

The training objective is mean absolute median forecast error divided by each input window’s standard deviation. It does not optimise direction directly. We reproduce TimesFM normalisation, patch masks and sign-flip averaging for the differentiable pass. Evaluation uses the standard forecast interface. Removing the adapters must recover the original estimates. The prior baseline series and target dates were checked separately against the saved runs.

## Paired results

### Next session · 30 Dec 2025 to 28 Dec 2026

| Method | Hits | Accuracy | Rises | Falls | MAE |
| --- | ---: | ---: | ---: | ---: | ---: |
| Last close | — | — | — | — | 154.20 |
| TimesFM 2.5 | 130/255 | 51.0% | 67/127 | 63/128 | 157.57 |
| TimesFM 2.5 + LoRA | 129/255 | 50.6% | 75/127 | 54/128 | 157.92 |

Daily LoRA reduced correct directions from 130 to 129. It caught eight more rises and nine fewer falls. Seventeen forecasts switched direction. MAE increased by 0.35 points. The 95% block interval for savings versus the original ranges from −1.24 to +0.54 points.

### One month · 30 Dec 2021 to 30 Nov 2026

| Method | Hits | Accuracy | Rises | Falls | MAE |
| --- | ---: | ---: | ---: | ---: | ---: |
| Last close | — | — | — | — | 415.09 |
| TimesFM 2.5 | 41/60 | 68.3% | 24/36 | 17/24 | 400.04 |
| TimesFM 2.5 + LoRA | 41/60 | 68.3% | 24/36 | 17/24 | 399.27 |

### Two months · 31 Jan 2022 to 30 Nov 2026

| Method | Hits | Accuracy | Rises | Falls | MAE |
| --- | ---: | ---: | ---: | ---: | ---: |
| Last close | — | — | — | — | 612.75 |
| TimesFM 2.5 | 35/59 | 59.3% | 22/38 | 13/21 | 636.45 |
| TimesFM 2.5 + LoRA | 35/59 | 59.3% | 22/38 | 13/21 | 635.31 |

Monthly LoRA changed the estimated levels but none of the directions. MAE fell by 0.78 points at one month and 1.15 at two. At two months, both versions still missed by more than the last close. The mean error correction tested separately had a larger effect on MAE.

In 10,000 paired circular block resamples (five trading days or six months), the central 95% ranges of the monthly MAE savings were +0.08 to +1.54 and +0.10 to +2.25 points. These intervals describe this run. They ignore selection among past experiments and variation across random seeds. All test periods have been examined before. Historical availability and pretraining overlap are unresolved. No reliable trading implication follows.

## Repeating the run

Use an isolated CPU environment with Python 3.12, PyTorch 2.16.0, timesfm 3.0.2, NumPy and pandas. Supply the [Google TimesFM 2.5 PyTorch checkpoint](https://huggingface.co/google/timesfm-2.5-200m-pytorch) as a local directory, plus authorised daily.csv and monthly.csv in the working directory. Each must contain date and close columns, ascending ISO trading dates and positive unadjusted IBEX price-index closes. Daily needs 764 rows from 2 January 2024 to 28 December 2026. Monthly needs 180 month-end observations from December 2011 to November 2026. Use the last trading date of each month. The script uses row positions for the split. Confirm the calendar matches the period table before running.

~~~sh
python timesfm_lora.py /path/to/checkpoint
~~~

Run in an empty output directory containing only the two input files and script. The run writes or replaces two local adapter files, three private forecast files and the aggregate CSV. Only the script and aggregate metrics are distributed. Blank direction fields identify forecasts with no directional call. Positive savings favour LoRA. The earlier direction and monthly comparison CSVs retain their original scope.
