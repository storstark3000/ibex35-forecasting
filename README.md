# IBEX 35 · Forecasting the next close

[Step-by-step methodology](METHODOLOGY.md) · [Explore the interactive study](https://storstark3000.github.io/ibex35-forecasting/) · [Inspect the main results](joint_selection.csv) · [Check the intervals](intervals.csv)

Does the best forecast for each stock make the best forecast for the index? This master's research project compares direct forecasts, constituent models and two ways to choose a model for each stock.

| Strategy | Test MAE in index points · 250 days |
|---|---:|
| Uniform Random Forest | 152.76 |
| Joint selection | 154.42 |
| Individual selection | 155.02 |
| Last close | 155.10 |

Joint selection cut mean absolute error by **9.60% during selection and 0.39% during testing** relative to individual selection. The confidence interval for the test difference spans zero. The lowest observed error does not establish a persistent advantage. The study measures forecasting accuracy and makes no claims about trading returns.

## Research path

1. [Random walks](01_baselines.ipynb) · 764 sessions from 2 January 2024 to 28 December 2026. Forecast the next close using the previous close alone or adding the mean of past daily changes.
2. [Model comparison](02_model_comparison.ipynb) · Compare TimesFM 2.5, Chronos 2 and baselines on the last 255 sessions. The separate appendix covers TimesFM 3 and Chronos 3 Base. They share only 15 post-release dates. Training overlap remains possible.
3. [Lookback windows](03_windows.ipynb) · Compare 60, 125 and 250 prior observations for foundation models, changes for drift and training examples for trees. The first 155 sessions determine the choice. The last 100 had been seen in earlier analysis.
4. [Constituents](04_constituents.ipynb) · Multiply the previous close by one plus the weighted sum of forecast returns. Historical weights are estimates. Corporate actions and membership changes matter. Candidate models include TimesFM 2.5, Chronos 2, Moirai 2.0 R-small, Kronos-small, Random Forest and XGBoost. Random walks are benchmarks only.
5. [Joint selection](05_joint_selection.ipynb) · Change one stock's model at a time until no single change improves index MAE. Compare 20 initialisations and 10 orders on 60 days from 10 October 2025 to 6 January 2026. Freeze the assignments and score two successive 125-day periods. Chronos 2 weights date from November 2025, after selection began. Removing this model reverses the result.

6. [External covariates](06_covariates.ipynb) · [Interactive comparison](https://storstark3000.github.io/ibex35-forecasting/#covariates) · [Aggregate CSV](covariates.csv)

EUR/USD and €STR reduced MAE from 162.14 to 159.96 for Chronos 2 and from 158.19 to 156.07 for Moirai. Both five-day block intervals include zero. Both gains reversed over the final 100 dates. The last close remained ahead at 154.20 over all 255 dates.

7. [Market breadth](07_breadth.ipynb) · [Interactive results](https://storstark3000.github.io/ibex35-forecasting/#breadth) · [Aggregate data](breadth.csv)

Breadth reduced Chronos 2 MAE from 162.14 to 161.73 points but raised Moirai MAE from 158.19 to 168.27. Chronos 2 saved 1.88 points in the first 155 sessions and lost 1.86 in the final 100. The return gap was its best new input at 160.18, with a five-day block interval for savings of −2.08 to +6.79. None of the new variants beat the last close at 154.20 or improved on the prior EUR/USD and €STR pair for the same model across 255 sessions.

## Reproduce the public analysis

Open [index.html](index.html) locally with JavaScript enabled. The site works offline. GitHub Pages serves the root of main.

With Python 3.10 or later, run `python verify.py` from the repository root to verify the headline gains and paired savings and regenerate data.js from nine CSV files. For the notebooks, optionally run `python -m pip install -r requirements.txt` and `jupyter lab` in a fresh environment. Run cells from the repository directory.

These seven English notebooks reconstruct the analysis of published aggregates from the original research phases. They do not rerun training or inference. Rebuilding daily forecasts and bootstrap samples requires separately licensed market history, constituent weights, corporate actions, model checkpoints and the original daily prediction files. None are distributed here.

MAE averages absolute errors. RMSE takes the square root of the average squared error. Bias averages forecast minus actual. Savings subtract joint MAE from reference MAE. The original circular paired bootstrap used 10,000 resamples at block lengths 1, 3, 5, 10 and 20. Intervals do not adjust for multiple comparisons or model search.

## Data and model sources

[Yahoo Finance](https://finance.yahoo.com/quote/%5EIBEX/history/) · [BME index history](https://www.bolsasymercados.es/es/bme-exchange/indices/ibex/historico/ibex-35-es0si0000005.html) · [BME notices](https://www.bolsasymercados.es/es/bme-exchange/indices/avisos.html)

- [TimesFM 2.5](https://huggingface.co/google/timesfm-2.5-200m-pytorch), [Chronos 2](https://huggingface.co/amazon/chronos-2) and [Chronos 3 Base](https://huggingface.co/amazon/chronos-3-base) use Apache 2.0.
- [Moirai 2.0](https://huggingface.co/Salesforce/moirai-2.0-R-small) uses CC BY-NC 4.0. [TimesFM 3](https://huggingface.co/google/timesfm-3.0-pytorch/blob/main/LICENSE) has non-commercial terms.
- [Kronos-small](https://huggingface.co/NeoQuasar/Kronos-small) and its [tokenizer](https://huggingface.co/NeoQuasar/Kronos-Tokenizer-base) use MIT.

Check provider terms before obtaining or reusing their materials.
