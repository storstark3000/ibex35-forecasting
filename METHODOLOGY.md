# Forecasting the next IBEX 35 close

[Interactive results](https://storstark3000.github.io/ibex35-forecasting/) · [Research notebooks](README.md#research-path)

## 1. Define the question before choosing models

At the end of session $t$, forecast the price index at the close of the next trading session. Friday's target is the next exchange session, which can fall after Monday. Forecasts are updated daily as new observations become available. The target excludes reinvested ordinary dividends.

The main question is whether choosing models for the **index as a whole** improves on choosing the most accurate model **for each stock**. Errors can cancel. For example, two equally weighted stocks with return errors of +1% and −1% give zero aggregate error. Two smaller errors of +0.4% each leave an index error of +0.4%. This illustrative example explains why individual and joint choices can differ.

## 2. Keep the two experiments separate

| Design | Selection | Evaluation | Purpose |
|---|---|---|---|
| Direct index | First 155 of 255 dates, starting 30 Dec 2025 | Final 100, 10 Aug to 28 Dec 2026 | Compare lookbacks and input sets |
| Constituents | 60 dates, 10 Oct 2025 to 6 Jan 2026 | 7 Jan to 3 Jul and 6 Jul to 28 Dec 2026, 125 each | Compare model assignments |

The direct study also describes the full 255 days. Its last-close MAE of 154.20 differs from 155.10 on the 250 constituent test days because the start dates differ. Compare methods within the same dates. Earlier work examined these periods before the extensions were designed. This is retrospective evidence.

## 3. Assemble and check the inputs

The direct series contains 764 sessions from 2 January 2024 through 28 December 2026. Match [Yahoo Finance ^IBEX](https://finance.yahoo.com/quote/%5EIBEX/history/) dates to exchange sessions, check chronological uniqueness, missing values and OHLC ranges, and reconcile closes with the original close-only extract. OHLC means open, high, low and close. A trailing feature ends at the previous session. No target-day price enters the predictors.

The constituent extract covers 400 sessions beginning 6 June 2025, including 90 history days before 310 targets. Madrid-listed stock inputs use vendor OHLC without dividend adjustment. The Aena split predates selection and the provider already reflects the new scale. The universe contains 36 distinct names and 35 active constituents per day.

Cross-check 311 closing dates for all 36 names, including the first lag. There were 31 differences on [2 March 2026](https://www.bolsasymercados.es/descargas/boletines/madrid/2026/03/02/1_7_0_20260302.pdf). Retain that day. Use BME for observed stock closes and basket reference prices, and keep one consistent vendor OHLC stream as predictor input. This choice avoids silently switching feature sources on a difficult day. Revised vendor history may differ from contemporaneous observations.

## 4. Establish transparent benchmarks

Let $I_t$ be today's index close. The driftless forecast is $\hat I_{t+1}=I_t$. The drift forecast adds the average of $w$ previous changes.

$$
\hat I_{t+1}=I_t+\frac{I_t-I_{t-w}}{w}
$$

A 250-change estimate consumes 251 closes. On the 255 direct dates the last close scored 154.1976 MAE and the 250-change drift scored 155.4187. These cheap baselines show whether additional complexity improves the stated loss. Neither is eligible to win a stock assignment.

## 5. Generate one-step forecasts

The direct grid contains 28 rows in [windows.csv](windows.csv). One last-close row, three drift windows and eight model variants at 60, 125 and 250. Compare each method using exactly the same targets. Choose by first-period MAE, then hold the choice fixed. The last close won the first 155 and scored 148.334 on the remaining 100.

- [TimesFM 2.5](https://huggingface.co/google/timesfm-2.5-200m-pytorch/tree/1d952420fba87f3c6dee4f240de0f1a0fbc790e3), [Chronos 2](https://huggingface.co/amazon/chronos-2/tree/e19c427c73837c00b5e932da5fbfede2929677ce) and [Moirai 2.0 R-small](https://huggingface.co/Salesforce/moirai-2.0-R-small/tree/5e57b910cf821c72bf397d2af976959fec294f3b) use rolling close histories without local fine-tuning. Moirai uses its median forecast.
- [Kronos-small](https://huggingface.co/NeoQuasar/Kronos-small/tree/901c26c1332695a2a8f243eb2f37243a37bea320) uses historical OHLC and calendar information. Only the scheduled date is supplied for the target. Missing volume and amount inputs are zero. Greedy decoding uses top-k of one and one sample.
- Random Forest and XGBoost predict the next change, added to the latest close. Fit on trailing labelled examples whose outcomes are already known. Close features include returns, momentum, volatility and distance to moving averages. OHLC adds gaps, ranges and extremes. Compare each tree family with and without those fields to study input effects. Kronos versus a close-only model confounds architecture and information.
- The direct experiment used 64 trees, seed 42, Random Forest depth 5 and XGBoost depth 2 with learning rate 0.04. For the constituent experiment both tree families used 32 trees and OHLC features, depths 4 and 2 respectively, with XGBoost learning rate 0.05. Random Forest used a minimum leaf size of five and feature fraction 0.8. XGBoost used minimum child weight five and L2 coefficient five.

For the constituent study, 60 prior observations for foundation models and 60 labelled training examples for trees are separate from the **60 scored forecasts** used for choosing assignments. Tree features can require 21 preceding closes, extending raw history to 81 sessions. Model identities are frozen after selection. Daily histories and rolling fits continue to update.

## 6. Reconstruct the index before judging forecasts

Start with [September 2025 eligible shares](https://www.bolsasymercados.es/dam/descargas/indices/notices/index-manager/aviso-gestor-indices-19-25-es.pdf). Subsequent historical SIX files were incomplete. Approximate eligible shares at each review using admitted shares from the Thursday bulletin before the Friday adjustment multiplied by the announced free-float factor. Hold share counts until the next applicable revision, with membership determined by [BME notices](https://www.bolsasymercados.es/es/bme-exchange/indices/avisos.html). Prices move daily, so weights change even when share counts stay fixed. Future realised returns are never fitted to infer weights.

For stock $i$, let $Q_i$ be effective shares and $B_i$ the previous close less any applicable special distribution. There are three special-dividend adjustments. Inactive stocks have zero shares. Compute

$$
w_i=\frac{Q_i B_i}{\sum_j Q_j B_j},\qquad
\hat I_{t+1}=I_t\left[1+\sum_i w_i\left(\frac{\hat P_{i,t+1}}{B_i}-1\right)\right].
$$

For example, a 10% weight and a forecast return of 2% contribute 0.2% of the previous index level if all other returns are flat. The calculation equals the ratio of predicted to reference capitalisation multiplied by the prior close.

Replace forecasts with realised stock prices solely to diagnose tracking error. The test reconstruction MAE was approximately 0.058 points. This small residual can matter for very narrow differences. It is neither a confidence bound nor a prediction score.

## 7. Select and freeze assignments

**Individual.** For each security, choose the lowest mean absolute closing-price error in euros over the 60 selection forecasts. The six candidates are the four foundation models and two tree families. Apply the same stock-level rule to a later entrant. TRE had no weight during selection. It retained TimesFM 2.5 from that initial comparison when it entered on 21 December 2026.

**Joint.** Reuse the same forecast matrix. For assignment vector $a$, minimise

$$
L(a)=\frac{1}{60}\sum_{d=1}^{60}|\hat I_d(a)-I_d|.
$$

Start from the individual winners, each uniform assignment and random assignments to make 20 starts. For each of ten visit orders, hold the other stocks fixed while evaluating all candidates for one active stock. Accept an improvement, continue through the order and repeat until no single substitution helps. The original implementation used random seeds 20261229 and 20261230 for search construction. Choose the run by selection MAE alone. A local minimum need not be globally optimal.

There were 79 distinct final assignments across 200 runs. Run 54 started from uniform Random Forest and used the first random permutation. It made 50 updates in five passes, changing 25 final choices from the individual solution. With its start fixed, varying order gave eventual test MAEs from 154.42 to 157.89. Holding the order and varying the start gave 154.18 to 158.84. These ranges diagnose instability. Choosing the lowest later score would leak test information.

## 8. Score the frozen choices and stress-test the conclusion

With error $e_d=\hat I_d-I_d$, MAE is the mean of $|e_d|$, RMSE is the square root of the mean of $e_d^2$, and bias is the mean of $e_d$. MAE is in index points and less sensitive to extreme misses than RMSE.

| Period | Individual MAE | Joint MAE | Relative reduction |
|---|---:|---:|---:|
| Selection | 90.31 | 81.65 | 9.60% |
| First 125 | 160.64 | 159.87 | 0.48% |
| Last 125 | 149.41 | 148.97 | 0.29% |
| All 250 test days | 155.02 | 154.42 | 0.39% |

Compute percentages from unrounded values as $100(1-MAE_{joint}/MAE_{reference})$. Joint won 121 days against individual. Uniform Random Forest scored 152.76 MAE. The last close scored 202.64 RMSE against joint's 204.38. The preferred method can depend on the cost of large errors.

For each paired day compute $|e_{reference}|-|e_{joint}|$. Resample contiguous blocks of those differences with replacement, wrapping around the end and trimming to the original length. Use 10,000 replicates and the 2.5th and 97.5th percentiles of mean savings. The five-day interval against individual is about −4.62 to +6.07 points. Blocks of 1, 3, 10 and 20 also span zero. Pairing preserves common market shocks. Blocks allow short dependence but do not guarantee stability across regimes. The intervals condition on the chosen assignments and omit selection uncertainty and multiplicity.

Chronos 2 was released on 20 October 2025 and the checkpoint dates from 5 November, after selection started. Removing it changes joint MAE to 155.37 versus 154.32 individually. The sign reversal limits any claim of superiority.

## 9. Keep later releases exploratory

[TimesFM 3](https://github.com/google-research/timesfm/releases) was released on 28 August 2026. Its training sources lack a verified common cutoff. [Chronos 3 Base](https://huggingface.co/amazon/chronos-3-base/blob/main/TRAINING_DATA.md) reports a January 2025 training cutoff but was released on 6 December 2026. Availability and training dates answer different questions.

The [common 15 days](common.csv) start on 7 December. TimesFM 3 at 60 closes scored 110.58 against 127.69 for the last close. On [85 days after the Google release](google.csv), the same window scores 168.33 against 161.19. The window and period matter. Fifteen observations offer little protection against one or two unusual days. The [full retrospective panel](later_models.csv) is excluded from principal comparisons.

## 10. Place the design in the literature

- [Early prediction of Ibex 35 movements](https://onlinelibrary.wiley.com/doi/full/10.1002/for.2933) uses information within a session to classify its eventual movement, including threshold-based outcomes. We share the market but stop inputs at the preceding close and score a continuous level. Classification accuracy cannot be compared numerically with point MAE.
- [Evaluating the Chronos Foundation Model for Daily Stock Index Forecasting](https://aisel.aisnet.org/isd2014/proceedings2025/datascience/18/) studies rolling Nasdaq-100 and S&P 500 forecasts from 1995 to early 2025, including zero-shot and fine-tuned variants and trading simulations. We use zero-shot foundation models on a shorter Spanish sample and examine aggregation. Forecast accuracy alone does not establish trading value.
- [Cai, Kyaw and Zhang (2012)](https://www.sciencedirect.com/science/article/pii/S0165176512000304) compare direct FTSE 100 return forecasts with forecasts built from constituent returns using AR–GARCH models. Our direct and uniform controls follow a similar comparison. We convert returns into an IBEX closing level and also search for heterogeneous assignments under aggregate absolute loss.
- [Improving out-of-sample forecasts of stock price indexes with forecast reconciliation and clustering](https://doi.org/10.1080/14697688.2024.2412687) studies hierarchical reconciliation and clustered structures for the Dow Jones Industrial Average. Both designs exploit related stocks. Here aggregation follows the estimated basket and the optimisation changes model identities. We do not estimate clusters or reconcile forecasts across hierarchy levels.

These studies motivate comparisons. Their markets, horizons and losses differ, so their published performance is not a benchmark score for this dataset.

## 11. Reproduce and extend

Run **python verify.py** and then notebooks 01 through 07 from the repository root. They use the nine public aggregate CSVs to reproduce comparisons and check interval arithmetic. They cannot reconstruct a day-level bootstrap or rerun model fitting. See [the README](README.md) for dependencies and source terms.

A full replication requires licensed point-in-time OHLC, historical exchange bulletins, review notices, special distributions, frozen model revisions and the per-date forecast matrix. Archive each vintage, verify the realised reconstruction first, fix the candidate set and selection rule, and reserve genuinely new sessions before claiming prospective performance.


## 12. External covariates and the one-day forecast

[Open the interactive experiment](https://storstark3000.github.io/ibex35-forecasting/#covariates) · [Read the executed notebook](06_covariates.ipynb) · [Download the aggregate rows](covariates.csv)

### Question and information set

Can external information improve a foundation model facing the same 255 one-step targets as before? The original project proposed the EUR/USD reference rate and the euro short-term rate (€STR). This extension uses that pair as its focal comparison. We also try each input separately, EUR/GBP as a third currency signal, and all three together. These choices were made after studying this historical sample. They are exploratory, including the focal pair.

The currency series are USD or GBP per euro. Exchange rates may capture changes in the euro's external value and sterling exposure. €STR is a proxy for overnight funding conditions. These are possible mechanisms, not evidence that these variables cause index changes. The test focuses on the direct IBEX price index, with 250 historical closes per forecast. It leaves the constituent assignments unchanged. We keep the original period, forecast horizon and closing-level loss to isolate the changed inputs.

### Data and publication lags

We retrieved daily observations for 1 December 2023 through 28 December 2026 using the ECB Data Portal. Extra history supplies the first lags.

| Feature | ECB series | Transformation |
|---|---|---|
| EUR/USD | [EXR.D.USD.EUR.SP00.A](https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?startPeriod=2023-12-01&endPeriod=2026-12-28&format=csvdata) | 100 times the log ratio of consecutive aligned rates |
| EUR/GBP | [EXR.D.GBP.EUR.SP00.A](https://data-api.ecb.europa.eu/service/data/EXR/D.GBP.EUR.SP00.A?startPeriod=2023-12-01&endPeriod=2026-12-28&format=csvdata) | Same transformation |
| €STR | [EST.B.EU000A2X2A25.WT](https://data-api.ecb.europa.eu/service/data/EST/B.EU000A2X2A25.WT?startPeriod=2023-12-01&endPeriod=2026-12-28&format=csvdata) | Rate in percentage points, labelled ESTR in the CSV |

Source: European Central Bank. Transformations and calculations are our own. The [ECB reference rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html) are usually available in the afternoon. To avoid relying on a particular intraday release time, each origin uses only the last currency observation strictly before that origin date. [€STR](https://www.ecb.europa.eu/stats/financial_markets_and_interest_rates/euro_short-term_rate/html/index.en.html) describes transactions from the preceding TARGET business day. We use the second most recent observation strictly before the origin for an additional release buffer. For a Monday origin without holidays, the currency observation is Friday's and the rate observation is Thursday's. A repeated FX observation implies zero change. No future FX or interest-rate path is supplied. The downloaded series may include revisions and the lags can discard useful recent signals.

### Which model saw which variables?

- **Chronos 2 and Chronos 3 Base.** Pass the aligned history through past covariates. Request the median and disable cross-learning across forecast origins.
- **Moirai 2.0 R-small.** Pack each variable as a separate series in the same example, using the same time indices and distinct variable identifiers. Left-pad each 250-observation series to 256, mask padding and take the next-step median at the final target patch. This is a custom application of the Uni2TS module.
- **TimesFM 2.5 XReg.** Forecast the univariate history and use the official TimesFM XReg regression on its within-context historical errors. Fit separately per origin using 218 residuals after the first 32 observations. Lag features one position relative to the response, so the final regressor is already known at forecast time. Use ridge penalty 10 and per-instance target normalisation. Batching the base forecasts saves work. Regressions are never fitted jointly across forecast dates. An intercept-only control adds the mean within-context residual.
- **TimesFM 2.5 Ridge.** A separate external adjustment trained on the previous 250 realised one-step errors. Standardise regressors on those past examples, centre the errors, fit a ridge penalty of 10 and restore the intercept. Generate 505 base forecasts to obtain the extra 250 calibration errors. This procedure consumes more raw history than XReg. The separate mean-error control estimates the effect of calibration alone. Neither correction changes the neural weights.
- **TimesFM 3.** Supply the same historical features through its past-only interface. No future-day input is used.
- **Kronos-small.** Its market fields have specific meanings. We did not place FX or rates into volume, turnover or price fields. It is absent from this experiment. The tree benchmarks and constituent search were not retuned.

### Interpretation and checks

We matched target dates, observed closes, last-close forecasts and the unmodified model outputs to the previous 250-context runs. The first 155 and final 100 dates diagnose stability. No replacement model was selected using the final 100. For each variant we report MAE, RMSE, signed bias, savings versus the base model and versus the last close, and counts of strictly smaller absolute error versus the base. Divide savings by base MAE to obtain the relative gain. The column without_best drops the single most favourable paired day for each variant separately.

Each resample draws circular contiguous blocks of paired errors, with replacement and truncation to the sample length. We use 10,000 resamples for block lengths 1, 5 and 10, fixing the seed at 20261229 plus block length. The main view reports the 2.5th and 97.5th percentiles for five-day blocks. The walk bounds compare directly against the last close. No adjustment for multiple testing was applied. A small positive saving alone does not demonstrate a persistent edge.

EUR/USD and €STR reduced MAE from 162.14 to 159.96 for Chronos 2 and from 158.19 to 156.07 for Moirai. Both five-day block intervals include zero. Both gains reversed over the final 100 dates. The last close remained ahead at 154.20 over all 255 dates.

TimesFM 2.5 had MAE 157.57 without external inputs. Adding the pair increased it to 166.28 with the rolling Ridge correction and 541.62 with within-context XReg. Even the XReg mean-error control reached 308.32. For the 22 June 2026 target the lagged rate was roughly 73 standard deviations from the preceding 218-observation mean. The regression extrapolated far outside the recent range. The pair produced a 17,674-point absolute miss. Removing that date still leaves MAE 474.17. We retained the original forecast. On 14 checks across two input sets, including the three largest misses of each, the batched calculation matched the official single-origin interface within 0.01 points. This is a failure of this configuration and target scaling, not a general claim about the model.

### Separate later-release appendix

On the 15 common dates the EUR/USD and €STR pair changed MAE for Chronos 3 Base from 142.53 to 137.98 and for TimesFM 3 from 114.12 to 123.68. Across the 85 post-release dates for Google, the same comparison moved TimesFM 3 from 159.42 to 161.17. These samples are too short to establish a reliable advantage.

### Next test

Keep new results separate from the historical comparison. Freeze the timing rule and focal pair before observing new sessions, record forecasts at issuance, and evaluate after maturity. A five-session return target would be a different experiment with overlapping targets. Neither live tracking nor a five-day horizon was introduced here.
 
## 13. Market breadth and the return gap

[Interactive panel](https://storstark3000.github.io/ibex35-forecasting/#breadth) · [Executed analysis](07_breadth.ipynb) · [Aggregate results](breadth.csv)

### Motivation and data

The index can rise even if fewer than half of its stocks advance. We observed this on nine of the 127 positive origins preceding the 255 targets. The question is whether participation across the basket helps predict the next close. [Research on breadth across markets and industries](https://www.sciencedirect.com/science/article/pii/S0264999319312982) motivates the question. It does not establish one-day predictability for this index.

We extended the BME close history with 196 daily Madrid bulletins, from [6 January](https://www.bolsasymercados.es/descargas/boletines/madrid/2025/01/06/1_7_0_20250106.pdf) to [9 October 2025](https://www.bolsasymercados.es/descargas/boletines/madrid/2025/10/09/1_7_0_20251009.pdf). Their last day overlaps the previous extract. All 35 overlapping closes agreed. [March](https://www.bolsasymercados.es/dam/descargas/indices/notices/technical-advisory-committee/aviso-comite-ibex-03-25.pdf), [June](https://www.bolsasymercados.es/dam/descargas/indices/notices/technical-advisory-committee/aviso-comite-ibex-06-25.pdf) and [September](https://www.bolsasymercados.es/dam/descargas/indices/notices/technical-advisory-committee/aviso-comite-ibex-09-25.pdf) reviews support the unchanged early membership. For later dates use each session's active basket, including the December 2026 replacement. Aena changed security identifier and split ten for one on 19 June 2025. Divide earlier closes by ten. Use the three special distributions described above when constructing reference prices. The older extension uses split-adjusted price changes and does not claim complete event-level reconstruction beyond the documented adjustments.

### Features and inference

1. **Breadth.** Divide the count of active stocks closing above their previous reference by 35 and multiply by 100. Flat stocks count in the denominator only. This is the focal hypothesis.
2. **Return gap.** Subtract the simple average of the 35 stock returns from the index's daily simple return and multiply by 100. This signed percentage-point gap captures divergence between capitalisation weights and equal weights. It is an imperfect proxy for concentration.
3. **Rate change.** Difference consecutive lagged €STR levels in percentage points and multiply by 100 to get basis points. Retain the previous study's publication buffer. A repeated observation yields zero change.
4. **Combinations.** Compare breadth plus gap and then both with the rate change. Each model also has its unchanged close-only control and the last-close reference.

Use only data through the forecast origin after daily closes are available. The first 250-feature context starts on 7 January 2025. No target-day membership, close or interest rate is supplied. The previous day's bulletin must be available, so the design makes no claim of execution at a specific clock time. Reuse the historical-input paths for Chronos 2 and Moirai, disabling cross-learning and keeping separate variates respectively. Each model was run again without additional inputs. Both reproduced the prior 255 base forecasts exactly.

### Evidence

Breadth reduced Chronos 2 MAE from 162.14 to 161.73 points but raised Moirai MAE from 158.19 to 168.27. Chronos 2 saved 1.88 points in the first 155 sessions and lost 1.86 in the final 100. The return gap was its best new input at 160.18, with a five-day block interval for savings of −2.08 to +6.79. None of the new variants beat the last close at 154.20 or improved on the prior EUR/USD and €STR pair for the same model across 255 sessions.

The first 155 and final 100 dates diagnose stability. Intervals use the paired circular procedure in section 12. Positive values favour the variant. The sample was already known, and these intervals do not account for the search across feature sets. No real-time forecast service was activated.
