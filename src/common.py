"""Shared paths, feature engineering, baselines and alert rule."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, PROC = ROOT / "data" / "raw", ROOT / "data" / "processed"
MODELS, RESULTS, FIGURES = ROOT / "models", ROOT / "results", ROOT / "figures"

HORIZONS = (5, 10, 15)
TRAIN_LAST, VAL, TEST = 2023, 2024, 2025          # season = year of its 1 September
ALERT_HORIZON, ALERT_QUANTILE = 10, 0.05          # chosen on the 2024/25 season
LUCERNE_PIVOT, LUCERNE_FROM = 26, "2024-03-01"    # excluded after visual inspection

def season(d):
    return d.year - (d.month < 9)

def load_series():
    s = pd.read_csv(PROC / "ndvi_series_clean.csv", parse_dates=["date"])
    out = {}
    for p, d in s.groupby("pivot"):
        d = d[(d.ndvi_suspect == 0) & (d.NDVI_mean >= 0)].sort_values("date").set_index("date")
        if p == LUCERNE_PIVOT:
            d = d[d.index < LUCERNE_FROM]
        out[p] = (d.NDVI_mean.copy(), d.NDRE_mean.copy())
    return out

def load_weather():
    w = pd.read_csv(PROC / "weather_daily_et0.csv", parse_dates=["date"])
    out = {}
    for p, x in w.groupby("pivot"):
        x = x.set_index("date")
        f = {}
        for n in (10, 30):                        # past-only rolling sums
            for c in ["tmoy", "tmax", "et0_mm", "pluie_mm", "gdd0"]:
                f[f"{c}_{n}"] = x[c].rolling(n, min_periods=n).sum()
        out[p] = pd.DataFrame(f)
    return out

def drop_isolated_dips(v):
    """Remove single-date drops (haze, sand veil). Uses the next image: targets only."""
    nb = pd.concat([v.shift(1), v.shift(-1)], axis=1).min(axis=1)
    return v[~((nb - v) > 0.15)]

def features(p, v, red_edge, weather):
    """One row per observation, built from that date and earlier only."""
    t = v.index
    days = (t - t[0]).days.values
    def at(off):
        return v.values[np.clip(np.searchsorted(days, days - off, side="right") - 1, 0, None)]
    f = pd.DataFrame(dict(
        pivot=p, date=t, ndvi=v.values, med3=v.rolling(3, min_periods=1).median().values,
        ndre=red_edge.values, l1=v.shift(1).values, l2=v.shift(2).values, l3=v.shift(3).values,
        dt1=np.r_[np.nan, np.diff(days)], d10=v.values - at(10), d20=v.values - at(20),
        d40=v.values - at(40), max90=v.rolling("91D").max().values,
        min90=v.rolling("91D").min().values,
        sin=np.sin(2 * np.pi * t.dayofyear / 365.25), cos=np.cos(2 * np.pi * t.dayofyear / 365.25)))
    mx = weather[p].loc[t]
    for c in mx:
        f[c] = mx[c].values
    return f.iloc[6:]

def feature_columns(f):
    return [c for c in f.columns if c not in ("pivot", "date")]

def build_all():
    series, weather = load_series(), load_weather()
    F = {p: features(p, v, re, weather) for p, (v, re) in series.items()}
    return series, weather, F

def supervised(series, F, h):
    """Pairs (features at date t, cleaned NDVI observed about h days later)."""
    out = []
    for p, f in F.items():
        ct = drop_isolated_dips(series[p][0]).rename("y").rename_axis("tdate").reset_index()
        x = pd.merge_asof(f.assign(tg=f.date + pd.Timedelta(days=h)).sort_values("tg"), ct,
                          left_on="tg", right_on="tdate", direction="nearest",
                          tolerance=pd.Timedelta(days=2))
        out.append(x.dropna(subset=["y"]).query("tdate > date"))
    r = pd.concat(out)
    r["s_origin"] = r.date.dt.year - (r.date.dt.month < 9)
    r["s_target"] = r.tdate.dt.year - (r.tdate.dt.month < 9)
    return r

def residuals(p, v, f, model, season_id, h=ALERT_HORIZON):
    """Observed minus predicted, the forecast being issued at least h-1 days earlier."""
    o = v[[season(x) == season_id for x in v.index]]
    q = pd.merge_asof(
        pd.DataFrame(dict(tdate=o.index, y=o.values, lim=o.index - pd.Timedelta(days=h - 1))),
        f, left_on="lim", right_on="date", direction="backward",
        tolerance=pd.Timedelta(days=6)).dropna(subset=["date"])
    if not len(q):
        return q.assign(pred=[], res=[], veg=[])
    pred = q.ndvi + (model.predict(q[feature_columns(f)]) if model is not None else 0)
    return q.assign(pred=pred, res=q.y - pred, veg=(q.ndvi > 0.25) | (q.y > 0.25))

def alerts(q, thr):
    """Two consecutive vegetated observations below the threshold."""
    low = (q.res < thr) & q.veg
    both = low & low.shift(1, fill_value=False) & (q.tdate.diff().dt.days <= 12)
    return list(q.tdate[both])

def episodes(dates):
    out = []
    for a in dates:
        if not out or (a - out[-1][1]).days > 15:
            out.append([a, a])
        else:
            out[-1][1] = a
    return out
