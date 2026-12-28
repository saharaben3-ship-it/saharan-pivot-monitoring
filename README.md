# Machine Learning-Based NDVI Forecasting and Detection of Vegetation Decline in Saharan Pivot-Irrigated Fields: A Sentinel-2 and ERA5-Land Study around El Meniaa, Algeria

**Sentinel-2 time series, ERA5-Land weather and LightGBM, El Meniaa region, Algeria**

## Research question

> Can machine learning models use historical Sentinel-2 NDVI time series and ERA5-Land weather data to forecast vegetation dynamics in center-pivot-irrigated fields 5, 10, and 15 days ahead and identify abnormal vegetation declines?

## Short answer

**Forecasting: yes. Detection: only for large declines, and not yet validated in the field.**

- LightGBM reduces the forecast error (MAE) compared with persistence by about 20% at 5 days, 21% at 10 days and 31% at 15 days (test season 2025/26).
- Artificial NDVI drops of 0.3 are detected in 69% of cases (persistence: 34%), with a median delay of 12 days.
- Drops of 0.1 (19%) are close to the chance level (11%).

## Results

| Horizon | Seasonal mean MAE | Median-of-3 MAE | Persistence MAE | LightGBM MAE | LightGBM MAE, vegetated dates |
|---|---|---|---|---|---|
| 5 days | 0.221 | 0.061 | 0.051 | **0.041** | 0.067 |
| 10 days | 0.221 | 0.085 | 0.073 | **0.058** | 0.093 |
| 15 days | 0.220 | 0.109 | 0.096 | **0.066** | 0.103 |

| Injected NDVI drop | LightGBM detection | Persistence detection | Median-of-3 detection | Chance level |
|---|---|---|---|---|
| 0.1 | 19% | 14% | 14% | 11% |
| 0.2 | 41% | 23% | 21% | 11% |
| 0.3 | 69% | 34% | 27% | 11% |

Chance level shown for LightGBM and persistence; for the median-of-3 baseline it is 9%.

A median-of-three-observations baseline performed worse than persistence, which was therefore retained as the reference.

Real data, 2025/26: 32 alert episodes on 28 pivots. 12 are drops to bare soil (harvest or cut likely) and 20 are declines on vegetated fields.

![Forecast error](figures/fig3_forecast_error.png)
![Detection rate](figures/fig4_detection_rate.png)
![Alert example](figures/fig5_alert_example.png)

## Method

| Step | What is done | File |
|---|---|---|
| 1 | Check image availability (first tested on Ouargla) | `gee/01_image_availability_audit.js` |
| 2 | Compare four Saharan zones; El Meniaa chosen | `gee/02_zone_comparison.js` |
| 3 | Hand-pick 79 pivots from a map of cereal-like seasons (2019/20 to 2023/24) | `gee/03_pivot_selection_map.js` |
| 4 | Export NDVI and NDRE per pivot (Sentinel-2, 150 m radius) | `gee/04_export_ndvi_series.js` |
| 5 | Export daily weather (ERA5-Land) | `gee/05_export_weather.js` |
| 6 | Clean the series | `src/01_clean_series.py` |
| 7 | Describe crop cycles (not used by the model) | `src/02_detect_cycles.py` |
| 8 | Compute degree days and FAO-56 ET0 | `src/03_weather_et0.py` |
| 9 | Train and evaluate the models | `src/04_train_models.py` |
| 10 | Alerts and artificial-anomaly test | `src/05_detect_anomalies.py` |
| 11 | Results viewer | `src/06_build_dashboard.py`, https://saharaben3-ship-it.github.io/saharan-pivot-monitoring/ |

**Data split (by time):** training 2019/20 to 2023/24, tuning 2024/25, test 2025/26. A season runs from 1 September.

**Alert rule:** two consecutive vegetated observations below the forecast issued about 10 days earlier by more than a threshold. The horizon and threshold quantile were chosen on 2024/25.

## Study area

![Selected pivots](figures/fig1_study_pivots.png)

The pivots spread over about 220 km from north to south, around El Meniaa. Their administrative boundaries have not been checked.

## Limitations

- **No field data.** Alerts are statistical deviations, not confirmed agronomic stress.
- **Crop type unknown.** Fields are described as cereal-like, not as durum wheat.
- **Manual pivot selection**, which may favour regularly cultivated fields.
- **Artificial anomalies** test the algorithm, not its agronomic validity.
- **One test season** (2025/26).
- **Cleaning:** forecast targets are filtered for isolated dips using the following image. The synthetic test and alerts use unfiltered observations.
- **Pivot 26** is excluded from March 2024 (irregular pattern, possibly lucerne, seen on visual inspection).
- **Weather:** about 11 km grid. ET0 assumes 400 m altitude and is probably underestimated (wind averaging).

## Reproduce

```bash
pip install -r requirements.txt
cd src
python 01_clean_series.py
python 02_detect_cycles.py
python 03_weather_et0.py
python 04_train_models.py
python 05_detect_anomalies.py
python 06_build_dashboard.py
python 07_baseline_median3.py
python make_figures.py
```

The raw exports are in `data/raw/`, so Google Earth Engine is not needed to rerun the Python steps. Tested with numpy 2.5.3, pandas 3.0.5, scipy 1.18.1, LightGBM 4.7.0 and matplotlib 3.11.2.

## Data sources

- Copernicus Sentinel-2 surface reflectance (`COPERNICUS/S2_SR_HARMONIZED`), through Google Earth Engine
- ERA5-Land daily aggregates (`ECMWF/ERA5_LAND/DAILY_AGGR`), Copernicus Climate Change Service

## Author

Sarra Benmansour, Université Abou Bekr Belkaid, Tlemcen
