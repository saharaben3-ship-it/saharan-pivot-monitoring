"""Raw Sentinel-2 export -> one clean row per pivot and date."""
import numpy as np
import pandas as pd
from common import RAW, PROC

d = pd.read_csv(RAW / "ndvi_series_raw.csv.gz", parse_dates=["date"])
d = d[d.NDVI_count >= 0.8 * d.groupby("pivot").NDVI_count.transform("max")]
g = d.groupby(["pivot", "date"], as_index=False)[
    ["lon", "lat", "NDVI_mean", "NDRE_mean", "NDVI_count"]].mean()
y = np.where(g.date.dt.month >= 9, g.date.dt.year, g.date.dt.year - 1)
g["season"] = [f"{a}/{a + 1}" for a in y]
g["ndvi_suspect"] = (g.NDVI_mean > 0.95).astype(int)
g[["lon", "lat"]] = g[["lon", "lat"]].round(6)
g.sort_values(["pivot", "date"]).to_csv(PROC / "ndvi_series_clean.csv", index=False,
                                        date_format="%Y-%m-%d")
print(len(d), "->", len(g), "rows;", int(g.ndvi_suspect.sum()), "flagged")
