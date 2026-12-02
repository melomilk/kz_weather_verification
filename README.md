# Does the benchmark pick the right winner? Checking AI weather forecasts against real stations in Kazakhstan

*some preface:* I was interested in continuing my research project on kazakh steppes, but instead of simply continuing my research on land classification/degradation, I was neglecting one factor that (highkey) affects land condition: weather and climate. Kazakhstan is known for its sharply continental (and largely arid or semi-arid) climate. I wanted to know how well forecasts and the datasets used to score them hold up in a place like this, and if having few weather stations makes them less accurate(?). So I used real station observations as the reference and compared regions with dense and sparse station networks.
one part of my starting idea did not hold up: within each region, the number of nearby stations did not explain how far ERA5 was from the stations. The larger errors in Kazakhstan seem to come at least partly from its climate, since the US Northern Plains, with many stations and a similar climate, show errors almost as large.

**Main finding:** In Kazakhstan, the standard benchmark method says ECMWF's HRES forecasts 2 m temperature better than GraphCast at 1-2 days ahead. Real weather stations say the opposite: GraphCast is about 0.4 °C more accurate. In Germany and the US Northern Plains, both methods agree that GraphCast is better.

![GraphCast minus HRES, scored by the standard benchmark and by real stations](fig4_benchmark_vs_stations.png)

*Below zero means GraphCast is better. In Kazakhstan, the benchmark (grey) puts HRES ahead at days 1-2, while stations (blue) put GraphCast clearly ahead. Bars are 95% intervals.*

## The question

Weather models are usually scored against a gridded "answer key", not against real thermometers:

- AI models like GraphCast and Pangu-Weather are scored against **ERA5**, the dataset they were trained on.
- ECMWF's physics model **HRES** is scored against **its own starting analysis** (HRES t=0).

This is the standard method used by WeatherBench 2. It works well where there are many observations. But in regions with fewer observations, the answer key itself can be wrong, and a forecast that shares its mistakes looks better than it is.

So I asked: **in Kazakhstan, does scoring against real stations give the same picture as the standard benchmark?**

## What I did

- **Forecasts:** GraphCast, Pangu-Weather and IFS HRES for all of 2020, from WeatherBench 2. The stored GraphCast version was trained on data up to 2019, so 2020 is unseen.
- **Variable:** 2 m temperature, at lead times of 1, 2, 3, 5, 7 and 10 days.
- **Stations:** hourly observations from NOAA's GHCNh.
- **Regions:**
  - **Kazakhstan:** the test region, with relatively few stations for its size.
  - **Germany:** a control with a dense station network.
  - **US Northern Plains:** a control with a dense network and a cold continental climate similar to Kazakhstan's.
- **Each forecast is scored three ways:** against its usual answer key, against stations, and the answer key itself against stations.

**Processing steps:**

1. **Station selection:** randomly selected stations per region, keeping only those that report at least half the time.
2. **Quality control:** removed observations flagged as failed by NOAA, impossible values, and readings more than 30 °C from ERA5.
3. **Time matching:** each observation was matched to 00 or 12 UTC, within 30 minutes.
4. **Interpolation:** gridded values were interpolated to each station (bilinear).
5. **Height correction:** values were adjusted from model terrain height to station height (6.5 °C per km). Stations more than 300 m from model terrain, or on water, were dropped.
6. **Fairness check:** all models were scored on exactly the same station/time cases.
7. **Confidence intervals:** 95% intervals from resampling whole days (2,000 times). Stations on the same day share the same weather, so resampling individual rows would make the intervals too narrow.

After filtering, the dataset has **225 stations** (73 in Kazakhstan, 73 in Germany, 79 in the US Northern Plains) and about 2.8 million forecast-observation pairs.

## Results

### 1. The ranking reverses in Kazakhstan

GraphCast minus HRES, in typical error (RMSE, °C). Negative means GraphCast is better. Brackets show 95% intervals.

| Region | Lead | Standard benchmark | Against stations | Same winner? |
|---|---|---|---|---|
| **Kazakhstan** | **1 day** | **+0.22** [+0.20, +0.25] HRES better | **-0.40** [-0.44, -0.36] GraphCast better | **No** |
| **Kazakhstan** | **2 days** | **+0.10** [+0.06, +0.13] HRES better | **-0.45** [-0.49, -0.41] GraphCast better | **No** |
| Germany | 1 day | -0.15 [-0.18, -0.13] | -0.18 [-0.21, -0.16] | Yes |
| US N. Plains | 1 day | -0.10 [-0.15, -0.05] | -0.48 [-0.53, -0.44] | Yes |

From 3 days onward, the benchmark difference in Kazakhstan is no longer clear, while stations still show GraphCast ahead.

Day-1 errors in Kazakhstan:

| | Against own answer key | Against stations |
|---|---|---|
| GraphCast | 1.13 °C | 2.27 °C |
| HRES | 0.90 °C | 2.67 °C |

### 2. Why: both answer keys are worse in Kazakhstan, and HRES's most of all

Typical error of each answer key against stations (°C):

| Region | ERA5 | HRES analysis (t=0) | Difference |
|---|---|---|---|
| Germany | 1.30 | 1.43 | 0.13 |
| US N. Plains | 1.66 | 1.89 | 0.23 |
| **Kazakhstan** | **2.11** | **2.49** | **0.38** |

A forecast and the analysis it starts from share many of the same errors, so scoring a model against its own analysis hides those errors. In Kazakhstan, HRES's analysis is furthest from the stations, so the standard benchmark favours HRES the most there.

### 3. Other results

- **Scoring against an answer key hides a lot of error everywhere.** GraphCast's day-1 error in Kazakhstan doubles from 1.13 °C to 2.27 °C when measured against stations. In absolute terms, about 1.1 °C of error is hidden in Kazakhstan, compared with about 0.7 °C in Germany and the US Northern Plains.
- **GraphCast's lead over Pangu-Weather in Kazakhstan almost disappears against stations.** At day 1, it shrinks from 0.11 °C against ERA5 to 0.01 °C against stations. Both models are trained on ERA5, so this comparison is fair. In the control regions, the lead shrinks by about 40%.
- **HRES runs too warm during Kazakh cold spells.** On the days HRES forecast the coldest weather (coldest 10%, winter, day 1), it was on average 1.8 °C too warm, against 0.7 °C for GraphCast. I condition on forecast cold, not observed cold. Selecting only the coldest *observed* days makes every forecast look too warm, a statistical artefact.
- **Errors are largest in winter.** In Kazakhstan, day-3 errors are about 3.1-3.5 °C in winter, against 2.3-2.8 °C in summer.
- **Station density did not explain the ERA5 errors** within regions. The correlations pointed in different directions, so I make no claim about it.

## Figures

| File | What it shows |
|---|---|
| `fig4_benchmark_vs_stations.png` | **Main result.** GraphCast minus HRES, scored by the standard benchmark (each model against its own analysis) and against stations, with 95% intervals. Made by `make_reversal_figure.py` from `fair_hres_comparison.csv` |
| `fig1_rmse_by_reference.png` | Error vs lead time for each model, scored against ERA5 (dashed) and against stations (solid), for each region |
| `fig2_kz_era5_bias_map.png` | Where ERA5 runs too warm or too cold at Kazakh stations |
| `fig3_graphcast_vs_hres.png` | GraphCast minus HRES with *both* models scored against ERA5 (not the fair benchmark, since HRES does not start from ERA5) and against stations |

## Result files

| File | What it contains |
|---|---|
| `fair_hres_comparison.csv` | GraphCast vs HRES: standard benchmark scoring vs station scoring, with intervals (the main result) |
| `scores.csv` | Error of every model, region and lead time, against ERA5 and against stations |
| `rank_comparison.csv` | GraphCast vs HRES and vs Pangu-Weather, with both scored against ERA5 and against stations |
| `station_level.csv` | ERA5 error at each station |
| `cold_extremes.csv` | Forecast bias on the coldest winter days |

## Limitations

- **One year and one variable:** only 2020 and 2 m temperature.
- **Two times of day:** observations are used only at 00 and 12 UTC, which is morning and evening in Kazakhstan. Midday and the coldest pre-dawn hours are not tested.
- **Stations are not fully independent:** ERA5 and the HRES analysis use reports from many of the same stations. This should make the answer keys look *closer* to the stations than they really are, so the true gaps are probably larger.
- **Point vs grid:** a station measures one point, while a model grid cell covers about 25 km. This affects all regions, which is why the comparison focuses on what is different in Kazakhstan.
- **Simple height correction:** the fixed 6.5 °C per km rule is wrong during winter temperature inversions. Stations with large height differences were removed to limit this.

## How to run it

1. Open `kz_weather_verification.ipynb` in Google Colab. No GPU is needed.
2. Run all cells with `QUICK = True` first. This uses 20 days and 15 stations per region and takes a few minutes. Check the sanity-check cell output.
3. Set `QUICK = False` and run all again for the full year. Downloaded data is cached in Google Drive (`kz_weather/full`), so a disconnect does not lose finished steps.

All data is public: WeatherBench 2 on Google Cloud Storage (anonymous access) and NOAA GHCNh.

## Data and related work

- Rasp et al. (2024). *WeatherBench 2: A benchmark for the next generation of data-driven global weather models.*
- Lam et al. (2023). *Learning skillful medium-range global weather forecasting* (GraphCast).
- Bi et al. (2023). *Accurate medium-range global weather forecasting with 3D neural networks* (Pangu-Weather).
- Hersbach et al. (2020). *The ERA5 global reanalysis.*
- NOAA NCEI. *Global Historical Climatology Network hourly (GHCNh).*
- Guk (2026). *GraphCast faithfully reproduces ERA5 near-surface wind speed at Antarctic stations, but ERA5 itself deviates substantially from in-situ observations.* EMS Annual Meeting. A similar three-way comparison for Antarctic winds.
- *Error in ERA5 2m Temperature identified using GraphCast* (2026), arXiv:2601.04701. An ERA5 error over Ethiopia mistaken for a GraphCast error.
- *Verification against in-situ observations for Data-Driven Weather Prediction* (2023), arXiv:2305.00048.

## Author

Milana Pak, Information Systems, Kazakh-British Technical University (KBTU), Almaty.
GitHub: [melomilk](https://github.com/melomilk) · Email: pakmv2006@gmail.com
