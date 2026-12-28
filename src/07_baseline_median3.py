"""Extra baseline: the forecast is the median of the last 3 observations."""
import numpy as np, pandas as pd, lightgbm as lgb
from common import *

src = open(ROOT / "src" / "05_detect_anomalies.py", encoding="utf-8").read()
exec(src.split("rows = []")[0])          # reuse threshold() and synthetic_test()

rng = np.random.RandomState(1)
for h in HORIZONS:
    r = supervised(series, F, h)
    te = r[r.s_origin == TEST]
    m = lgb.Booster(model_file=str(MODELS / f"lightgbm_ndvi_{h}d.txt"))
    lg = (te.ndvi + m.predict(te[feature_columns(F[0])])).clip(0, 1)
    veg = (te.ndvi > 0.25) | (te.y > 0.25)
    for name, p in [("median3", te.med3), ("persistence", te.ndvi), ("LightGBM", lg)]:
        e = (p - te.y).abs()
        print(h, name, round(e.mean(), 4), "veg", round(e[veg].mean(), 4))
    g = pd.DataFrame(dict(p=te["pivot"], d=(te.med3 - te.y).abs() - (lg - te.y).abs()))
    a = g.groupby("p").d.agg(["sum", "count"]).values
    b = [(lambda s: s[:, 0].sum() / s[:, 1].sum())(a[rng.randint(len(a), size=len(a))]) for _ in range(2000)]
    print(h, "gain vs median3 CI", np.percentile(b, [2.5, 97.5]).round(4))

class Med3:
    def predict(self, X):
        return (X.med3 - X.ndvi).values

thr = threshold(Med3(), ALERT_QUANTILE)
Q = {p: residuals(p, series[p][0], F[p], Med3(), TEST) for p in series}
R = [synthetic_test(Med3(), thr, Q, s) for s in SEEDS]
print("median3 thr", round(thr, 3), "chance", round(np.mean([x[0] for x in R]), 3))
for a in AMPS:
    print(a, "detect", round(np.mean([np.mean(~np.isnan(x[1][a])) for x in R]), 3),
          "delay", np.median([np.nanmedian(x[1][a]) for x in R]))
print("episodes", sum(len(episodes(alerts(q, thr))) for q in Q.values() if len(q)))
