# Churn-prevention playbook

Trigger, action and owner for each early-warning signal. Data rules refer to columns in `powerbi/data/fact_customers.csv`, so each trigger can be filtered in Power BI.

| ID | Trigger | Data rule | Action | Owner | Timing | Success measure |
|---|---|---|---|---|---|---|
| P01 | Health score falls below 30 on a high-value account | `health_band = Critical and value_tier = High value` | CSM calls within 48 hours, finds the cause, agrees a recovery plan (add-on trial, billing fix, contract review) | Customer Success Manager | 48 hours | Account moves out of Critical within 60 days |
| P02 | Health score falls below 30 on a low-value account | `health_band = Critical and value_tier = Low value` | Automated save sequence: usage tips, add-on trial offer, one reach-out from support if no response | Lifecycle Marketing | 7 days | Open and click rate, save rate |
| P03 | Contract renewal due within 90 days and health is At-Risk or Critical | `renewal_window in (0-30, 31-60, 61-90 days) and health_band != Healthy` | Renewal outreach at 90, 60 and 30 days with value recap and early-renewal offer | Renewal Manager | Starts 90 days out | Renewal rate on flagged accounts |
| P04 | Month-to-month account with 6+ months of tenure | `Contract = Month-to-month and tenure >= 6 and health_band != Critical` | Offer annual plan with a small discount or free add-on | Account Manager (high value) / Lifecycle Marketing (low value) | Within 30 days of trigger | Share moved to 1-year or 2-year contracts |
| P05 | Internet customer in first 12 months with no add-ons | `tenure <= 12 and InternetService != No and addon_count = 0` | Offer free trial of tech support or online security; follow up at day 30 | Onboarding Specialist | Within 14 days | Add-on attach rate at day 90 |
| P06 | Customer pays by electronic check | `PaymentMethod = Electronic check` | Autopay switch campaign with a one-time bill credit | Billing Operations | Next billing cycle | Share of accounts on autopay |
| P07 | Fiber optic customer without tech support and high monthly charge | `InternetService = Fiber optic and TechSupport = No and MonthlyCharges > 80` | Proactive check-in call and tech-support bundle offer | Support Lead | Within 30 days | Churn rate of fiber accounts |
| P08 | Healthy champion account | `segment = Champions and health_band = Healthy` | Expansion conversation, referral request, periodic business review | Customer Success Manager | Quarterly | Expansion revenue, referrals |
| P09 | Engaged low-value account with a free upsell slot | `segment = Engaged growers and expansion_opportunity != None` | Triggered email for extra line or streaming add-on | Lifecycle Marketing | Monthly | Upsell conversion rate |
| P10 | Senior citizen account with high churn risk | `SeniorCitizen = 1 and churn_risk = High` | Assisted support: phone-first contact, simpler billing explanation, tech-support offer | Support Lead | Within 14 days | Churn rate of senior accounts |
