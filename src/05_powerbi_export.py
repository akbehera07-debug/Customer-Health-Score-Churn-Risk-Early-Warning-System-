"""Export tables for Power BI and write the churn-prevention playbook."""
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PBI = ROOT / "powerbi/data"
PBI.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(ROOT / "data/processed/customers_scored.csv")

fact_cols = [
    "customerID", "Churn", "Churn_Flag", "is_active", "tenure", "Contract", "PaymentMethod",
    "InternetService", "MonthlyCharges", "annual_revenue", "addon_count",
    "usage_score", "engagement_score", "tenure_score", "payment_score",
    "health_score", "health_band", "churn_prob", "churn_risk",
    "value_tier", "engagement_tier", "engagement_index", "segment", "touch_model",
    "months_to_renewal", "renewal_window", "expansion_opportunity",
    "outreach_priority", "arr_at_risk",
]
df[fact_cols].to_csv(PBI / "fact_customers.csv", index=False)

pd.DataFrame({
    "health_band": ["Healthy", "At-Risk", "Critical"],
    "band_order": [1, 2, 3],
    "score_range": ["60-100", "30-59.9", "0-29.9"],
    "colour": ["#3C8D5A", "#E0A030", "#C0392B"],
}).to_csv(PBI / "dim_health_band.csv", index=False)

pd.DataFrame({
    "segment": ["Champions", "Under-served high value", "Engaged growers", "Low-touch base"],
    "touch_model": ["High-touch", "High-touch", "Tech-touch", "Tech-touch"],
    "strategy": [
        "Protect and expand: periodic check-ins, referral ask, upsell conversations",
        "Rescue: adoption push on add-ons and support, named CSM, fix payment friction",
        "Automate growth: triggered upsell emails for extra line and streaming",
        "Nurture at low cost: lifecycle emails, autopay and annual-plan nudges",
    ],
}).to_csv(PBI / "dim_segment.csv", index=False)

playbook = pd.DataFrame([
    ["Health score falls below 30 on a high-value account",
     "health_band = Critical and value_tier = High value",
     "CSM calls within 48 hours, finds the cause, agrees a recovery plan (add-on trial, billing fix, contract review)",
     "Customer Success Manager", "48 hours", "Account moves out of Critical within 60 days"],
    ["Health score falls below 30 on a low-value account",
     "health_band = Critical and value_tier = Low value",
     "Automated save sequence: usage tips, add-on trial offer, one reach-out from support if no response",
     "Lifecycle Marketing", "7 days", "Open and click rate, save rate"],
    ["Contract renewal due within 90 days and health is At-Risk or Critical",
     "renewal_window in (0-30, 31-60, 61-90 days) and health_band != Healthy",
     "Renewal outreach at 90, 60 and 30 days with value recap and early-renewal offer",
     "Renewal Manager", "Starts 90 days out", "Renewal rate on flagged accounts"],
    ["Month-to-month account with 6+ months of tenure",
     "Contract = Month-to-month and tenure >= 6 and health_band != Critical",
     "Offer annual plan with a small discount or free add-on",
     "Account Manager (high value) / Lifecycle Marketing (low value)", "Within 30 days of trigger",
     "Share moved to 1-year or 2-year contracts"],
    ["Internet customer in first 12 months with no add-ons",
     "tenure <= 12 and InternetService != No and addon_count = 0",
     "Offer free trial of tech support or online security; follow up at day 30",
     "Onboarding Specialist", "Within 14 days", "Add-on attach rate at day 90"],
    ["Customer pays by electronic check",
     "PaymentMethod = Electronic check",
     "Autopay switch campaign with a one-time bill credit",
     "Billing Operations", "Next billing cycle", "Share of accounts on autopay"],
    ["Fiber optic customer without tech support and high monthly charge",
     "InternetService = Fiber optic and TechSupport = No and MonthlyCharges > 80",
     "Proactive check-in call and tech-support bundle offer",
     "Support Lead", "Within 30 days", "Churn rate of fiber accounts"],
    ["Healthy champion account",
     "segment = Champions and health_band = Healthy",
     "Expansion conversation, referral request, periodic business review",
     "Customer Success Manager", "Quarterly", "Expansion revenue, referrals"],
    ["Engaged low-value account with a free upsell slot",
     "segment = Engaged growers and expansion_opportunity != None",
     "Triggered email for extra line or streaming add-on",
     "Lifecycle Marketing", "Monthly", "Upsell conversion rate"],
    ["Senior citizen account with high churn risk",
     "SeniorCitizen = 1 and churn_risk = High",
     "Assisted support: phone-first contact, simpler billing explanation, tech-support offer",
     "Support Lead", "Within 14 days", "Churn rate of senior accounts"],
], columns=["trigger", "data_rule", "action", "owner", "timing", "success_measure"])
playbook.insert(0, "id", [f"P{i:02d}" for i in range(1, len(playbook) + 1)])
playbook.to_csv(PBI / "playbook.csv", index=False)

for name in ["warning_signals", "feature_importance", "segment_summary"]:
    pd.read_csv(ROOT / f"reports/{name}.csv").to_csv(PBI / f"{name}.csv", index=False)

# markdown version of the playbook
lines = ["# Churn-prevention playbook", "",
         "Trigger, action and owner for each early-warning signal. Data rules refer to columns in "
         "`powerbi/data/fact_customers.csv`, so each trigger can be filtered in Power BI.", "",
         "| ID | Trigger | Data rule | Action | Owner | Timing | Success measure |",
         "|---|---|---|---|---|---|---|"]
for r in playbook.itertuples(index=False):
    lines.append(f"| {r.id} | {r.trigger} | `{r.data_rule}` | {r.action} | {r.owner} | {r.timing} | {r.success_measure} |")
(ROOT / "docs/churn_prevention_playbook.md").write_text("\n".join(lines) + "\n")
print("exported:", sorted(p.name for p in PBI.iterdir()))
