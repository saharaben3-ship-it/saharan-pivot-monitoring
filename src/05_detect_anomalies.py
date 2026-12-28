"""Alert rule, synthetic-anomaly test and list of real alerts for 2025/26."""
import lightgbm as lgb
import numpy as np
import pandas as pd
from common import *

series, weather, F = build_all()
H = ALERT_HORIZON
model = lgb.Booster(model_file=str(MODELS / f"lightgbm_ndvi_{H}d.txt"))
AMPS, SEEDS = (0.1, 0.2, 0.3), range(5)

def threshold(m, q):
    Q = {p: residuals(p, series[p][0], F[p], m, VAL) for p in series}
    return pd.concat([x[x.veg] for x in Q.values() if len(x)]).res.quantile(q)

def inject(v, re, t0, amp):
    k = (v.index - t0).days.values
    w = np.where((k >= 0) & (k <= 30), np.clip(k / 10, 0, 1), 0)
    v2 = pd.Series(np.maximum(v.values - amp * w, np.minimum(v.values, 0.1)), index=v.index)
    return v2, re * (v2 / v.clip(lower=0.01)).clip(0, 1)

def synthetic_test(m, thr, Q, seed):
    rng = np.random.RandomState(seed)
    chance, out = [], {a: [] for a in AMPS}
    for p, (v, re) in series.items():
        if not len(Q[p]):
            continue
        base = alerts(Q[p], thr)
        cand = [t for t, y in v.items() if season(t) == TEST and y > 0.5
                and t <= v.index.max() - pd.Timedelta(days=30)]
        if not cand:
            continue
        t0 = cand[rng.randint(len(cand))]
        end = t0 + pd.Timedelta(days=30)
        chance.append(any(t0 < a <= end for a in base))
        for amp in AMPS:
            v2, re2 = inject(v, re, t0, amp)
            q2 = residuals(p, v2, features(p, v2, re2, weather), m, TEST)
            hit = [a for a in alerts(q2, thr) if t0 < a <= end]
            out[amp].append((hit[0] - t0).days if hit else np.nan)
    return np.mean(chance), out

rows = []
for name, m in [("LightGBM", model), ("Persistence", None)]:
    thr = threshold(m, ALERT_QUANTILE)
    Q = {p: residuals(p, series[p][0], F[p], m, TEST) for p in series}
    R = [synthetic_test(m, thr, Q, s) for s in SEEDS]
    for a in AMPS:
        rows.append(dict(model=name, injected_drop=a, threshold=thr,
                         detection_rate=np.mean([np.mean(~np.isnan(r[1][a])) for r in R]),
                         median_delay_days=np.median([np.nanmedian(r[1][a]) for r in R]),
                         chance_rate=np.mean([r[0] for r in R]), n_pivots=len(R[0][1][a])))
    if m is not None:
        lonlat = pd.read_csv(PROC / "ndvi_series_clean.csv").groupby("pivot")[["lon", "lat"]].first()
        out = []
        for p, q in Q.items():
            if not len(q):
                continue
            for a, b in episodes(alerts(q, thr)):
                w = q[(q.tdate >= a) & (q.tdate <= b)]
                i = w.res.idxmin()
                out.append(dict(pivot=p, lon=lonlat.lon[p], lat=lonlat.lat[p], start=a, end=b,
                                ndvi_observed=round(w.y[i], 2), ndvi_predicted=round(w.pred[i], 2),
                                gap=round(w.res[i], 2),
                                likely_reading="drop to bare soil (harvest or cut likely)"
                                if w.y[i] < 0.25 else "decline while vegetated (to check)"))
        o = pd.DataFrame(out).sort_values("gap")
        o.to_csv(RESULTS / "alerts_2025_26.csv", index=False, date_format="%Y-%m-%d")
        print(len(o), "alert episodes on", o["pivot"].nunique(), "pivots")
        print(o.likely_reading.value_counts().to_string())
pd.DataFrame(rows).round(3).to_csv(RESULTS / "synthetic_anomaly_test.csv", index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False))
