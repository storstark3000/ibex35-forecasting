# IBEX 35 · Daily and monthly forecasting

Can a model predict the next close more accurately than the last observed price? Does a smaller error also mean a better call on direction? This independent study asks both questions at two frequencies.

| Choose a study | Target and sample | Start here |
|---|---|---|
| **[Daily](https://storstark3000.github.io/ibex35-forecasting/)** | Next trading session · 255 direct or 250 matched sessions | [Eight experiments](#daily-study) · [Methods](METHODOLOGY.md) |
| **[Monthly](https://storstark3000.github.io/ibex35-forecasting/monthly.html)** | One and two months ahead · 60 and 59 forecasts | [Research report](MONTHLY.md) · [Results](monthly_results.csv) · [Stocks](monthly_stocks.csv) |

**Main finding.** The daily last close is hard to beat. At one month, correcting TimesFM 2.5 reduced mean absolute error from 400 to 366 points but reduced correct directions from 41 to 37 out of 60. Forecasting each stock separately did not improve one-month index direction. Both samples have been explored repeatedly. Compare methods within each sample, since raw errors across horizons measure different tasks.

## TimesFM 2.5 · additional LoRA experiment

Daily LoRA reduced correct directions from 130 to 129. It caught eight more rises and nine fewer falls. Seventeen forecasts switched direction. MAE increased by 0.35 points. The 95% block interval for savings versus the original ranges from −1.24 to +0.54 points. Monthly LoRA changed the estimated levels but none of the directions. MAE fell by 0.78 points at one month and 1.15 at two. At two months, both versions still missed by more than the last close. The mean error correction tested separately had a larger effect on MAE.

[Paired experiment and instructions](TIMESFM_LORA.md) · [Code](timesfm_lora.py) · [Results](timesfm_lora.csv)


## Daily study

[Daily study](https://storstark3000.github.io/ibex35-forecasting/) · [Contents](https://storstark3000.github.io/ibex35-forecasting/#contents) · [Data and methods](https://storstark3000.github.io/ibex35-forecasting/#methods) · [Findings](https://storstark3000.github.io/ibex35-forecasting/#guide) · [Technical methodology](METHODOLOGY.md)

This independent study asks whether a model can forecast the next closing level of Spain’s IBEX 35 more accurately than simply repeating the latest close. Time-series foundation models learn from many sequences before they see this index. We test whether those patterns transfer to a one-session forecast, then ask what changes when we adjust the model, add information or forecast the 35 stocks separately.

### Daily direction and price error

[Explore the 17 comparisons](https://storstark3000.github.io/ibex35-forecasting/#direction) · [Download the daily directional scores](daily_direction.csv)

Each hit compares the predicted and actual move from the previous close. Rises and falls count correct calls over the number of observed moves of that kind. The last close has no directional prediction. The 250-session evaluations exclude the first five direct targets.

| Daily forecast | Hits | Accuracy | Rises | Falls | MAE |
|---|---:|---:|---:|---:|---:|
| TimesFM 2.5 · 60 closes | 140/255 | 54.9% | 89/127 | 51/128 | 160.66 |
| TimesFM 2.5 · 125 closes | 139/255 | 54.5% | 85/127 | 54/128 | 157.56 |
| Moirai · breadth and gap | 145/255 | 56.9% | 69/127 | 76/128 | 174.32 |
| Individual selection | 133/250 | 53.2% | 83/123 | 50/127 | 155.02 |
| Joint selection | 130/250 | 52.0% | 86/123 | 44/127 | 154.42 |

These examples show how the two metrics can diverge. Many variants were examined on the same dates, so the largest hit count is exploratory.

## From observed history to the next close

[See the three timelines and the five-day close-up](https://storstark3000.github.io/ibex35-forecasting/#timeline)

**Every forecast uses information through one close to predict the next IBEX 35 closing level in points.** Once we observe that next close, we score the forecast and advance one session.

| Approach | What we use before evaluation | What we evaluate through 28 Dec 2026 |
|---|---|---|
| Direct · pretrained | 250 closing prices for the first input, 7 Jan–29 Dec 2025. The window rolls forward. Weights stay fixed. | **255 next closes** from 30 Dec 2025. **30 Dec 2025 – 7 Aug 2026** (155 forecasts) and **10 Aug – 28 Dec 2026** (100 forecasts) show stability. |
| Chronos-2 · LoRA | Train adapters on 514 closes, 2 Jan 2024–6 Jan 2026. Freeze the adapters. | **250 next closes** from 7 Jan 2026, using the latest 128 closes each day. |
| Stock selection | Use 60 sessions, 10 Oct 2025–6 Jan 2026, to choose a model for each stock. Freeze the choices. | **250 next closes** from 7 Jan 2026, combining predicted stock returns. |

**The five-session difference** is easiest to see at the year boundary. The same observations serve different purposes in separate experiments.

| Experiment | 30 Dec 2025 | 31 Dec 2025 | 2 Jan 2026 | 5 Jan 2026 | 6 Jan 2026 | 7 Jan 2026 |
|---|---|---|---|---|---|---|
| Direct | 🟢 Score | 🟢 Score | 🟢 Score | 🟢 Score | 🟢 Score | 🟢 Score |
| LoRA | 🟠 Train | 🟠 Train | 🟠 Train | 🟠 Train | 🟠 Train | 🟢 Score |
| Stocks | 🟣 Select | 🟣 Select | 🟣 Select | 🟣 Select | 🟣 Select | 🟢 Score |

## How to read the results

We observe 764 sessions from 2 January 2024 to 28 December 2026. After each close we forecast once, score against the next observed close and advance one session. Mean absolute error (MAE) is the average miss in index points. If the close is 17,080 and we predicted 17,050, that day contributes 30 points. Lower is better.

| Question | Same-date comparison | Interpretation |
|---|---|---|
| Can pretrained models beat the last close? | 255 dates, 250 prior closes · Last close 154.20, TimesFM 2.5 157.57, Chronos-2 162.14 | Both models missed by more. |
| Can extra inputs help? | 255 dates · Moirai 158.19 → 156.07 with EUR/USD and €STR | The gain reversed in the last 100 sessions. |
| Does fine-tuning help? | 250 dates, 128 prior closes · Chronos-2 161.22 → 165.11 with LoRA | Direction accuracy also fell from 50.4% to 48.0%. Always predicting a rise scored 49.2%. |
| Does forecasting stocks separately help? | 250 dates · Random Forest 157.90 directly, 152.76 through stocks, last close 155.10 | The stock approach had the smallest observed MAE in this comparison. |
| Does joint model selection help? | 250 dates · Individual 155.02, joint 154.42 | The 9.60% selection gain shrank to 0.39%. The paired interval includes zero. |

The 255 targets begin on 30 December 2025. The 250 targets begin on 7 January 2026. Both end on 28 December 2026. Compare like dates and input windows. The first 155 and final 100 direct dates describe stability. Stock assignments use 60 earlier sessions and remain fixed during evaluation. Chronos-2 LoRA uses 514 earlier closes. Earlier analyses had already examined these outcomes, so there is no untouched final sample.

## Reading order

Each study links to the web explanation and its notebook. The notebook numbers are stable file identifiers.

1. [Does a recent trend improve on the last close?](https://storstark3000.github.io/ibex35-forecasting/#baseline) · [Notebook 01](01_baselines.ipynb)
2. [Can pretrained models beat the benchmark?](https://storstark3000.github.io/ibex35-forecasting/#models) · [Notebook 02](02_model_comparison.ipynb)
3. [How much history should a model see?](https://storstark3000.github.io/ibex35-forecasting/#index) · [Notebook 03](03_windows.ipynb)
4. [Can Chronos-2 adapt to the IBEX 35?](https://storstark3000.github.io/ibex35-forecasting/#lora) · [Notebook 08](08_chronos2_lora.ipynb)
5. [Do exchange rates and interest rates add information?](https://storstark3000.github.io/ibex35-forecasting/#covariates) · [Notebook 06](06_covariates.ipynb)
6. [Does it matter how many stocks rise?](https://storstark3000.github.io/ibex35-forecasting/#breadth) · [Notebook 07](07_breadth.ipynb)
7. [Can forecasts for individual stocks improve the index forecast?](https://storstark3000.github.io/ibex35-forecasting/#stocks) · [Notebook 04](04_constituents.ipynb)
8. [Should we choose models for the whole index?](https://storstark3000.github.io/ibex35-forecasting/#test) · [Notebook 05](05_joint_selection.ipynb)

[Robustness checks](https://storstark3000.github.io/ibex35-forecasting/#robust) · [Later releases](https://storstark3000.github.io/ibex35-forecasting/#appendix) · [Conclusions and limitations](https://storstark3000.github.io/ibex35-forecasting/#conclusions)

Estimates depend on the sample and historical index weights. Pretraining overlap is possible. Removing Chronos-2 reverses the joint selection result. The studies do not establish persistent superiority or trading profits.

### Public tables

[Windows](windows.csv) · [Stocks](constituents.csv) · [Selection](joint_selection.csv) · [Paired intervals](intervals.csv) · [External inputs](covariates.csv) · [Breadth](breadth.csv) · [Later models](later_models.csv) · [Common dates](common.csv) · [TimesFM post-release](google.csv)

## Reproduce the daily analysis

Open [index.html](index.html) locally with JavaScript enabled. The site works offline. GitHub Pages serves the root of main.

With Python 3.10 or later, run `python verify.py` from the repository root to verify the headline gains and paired savings and regenerate data.js from nine CSV files. For notebooks 01–07, optionally run `python -m pip install -r requirements.txt` and `jupyter lab` in a fresh environment. Run cells from the repository directory.

Notebooks 01–07 reconstruct the analysis of published aggregates from the original research phases. They do not rerun training or inference. Rebuilding daily forecasts and bootstrap samples requires separately licensed market history, constituent weights, corporate actions, model checkpoints and the original daily prediction files. None are distributed here.

**Notebook 08 (Spanish)** runs the actual fine-tuning and evaluation. Use a separate CPU environment with Jupyter and the versions listed in its first cell. Supply an authorised UTF-8 CSV named `IBEX35_20240102_20261228.csv` with columns `fecha,cierre` (ascending ISO dates and decimal points) in the working directory or set `IBEX_DIR`. The notebook uses local Amazon Chronos-2 weights under `.pesos/amazon/chronos-2` there or downloads the model from Hugging Face. Run all cells in order. It writes `predicciones.csv` in the working directory, replacing any existing file with that name.

MAE averages absolute errors. RMSE takes the square root of the average squared error. Bias averages forecast minus actual. Savings subtract joint MAE from reference MAE. The original circular paired bootstrap used 10,000 resamples at block lengths 1, 3, 5, 10 and 20. Intervals do not adjust for multiple comparisons or model search.

## Data and model sources

[Yahoo Finance](https://finance.yahoo.com/quote/%5EIBEX/history/) · [BME index history](https://www.bolsasymercados.es/es/bme-exchange/indices/ibex/historico/ibex-35-es0si0000005.html) · [BME notices](https://www.bolsasymercados.es/es/bme-exchange/indices/avisos.html)

- [TimesFM 2.5](https://huggingface.co/google/timesfm-2.5-200m-pytorch), [Chronos 2](https://huggingface.co/amazon/chronos-2) and [Chronos 3 Base](https://huggingface.co/amazon/chronos-3-base) use Apache 2.0.
- [Moirai 2.0](https://huggingface.co/Salesforce/moirai-2.0-R-small) uses CC BY-NC 4.0. [TimesFM 3](https://huggingface.co/google/timesfm-3.0-pytorch/blob/main/LICENSE) has non-commercial terms.
- [Kronos-small](https://huggingface.co/NeoQuasar/Kronos-small) and its [tokenizer](https://huggingface.co/NeoQuasar/Kronos-Tokenizer-base) use MIT.

Check provider terms before obtaining or reusing their materials.
