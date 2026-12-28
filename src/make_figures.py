"""Figures used in the README and the paper."""
import lightgbm as lgb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import *

BLUE, ORANGE, GREY, RED = "#2a78d6", "#eb6834", "#8a8a85", "#d03b3b"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": .25})
def save(name):
    plt.tight_layout(); plt.savefig(FIGURES / name, dpi=160); plt.close()

pv = pd.read_csv(PROC / "pivot_points.csv")
plt.figure(figsize=(6, 5.5))
plt.scatter(pv.lon, pv.lat, s=22, color=BLUE, label="Selected pivots (79)")
plt.scatter([2.88], [30.58], marker="*", s=180, color=ORANGE, label="El Meniaa city")
plt.xlabel("Longitude (deg E)"); plt.ylabel("Latitude (deg N)"); plt.legend(frameon=False)
plt.gca().set_aspect(1 / np.cos(np.radians(30.6))); save("fig1_study_pivots.png")

series, weather, F = build_all()
c = pd.read_csv(PROC / "crop_cycles.csv", parse_dates=["peak"])
fig, ax = plt.subplots(3, 1, figsize=(10, 6.5), sharex=True, sharey=True)
for a, p in zip(ax, (30, 45, 76)):
    v = series[p][0]
    a.plot(v.index, v.values, color=BLUE, lw=1)
    a.set_title(f"Pivot {p}", loc="left", fontsize=10); a.set_ylabel("NDVI"); a.set_ylim(0, 1)
save("fig2_example_series.png")

m = pd.read_csv(RESULTS / "forecast_metrics_test_2025_26.csv")
t = m.pivot(index="horizon_days", columns="model", values="MAE")[["Seasonal mean", "Persistence", "LightGBM"]]
ax = t.plot.bar(color=[GREY, ORANGE, BLUE], figsize=(7, 4), rot=0, width=.75)
ax.set_ylim(0, 0.3); ax.set_xlabel("Forecast horizon (days)"); ax.set_ylabel("MAE (NDVI), test 2025/26"); ax.legend(frameon=False); ax.grid(axis="x", alpha=0)
save("fig3_forecast_error.png")

s = pd.read_csv(RESULTS / "synthetic_anomaly_test.csv")
plt.figure(figsize=(6, 4))
for name, col in [("LightGBM", BLUE), ("Persistence", ORANGE)]:
    x = s[s.model == name]; plt.plot(x.injected_drop, 100 * x.detection_rate, "o-", color=col, label=name)
plt.axhline(100 * s.chance_rate.iloc[0], color=GREY, ls="--", label="Chance level")
plt.xticks([.1, .2, .3]); plt.xlabel("Injected NDVI drop"); plt.ylabel("Detected within 30 days (%)")
plt.ylim(0, 100); plt.legend(frameon=False); save("fig4_detection_rate.png")

model = lgb.Booster(model_file=str(MODELS / f"lightgbm_ndvi_{ALERT_HORIZON}d.txt"))
thr = s[s.model == "LightGBM"].threshold.iloc[0]
q = residuals(2, series[2][0], F[2], model, TEST); al = alerts(q, thr)
plt.figure(figsize=(9, 3.8))
plt.plot(q.tdate, q.y, color=BLUE, label="Observed"); plt.plot(q.tdate, q.pred, color=ORANGE, label="Predicted")
plt.scatter(al, q.set_index("tdate").y.loc[al], color=RED, zorder=3, label="Alert")
plt.ylabel("NDVI"); plt.title("Pivot 2, 2025/26", loc="left"); plt.legend(frameon=False); save("fig5_alert_example.png")
print("figures done")
