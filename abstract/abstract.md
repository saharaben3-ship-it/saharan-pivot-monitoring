# Machine Learning-Based NDVI Forecasting and Detection of Vegetation Decline in Saharan Pivot-Irrigated Fields: A Sentinel-2 and ERA5-Land Study around El Meniaa, Algeria

**By:** Sarra Benmansour, Université Abou Bekr Belkaid, Tlemcen
**Supervisors:** KAZI TANI L., KAZI TANI L. M.
**Target:** NC2AI 2027, priority area: food security

## Abstract

Center-pivot irrigation is expanding cereal production in the Algerian Sahara, yet field observations for monitoring these crops are scarce. This study investigates whether machine learning models can use historical Sentinel-2 NDVI time series and ERA5-Land weather data to forecast short-term vegetation dynamics in pivot-irrigated fields and detect abnormal declines 5 to 15 days ahead, and use these forecasts to detect abnormal declines. We built time series for 79 manually selected pivots around El Meniaa from Sentinel-2 imagery (2019–2026) and ERA5-Land weather. LightGBM models were trained on five seasons, tuned on 2024/25 and tested on 2025/26 to forecast NDVI 5, 10 and 15 days ahead. Compared with persistence, the models reduced mean absolute error by about 20%, 21% and 31%, reaching 0.041, 0.058 and 0.066. An alert was raised when two consecutive observations fell well below the 10-day forecast. In a test with artificial anomalies, drops of 0.3 NDVI were detected within 30 days in 69% of cases, against 34% for a persistence-based detector, with a median delay of 12 days. Drops of 0.2 and 0.1 were detected in only 41% and 19% of cases, the latter close to the 11% chance level. The approach can therefore help prioritise fields showing large declines, but it is not yet an agronomic early-warning system: crop types are unverified and alerts have not been confirmed in the field. Field validation is the next step.

**Keywords:** remote sensing, Sentinel-2, NDVI forecasting, LightGBM, anomaly detection, center-pivot irrigation, food security, Sahara
