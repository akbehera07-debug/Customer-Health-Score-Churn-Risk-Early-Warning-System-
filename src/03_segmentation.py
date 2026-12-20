"""Segment accounts by value and engagement, add renewal and upsell fields."""
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data/processed"

VALUE_CUTOFF = 70       # monthly charge, roughly the base median
ENGAGEMENT_CUTOFF = 0.5  # average of usage and engagement scores

df = pd.read_csv(PROC / "customers_health.csv").merge(
    pd.read_csv(PROC / "churn_predictions.csv"), on="customerID")

df["annual_revenue"] = (df["MonthlyCharges"] * 12).round(2)
df["engagement_index"] = ((df["usage_score"] + df["engagement_score"]) / 2).round(3)
df["value_tier"] = np.where(df["MonthlyCharges"] >= VALUE_CUTOFF, "High value", "Low value")
df["engagement_tier"] = np.where(df["engagement_index"] >= ENGAGEMENT_CUTOFF,
                                 "High engagement", "Low engagement")

seg = {
    ("High value", "High engagement"): ("Champions", "High-touch"),
    ("High value", "Low engagement"): ("Under-served high value", "High-touch"),
    ("Low value", "High engagement"): ("Engaged growers", "Tech-touch"),
    ("Low value", "Low engagement"): ("Low-touch base", "Tech-touch"),
}
keys = list(zip(df["value_tier"], df["engagement_tier"]))
df["segment"] = [seg[k][0] for k in keys]
df["touch_model"] = [seg[k][1] for k in keys]

# churn risk tier from model probability
df["churn_risk"] = pd.cut(df["churn_prob"], [-0.01, 0.25, 0.5, 1.0],
                          labels=["Low", "Medium", "High"]).astype(str)

# renewal timing (derived from tenure, assumes contracts renew on the anniversary)
term = df["Contract"].map({"One year": 12, "Two year": 24})
df["months_to_renewal"] = np.where(term.notna(), term - (df["tenure"] % term), 0).astype(int)
df["renewal_window"] = np.select(
    [df["Contract"] == "Month-to-month",
     df["months_to_renewal"] <= 1,
     df["months_to_renewal"] <= 2,
     df["months_to_renewal"] <= 3],
    ["Rolling monthly", "0-30 days", "31-60 days", "61-90 days"],
    default="90+ days")

# upsell and expansion flags (not offered to critical accounts: fix health first)
active = df["Churn_Flag"] == 0
ok = active & (df["health_band"] != "Critical")
internet = df["InternetService"] != "No"
df["flag_support_bundle"] = ok & internet & (df["addon_count"] <= 1)
df["flag_term_upgrade"] = ok & (df["Contract"] == "Month-to-month") & (df["tenure"] >= 6)
df["flag_extra_line"] = (ok & (df["PhoneService"] == "Yes") & (df["MultipleLines"] == "No")
                         & ((df["Partner"] == "Yes") | (df["Dependents"] == "Yes")))
df["flag_streaming"] = (ok & internet & (df["StreamingTV"] != "Yes")
                        & (df["StreamingMovies"] != "Yes") & (df["health_band"] == "Healthy"))

df["expansion_opportunity"] = np.select(
    [df["flag_term_upgrade"], df["flag_support_bundle"], df["flag_extra_line"], df["flag_streaming"]],
    ["Move to annual contract", "Support and security bundle", "Add a line", "Streaming add-on"],
    default="None")

# who gets contacted first
hv = df["value_tier"] == "High value"
df["outreach_priority"] = np.select(
    [~active,
     hv & df["health_band"].isin(["Critical", "At-Risk"]),
     ~hv & (df["health_band"] == "Critical"),
     df["health_band"] == "At-Risk"],
    ["Already churned", "P1", "P2", "P3"],
    default="Monitor")

df["is_active"] = active.astype(int)
df["arr_at_risk"] = np.where(active & df["health_band"].isin(["Critical", "At-Risk"]),
                             df["annual_revenue"], 0)

df.to_csv(PROC / "customers_scored.csv", index=False)

summary = (df.groupby(["segment", "touch_model"])
           .agg(accounts=("customerID", "count"),
                avg_monthly_charge=("MonthlyCharges", "mean"),
                avg_health=("health_score", "mean"),
                churn_rate=("Churn_Flag", "mean"),
                annual_revenue=("annual_revenue", "sum"))
           .round(2).reset_index())
summary["share_of_base"] = (summary["accounts"] / len(df)).round(3)
summary.to_csv(ROOT / "reports/segment_summary.csv", index=False)
print(summary.to_string(index=False))

print("\nBand x churn\n", df.groupby("health_band")["Churn_Flag"].agg(["count", "mean"]).round(3))
a = df[active]
print("\nActive accounts:", len(a), "| ARR at risk:", round(a["arr_at_risk"].sum()))
print(a["outreach_priority"].value_counts())
print(a["expansion_opportunity"].value_counts())
print(a["renewal_window"].value_counts())
