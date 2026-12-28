# Project log, from start to finish

| # | Step | Outcome |
|---|---|---|
| 1 | Which satellite parameters can indicate durum wheat growth stages? | Optical and radar indices give indications; stages need field validation |
| 2 | Is the data available for the Algerian Sahara? | Images and weather yes; field management data no |
| 3 | Reframe the question | From growth stages to forecasting trajectories and detecting deviations |
| 4 | Image availability audit (Ouargla) | 7 complete seasons; images not the limiting factor |
| 5 | Comparison of four zones by satellite (2019 to 2026) | El Meniaa retained: good history, mainly durum wheat according to press reports of the agricultural services |
| 6 | Selection of pivots | 79 pivots |
| 7 | Extraction and cleaning of NDVI/NDRE series | 57,312 pivot-date observations |
| 8 | Crop cycle segmentation | 613 cycles, 591 complete and well observed |
| 9 | Daily weather and ET0 | 197,105 pivot-days |
| 10 | LightGBM forecasts at 5, 10 and 15 days | Better than persistence and seasonal mean |
| 11 | Deviation detection and artificial anomalies | Useful for large drops only |
| 12 | Results viewer | `docs/index.html` |

**Next:** visual and field check of alerts, literature review, full paper (deadline 15 January 2027).
