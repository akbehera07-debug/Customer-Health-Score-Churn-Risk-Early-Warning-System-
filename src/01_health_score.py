"""Build the weighted customer health score and classify accounts."""
import pandas as pd
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv"
OUT = ROOT / "data/processed/customers_health.csv"

# pillar weights (sum to 100)
WEIGHTS = {"usage": 20, "engagement": 25, "tenure": 25, "payment": 30}

# band cut-offs on the 0-100 score
HEALTHY_MIN = 60
AT_RISK_MIN = 30


def load():
    df = pd.read_csv(RAW)
    # blank TotalCharges belong to brand-new accounts (tenure 0)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)
    df["Churn_Flag"] = (df["Churn"] == "Yes").astype(int)
    return df


def yes(s):
    return (s == "Yes").astype(int)


def add_scores(df):
    # usage: how many core services the account actually consumes (0-1)
    usage_items = pd.concat(
        [
            yes(df["PhoneService"]),
            yes(df["MultipleLines"]),
            (df["InternetService"] != "No").astype(int),
            yes(df["StreamingTV"]),
            yes(df["StreamingMovies"]),
        ],
        axis=1,
    )
    df["usage_score"] = usage_items.mean(axis=1)

    # engagement: attach rate of support / protection add-ons (0-1)
    addons = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport"]
    df["addon_count"] = sum(yes(df[c]) for c in addons)
    df["engagement_score"] = df["addon_count"] / len(addons)

    # tenure: relationship length, capped at 5 years (0-1)
    df["tenure_score"] = (df["tenure"].clip(upper=60) / 60).round(4)

    # payment: contract commitment (60%) + payment method friction (40%)
    contract = df["Contract"].map({"Month-to-month": 0.0, "One year": 0.6, "Two year": 1.0})
    method = df["PaymentMethod"].map(
        {
            "Bank transfer (automatic)": 1.0,
            "Credit card (automatic)": 1.0,
            "Mailed check": 0.5,
            "Electronic check": 0.0,
        }
    )
    df["payment_score"] = 0.6 * contract + 0.4 * method

    total_w = sum(WEIGHTS.values())
    df["health_score"] = (
        WEIGHTS["usage"] * df["usage_score"]
        + WEIGHTS["engagement"] * df["engagement_score"]
        + WEIGHTS["tenure"] * df["tenure_score"]
        + WEIGHTS["payment"] * df["payment_score"]
    ) / total_w * 100
    df["health_score"] = df["health_score"].round(1)

    df["health_band"] = np.select(
        [df["health_score"] >= HEALTHY_MIN, df["health_score"] >= AT_RISK_MIN],
        ["Healthy", "At-Risk"],
        default="Critical",
    )
    return df


if __name__ == "__main__":
    df = add_scores(load())
    df.to_csv(OUT, index=False)
    print(df["health_score"].describe().round(1))
    print(df.groupby("health_band")["Churn_Flag"].agg(["count", "mean"]).round(3))
