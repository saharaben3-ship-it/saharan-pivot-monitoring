"""Build docs/index.html, a self-contained viewer of the 2025/26 results."""
import json
import lightgbm as lgb
from common import *

series, weather, F = build_all()
model = lgb.Booster(model_file=str(MODELS / f"lightgbm_ndvi_{ALERT_HORIZON}d.txt"))
res = pd.read_csv(RESULTS / "synthetic_anomaly_test.csv")
thr = res[res.model == "LightGBM"].threshold.iloc[0]
data = {}
for p, (v, _) in series.items():
    q = residuals(p, v, F[p], model, TEST)
    if len(q):
        al = alerts(q, thr)
        data[int(p)] = [[d.strftime("%Y-%m-%d"), round(float(y), 3), round(float(min(max(x, 0), 1)), 3), int(d in al)]
                        for d, y, x in zip(q.tdate, q.y, q.pred)]
page = (ROOT / "src" / "dashboard_template.html").read_text(encoding="utf-8")
(ROOT / "docs" / "index.html").write_text(page.replace("__DATA__", json.dumps(data, separators=(",", ":"))), encoding="utf-8")
print(len(data), "pivots")
