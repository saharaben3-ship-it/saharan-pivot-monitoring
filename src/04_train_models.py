"""Train one LightGBM model per horizon and compare it with two baselines on 2025/26."""
import lightgbm as lgb
import numpy as np
import pandas as pd
from common import *

series, weather, F = build_all()
cols = feature_columns(F[0])
clim = {}                       # per-pivot seasonal mean, training seasons only
for p, (v, _) in series.items():
    c = drop_isolated_dips(v)[:f"{TRAIN_LAST + 1}-08-31"]
    c = c.groupby(c.index.dayofyear).mean().reindex(range(1, 367))
    clim[p] = pd.concat([c, c, c]).interpolate().rolling(15, center=True, min_periods=1).mean().iloc[366:732].values

rows, preds, rng = [], [], np.random.RandomState(1)
for h in HORIZONS:
    r = supervised(series, F, h)
    tr = r[r.s_target <= TRAIN_LAST]
    va = r[(r.s_origin == VAL) & (r.s_target == VAL)]
    te = r[r.s_origin == TEST]
    model = lgb.train(
        dict(objective="huber", alpha=0.05, learning_rate=0.02, num_leaves=31, min_data_in_leaf=100,
             feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, seed=1, verbose=-1),
        lgb.Dataset(tr[cols], tr.y - tr.ndvi), 5000,
        valid_sets=[lgb.Dataset(va[cols], va.y - va.ndvi)],
        callbacks=[lgb.early_stopping(150, verbose=False)])
    model.save_model(str(MODELS / f"lightgbm_ndvi_{h}d.txt"), num_iteration=model.best_iteration)
    lg = (te.ndvi + model.predict(te[cols])).clip(0, 1)
    cl = pd.Series([clim[p][d.dayofyear - 1] for p, d in zip(te["pivot"], te.tdate)], index=te.index)
    veg = (te.ndvi > 0.25) | (te.y > 0.25)
    for name, pred in [("Seasonal mean", cl), ("Persistence", te.ndvi), ("LightGBM", lg)]:
        e = pred - te.y
        rows.append(dict(horizon_days=h, model=name, n=len(te), MAE=e.abs().mean(),
                         RMSE=np.sqrt((e ** 2).mean()), MAE_vegetated=e[veg].abs().mean()))
    # 95% interval of the MAE gain over persistence, resampling whole pivots
    gain = pd.DataFrame(dict(p=te["pivot"], d=(te.ndvi - te.y).abs() - (lg - te.y).abs()))
    g = gain.groupby("p").d.agg(["sum", "count"]).values
    boot = [(lambda s: s[:, 0].sum() / s[:, 1].sum())(g[rng.randint(len(g), size=len(g))]) for _ in range(2000)]
    print(h, "d: MAE gain over persistence, 95% CI", np.percentile(boot, [2.5, 97.5]).round(4))
    preds.append(dict(horizon_days=h, gain=gain.d.mean(), low=np.percentile(boot, 2.5), high=np.percentile(boot, 97.5)))
pd.DataFrame(rows).round(4).to_csv(RESULTS / "forecast_metrics_test_2025_26.csv", index=False)
pd.DataFrame(preds).round(4).to_csv(RESULTS / "mae_gain_over_persistence_ci.csv", index=False)
print(pd.DataFrame(rows).round(3).to_string(index=False))
