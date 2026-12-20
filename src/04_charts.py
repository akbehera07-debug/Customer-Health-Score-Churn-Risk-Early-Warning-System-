"""Charts used in the README."""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports/figures"
df = pd.read_csv(ROOT / "data/processed/customers_scored.csv")

BLUE, RED, AMBER, GREEN, GREY = "#2F5D8A", "#C0392B", "#E0A030", "#3C8D5A", "#8A8A8A"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})


def pct_labels(ax, bars, vals):
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.01, f"{v:.0%}",
                ha="center", va="bottom")


# 1. churn rate by health band
g = df.groupby("health_band")["Churn_Flag"].agg(["mean", "count"]).reindex(["Healthy", "At-Risk", "Critical"])
fig, ax = plt.subplots(figsize=(5.5, 3.6))
bars = ax.bar(g.index, g["mean"], color=[GREEN, AMBER, RED])
pct_labels(ax, bars, g["mean"])
for b, n in zip(bars, g["count"]):
    ax.text(b.get_x() + b.get_width() / 2, 0.01, f"{n:,} accounts", ha="center", color="white", fontsize=8)
ax.set_ylabel("Churn rate")
ax.set_ylim(0, 0.55)
ax.set_title("Churn rate by health band")
fig.tight_layout()
fig.savefig(FIG / "churn_by_health_band.png", dpi=160)
plt.close(fig)

# 2. model feature importance
imp = pd.read_csv(ROOT / "reports/feature_importance.csv").head(8).iloc[::-1]
fig, ax = plt.subplots(figsize=(6, 3.8))
ax.barh(imp["feature"], imp["auc_drop"], color=BLUE)
ax.set_xlabel("Drop in AUC when the feature is shuffled")
ax.set_title("Strongest churn predictors")
fig.tight_layout()
fig.savefig(FIG / "feature_importance.png", dpi=160)
plt.close(fig)

# 3. warning signals
sig = pd.read_csv(ROOT / "reports/warning_signals.csv").sort_values("lift_vs_base")
fig, ax = plt.subplots(figsize=(7, 4.4))
cols = [RED if v > 1 else GREEN for v in sig["lift_vs_base"]]
ax.barh(sig["signal"], sig["churn_rate"], color=cols)
ax.axvline(df["Churn_Flag"].mean(), color=GREY, ls="--", lw=1)
ax.text(df["Churn_Flag"].mean() + 0.005, 0.2, "base rate", color=GREY, fontsize=8)
ax.set_xlabel("Churn rate when the signal is present")
ax.set_title("Early-warning signals")
fig.tight_layout()
fig.savefig(FIG / "warning_signals.png", dpi=160)
plt.close(fig)

# 4. segment matrix
fig, ax = plt.subplots(figsize=(6, 4.2))
layout = {"Champions": (1, 1), "Under-served high value": (0, 1),
          "Engaged growers": (1, 0), "Low-touch base": (0, 0)}
s = df.groupby("segment").agg(n=("customerID", "count"), churn=("Churn_Flag", "mean"))
for name, (x, y) in layout.items():
    c = s.loc[name, "churn"]
    color = RED if c > 0.4 else (AMBER if c > 0.15 else GREEN)
    ax.add_patch(plt.Rectangle((x, y), 1, 1, color=color, alpha=0.75, ec="white", lw=3))
    ax.text(x + 0.5, y + 0.55, name, ha="center", va="center", fontweight="bold", color="white")
    ax.text(x + 0.5, y + 0.33, f"{int(s.loc[name, 'n']):,} accounts | churn {c:.0%}",
            ha="center", va="center", color="white", fontsize=9)
ax.set_xlim(0, 2); ax.set_ylim(0, 2)
ax.set_xticks([0.5, 1.5]); ax.set_xticklabels(["Low engagement", "High engagement"])
ax.set_yticks([0.5, 1.5]); ax.set_yticklabels(["Low value", "High value"])
for sp in ax.spines.values():
    sp.set_visible(False)
ax.tick_params(length=0)
ax.set_title("Value vs engagement")
fig.tight_layout()
fig.savefig(FIG / "segment_matrix.png", dpi=160)
plt.close(fig)
print("charts saved")
