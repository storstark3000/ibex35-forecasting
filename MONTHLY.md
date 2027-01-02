# IBEX 35 · Monthly forecasts

[Interactive study](https://storstark3000.github.io/ibex35-forecasting/monthly.html) · [Daily study](README.md) · [All configurations](monthly_results.csv) · [Company results](monthly_stocks.csv)
[1. What was known at each forecast?](#what-was-known-at-each-forecast) · [2. How strong are simple forecasts?](#how-strong-are-simple-forecasts) · [3. Does a longer history help foundation models?](#does-a-longer-history-help-foundation-models) · [4. Does adapting the model help?](#does-adapting-the-model-help) · [5. What do external signals add?](#what-do-external-signals-add) · [6. Does forecasting each stock improve direction?](#does-forecasting-each-stock-improve-direction) · [7. Can we predict individual companies?](#can-we-predict-individual-companies) · [8. How much confidence should we place in the gains?](#how-much-confidence-should-we-place-in-the-gains) · [9. Data, definitions and checks](#data-definitions-and-checks)


Can ten years of monthly observations help predict the next two month-end closes? We evaluate the closing level and the direction separately. Forecasting an index more closely can still mean getting fewer rises and falls right.

At one month, uncorrected TimesFM 2.5 got 41 of 60 directions right, five more than always predicting a rise. Correcting its recent errors reduced mean absolute error by 33.63 points but cost four correct calls. Combining individual stock forecasts did not improve one-month direction for any of the three methods tested.

## TimesFM 2.5 · additional LoRA experiment

Monthly LoRA changed the estimated levels but none of the directions. MAE fell by 0.78 points at one month and 1.15 at two. At two months, both versions still missed by more than the last close. The mean error correction tested separately had a larger effect on MAE.

[Paired experiment and instructions](TIMESFM_LORA.md) · [Code](timesfm_lora.py) · [Results](timesfm_lora.csv)


## What was known at each forecast?

We took the last trading close of each month from December 2011 through November 2026. These 180 observations represent fifteen years. We forecast from the end of each month, using a moving window of up to 120 closes. We never update a two-month forecast with the intervening month’s outcome.

| Stage | First date | Last date | Count |
|---|---:|---:|---:|
| Initial history | 30 Dec 2011 | 30 Nov 2021 | 120 closes |
| One-month targets | 30 Dec 2021 | 30 Nov 2026 | 60 closes |
| Two-month targets | 31 Jan 2022 | 30 Nov 2026 | 59 closes |

Example. On 30 November 2021 the index closed at 8,305.10. The last-close forecast for both December and January was 8,305.10. December ended at 8,713.80, so the one-month absolute error was 408.70 points. The next forecast origin moved to 30 December, dropping the oldest observation.

Mean absolute error (MAE) averages the distance from each observed close in index points. Lower is better. Direction compares the forecast with the close at the origin. A flat last-close forecast gives no direction, so we use always up and the most frequent direction in the preceding 120 closes as directional references. The short and long windows use the same targets.

## How strong are simple forecasts?

The random walk repeats the latest close. Drift adds the average historical change in points for each step ahead. Tree models learn from recent returns, variability and price ratios. OHLC adds each month’s opening, high and low prices to the close.

| Method | 1 month MAE | 2 months MAE |
|---|---:|---:|
| Last close | 415.09 | 612.75 |
| Drift · 119 changes | 404.84 | 605.97 |
| Drift · 24 changes | 374.68 | 560.53 |
| Random Forest · close | 403.10 | 647.49 |
| Random Forest · OHLC | 397.59 | 633.60 |
| XGBoost · close | 403.92 | 659.75 |
| XGBoost · OHLC | 413.68 | 621.57 |

Recent drift alone reduced one-month MAE to 374.68. We added that comparison after inspecting results, so it helps explain the role of trend but cannot serve as independent confirmation.

## Does a longer history help foundation models?

A foundation model learns patterns across many series before receiving the IBEX observations. We first used the pretrained models without local weight updates. The window is context, not a new training run. Kronos uses monthly OHLC. The other baseline inputs here are closing levels.

| Method | 1 month MAE | 2 months MAE |
|---|---:|---:|
| Chronos-2 · 24 months | 378.03 | 617.45 |
| Chronos-2 · 120 months | 425.91 | 673.08 |
| Moirai · 24 months | 640.37 | 899.20 |
| Moirai · 120 months | 413.02 | 662.71 |
| TimesFM 2.5 · 120 months | 400.04 | 636.45 |
| Kronos · 120 months | 469.81 | 672.60 |
| Chronos-3 · 24 months | 381.22 | 571.58 |
| Chronos-3 · 120 months | 381.77 | 617.90 |
| TimesFM 3 · 24 months | 403.62 | 591.67 |
| TimesFM 3 · 120 months | 403.91 | 644.72 |

Chronos-2 lowered one-month error from 425.91 to 378.03 with the shorter window. Moirai moved in the opposite direction. We include Chronos-3 and TimesFM 3 as retrospective comparisons. A model released later could not have been deployed at every historical origin.

## Does adapting the model help?

We tried two distinct adjustments. For Chronos-2, we trained small low-rank adapters for 12 steps on the first 120 months only, using 96 months to forecast two. The base weights stayed fixed. For TimesFM 2.5, we added the mean of the last 24 observable errors, actual minus forecast, separately by horizon. Auxiliary forecasts use 94 closes to keep all calibration data inside the 120-month window.

| Method | 1 month MAE | 2 months MAE |
|---|---:|---:|
| Chronos-2 | 425.91 | 673.08 |
| Chronos-2 with LoRA | 442.20 | 696.05 |
| TimesFM 2.5 | 400.04 | 636.45 |
| TimesFM 2.5 corrected | 366.41 | 546.06 |

LoRA increased error at both horizons. Corrected TimesFM reduced error relative to the last close by 11.7% at one month and 10.9% at two. At one month it lost 8.01 points against the last close in the first 30 forecasts and gained 105.38 in the remaining 30. The average hides this concentration.

### Which movements did Chronos-2 catch?

Both versions used the same 120 monthly closes at each forecast date. Hits count correct directions relative to the last known close. Rises and Falls show correct calls out of all actual moves in each direction. MAE measures the average absolute error in index points.

#### One month · 30 Dec 2021 to 30 Nov 2026

| Method | Hits | Accuracy | Rises | Falls | MAE |
|---|---:|---:|---:|---:|---:|
| Chronos-2 | 30/60 | 50.0% | 16/36 | 14/24 | 425.91 |
| Chronos-2 with LoRA | 29/60 | 48.3% | 10/36 | 19/24 | 442.20 |

#### Two months · 31 Jan 2022 to 30 Nov 2026

| Method | Hits | Accuracy | Rises | Falls | MAE |
|---|---:|---:|---:|---:|---:|
| Chronos-2 | 26/59 | 44.1% | 17/38 | 9/21 | 673.08 |
| Chronos-2 with LoRA | 25/59 | 42.4% | 13/38 | 12/21 | 696.05 |

LoRA caught five more falls but six fewer rises at one month. At two months it caught three more falls but four fewer rises. That cost one hit at each horizon. Always predicting a rise would have scored 36/60 and 38/59 respectively. These dates had already been explored.

## What do external signals add?

We tested changes in USD and GBP exchange rates against the euro, the €STR overnight rate, USD with €STR and all three together where available. Currency inputs use log changes multiplied by 100. We used the previous available observation for exchange rates and one additional observation of delay for €STR. Missing early rate history limits the available model combinations.

For TimesFM 2.5 a ridge regression with penalty 10 used past signals to adjust recent errors. The comparison already includes the mean correction. Adding USD raised one-month MAE from 366.41 to 368.50. We then tested three other signals separately with five models.

Relative return subtracts the EURO STOXX 50 monthly return from the IBEX return. The spread input is the change in the monthly average Spanish minus German ten-year yield, lagged one month. VSTOXX measures expected European equity volatility. Market inputs use observations dated on or before the origin. Exact intraday release times and data vintages remain a limitation.

| 1M MAE | Control | Relative return | Spread | VSTOXX |
|---|---:|---:|---:|---:|
| TimesFM 2.5 corrected | 366.41 | 370.06 | 370.13 | 377.56 |
| Chronos-2 | 425.91 | 412.40 | 408.88 | 410.16 |
| Moirai | 413.02 | 485.83 | 483.77 | 453.96 |
| TimesFM 3 | 403.91 | 397.19 | 397.04 | 409.04 |
| Chronos-3 | 381.77 | 426.20 | 413.69 | 412.18 |

| 2M MAE | Control | Relative return | Spread | VSTOXX |
|---|---:|---:|---:|---:|
| TimesFM 2.5 corrected | 546.06 | 555.10 | 538.89 | 565.58 |
| Chronos-2 | 673.08 | 645.51 | 642.84 | 636.97 |
| Moirai | 662.71 | 741.08 | 738.23 | 713.76 |
| TimesFM 3 | 644.72 | 615.47 | 612.75 | 626.26 |
| Chronos-3 | 617.90 | 669.72 | 646.85 | 649.48 |

The yield spread reduced corrected TimesFM’s two-month error by 7.17 points. The 95% interval for that gain runs from −10.75 to +27.58. VSTOXX helped Chronos-2 at two months, yet its 636.97 MAE still exceeded the 612.75 last-close error.

A separate linear regression used VSTOXX to predict the size of the percentage move regardless of direction. Its MAE was 2.28 versus 2.23 percentage points for the historical mean at one month and 3.18 versus 3.06 at two. Neither comparison favoured volatility.

## Does forecasting each stock improve direction?

We reconstructed 35 constituents at each origin from BME reviews, including changes between reviews. We multiplied shares eligible for the index by the corresponding price and normalised the weights. We accounted for splits and held the initial weights through each horizon. Each method applies the same model to every eligible stock, then combines predicted returns and converts the weighted return into index points.

Models covered 92.5% of index weight on average, ranging from 86.4% to 99.0%. A company without 120 consecutive available closes kept its weight with zero predicted return. Using realised stock returns as a separate reconstruction check gave a 3.9-point mean discrepancy for 59 complete one-month cases and 6.9 points for 57 two-month cases. This diagnostic never supplies inputs to the forecasts.

| 1M index forecast | Hits | Accuracy | Rises | Falls | MAE |
|---|---:|---:|---:|---:|---:|
| Always up | 36/60 | 60.0% | 36/36 | 0/24 | — |
| Rolling majority | 36/60 | 60.0% | 36/36 | 0/24 | — |
| TimesFM 2.5 · direct | 41/60 | 68.3% | 24/36 | 17/24 | 400.04 |
| TimesFM 2.5 · stocks | 38/60 | 63.3% | 21/36 | 17/24 | 410.62 |
| TimesFM 2.5 corrected · direct | 37/60 | 61.7% | 25/36 | 12/24 | 366.41 |
| TimesFM 2.5 corrected · stocks | 37/60 | 61.7% | 30/36 | 7/24 | 365.91 |
| Random Forest · close · direct | 37/60 | 61.7% | 23/36 | 14/24 | 403.10 |
| Random Forest · close · stocks | 34/60 | 56.7% | 25/36 | 9/24 | 392.74 |

| 2M index forecast | Hits | Accuracy | Rises | Falls | MAE |
|---|---:|---:|---:|---:|---:|
| Always up | 38/59 | 64.4% | 38/38 | 0/21 | — |
| Rolling majority | 33/59 | 55.9% | 31/38 | 2/21 | — |
| TimesFM 2.5 · direct | 35/59 | 59.3% | 22/38 | 13/21 | 636.45 |
| TimesFM 2.5 · stocks | 33/59 | 55.9% | 22/38 | 11/21 | 618.41 |
| TimesFM 2.5 corrected · direct | 36/59 | 61.0% | 26/38 | 10/21 | 546.06 |
| TimesFM 2.5 corrected · stocks | 38/59 | 64.4% | 33/38 | 5/21 | 547.45 |
| Random Forest · close · direct | 31/59 | 52.5% | 19/38 | 12/21 | 647.49 |
| Random Forest · close · stocks | 34/59 | 57.6% | 23/38 | 11/21 | 624.10 |

At one month, combining TimesFM forecasts retained 17 correct falls but lost three correct rises. Corrected TimesFM gained five rises and lost five falls. Random Forest reduced the average price error but detected only 9 of 24 falls. At two months, the strongest directional result among these combinations tied always up.

## Can we predict individual companies?

We counted each stock and origin once, excluding missing histories and unchanged realised closes. Of 37 companies with a score at one month, 23 had all 60 directional observations. The index-signal comparison gives every stock the direction predicted by the corresponding direct IBEX model.

| 1M company forecasts | Correct | Accuracy | Index signal |
|---|---:|---:|---:|
| Always up | 1048/1827 | 57.4% | — |
| Rolling majority | 1020/1827 | 55.8% | — |
| TimesFM 2.5 | 927/1827 | 50.7% | 56.0% |
| TimesFM 2.5 corrected | 979/1827 | 53.6% | 55.9% |
| Random Forest · close | 923/1827 | 50.5% | 54.3% |

| 2M company forecasts | Correct | Accuracy | Index signal |
|---|---:|---:|---:|
| Always up | 1056/1797 | 58.8% | — |
| Rolling majority | 999/1797 | 55.6% | — |
| TimesFM 2.5 | 924/1797 | 51.4% | 54.9% |
| TimesFM 2.5 corrected | 988/1797 | 55.0% | 55.8% |
| Random Forest · close | 915/1797 | 50.9% | 48.7% |

Among the 23 complete histories, corrected TimesFM beat always up for six companies, uncorrected TimesFM for five and Random Forest for four. All three did so for Redeia and Colonial, but those shares fell in 36 and 34 months respectively. A retrospective always-down rule would have done better on both. Picking companies after seeing their scores creates selection bias.

## How much confidence should we place in the gains?

We resampled paired monthly error differences in circular blocks of six months, drawing 10,000 samples. The 95% intervals for corrected TimesFM savings against the last close span −17.43 to +130.49 points at one month and −64.97 to +231.55 at two. Both include zero. Three- and twelve-month blocks also leave the one-month result uncertain.

The strongest one-month direction result in the direct versus stock comparison rests on five additional correct months. Months overlap at the two-month horizon and stocks often move together. The 1,827 stock observations therefore do not represent 1,827 independent tests. Neither directional accuracy nor MAE measures trading returns or costs.

All five years have been examined. Historical series can be revised, pretraining may overlap evaluation dates and reconstructed weights can differ from official weights. A prospective test would need fixed model versions, a prespecified direction rule and future months left untouched. Monthly and daily errors cannot establish which frequency works better because their targets and dates differ.

## Data, definitions and checks

The results file contains 58 direct configurations, 15 additional input tests and three stock combinations per horizon. Gains equal comparator MAE minus model MAE in points. Positive values favour the model. The first 30 and remaining targets are reported separately for direct models. Lower and upper bounds are the paired 95% intervals. Blank fields mean unavailable or inapplicable.

Controls use the same model and window without the added input. TimesFM 2.5 external inputs use the corrected baseline. Stock combinations use the matching direct model. Self-comparisons have zero gain. The company file reports counts, direction percentages and correct rises and falls. Total pools the eligible observations. For the stock comparison, a tie in the historical majority defaults to up. A flat forecast counts as a miss for a moving stock. For the broader direct screen, direction is up versus non-up.

Public tables contain aggregate results only. They support checking the comparisons without distributing raw market histories, model weights or private forecasts. To audit the one-month result, divide the correct rises plus correct falls by 60. For the last-close comparison subtract each MAE from 415.09 or, at two months, from 612.75.

### Sources

- [Index and stock prices · Yahoo Finance](https://finance.yahoo.com/quote/%5EIBEX/history/)
- [Index reviews · BME](https://www.bolsasymercados.es/dam/descargas/indices/notices/index-manager/aviso-gestor-indices-02-22.pdf)
- [Unicaja change · BME](https://www.bolsasymercados.es/dam/descargas/indices/notices/technical-advisory-committee/aviso-comite-ibex-15-22.pdf)
- [Puig change · EFE](https://efe.com/economia/2024-07-09/puig-melia-ibex/)
- [Rates and FX · ECB](https://data.ecb.europa.eu/)
- [EURO STOXX 50](https://finance.yahoo.com/quote/%5ESTOXX50E/history/)
- [VSTOXX · STOXX](https://stoxx.com/index/v2tx/)
