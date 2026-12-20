# Power BI Renewal-Risk Dashboard: Build Guide

Takes about 30 minutes in Power BI Desktop. Save the file as `powerbi/renewal_risk_dashboard.pbix`.

## 1. Load data

Get Data > Text/CSV. Load these from `powerbi/data/`:

- `fact_customers.csv`
- `dim_health_band.csv`
- `dim_segment.csv`
- `playbook.csv`
- `warning_signals.csv`
- `segment_summary.csv` (optional)

Check data types: scores and charges as decimal, `is_active` and `Churn_Flag` as whole number, text for the rest.

## 2. Model

Relationships (many to one, single direction):

- `fact_customers[health_band]` to `dim_health_band[health_band]`
- `fact_customers[segment]` to `dim_segment[segment]`

Sort `health_band` by `band_order`. Sort `renewal_window` with a small helper column or a manual order: 0-30 days, 31-60 days, 61-90 days, 90+ days, Rolling monthly.

Create a table called `Measures` and paste in the measures from `powerbi/dax_measures.dax`.

## 3. Pages

**Page 1: Overview**
- Cards: Active Accounts, Avg Health Score, Active ARR, ARR at Risk, ARR at Risk %
- Donut: active accounts by health band (use colours from `dim_health_band[colour]`)
- Column chart: churn rate by health band
- Slicers: Contract, InternetService, segment

**Page 2: Renewal Risk** (main page)
- Cards: Renewals Due 90d, Renewals Due 90d At-Risk, Renewal ARR Due 90d, P1 Accounts
- Stacked column: renewal_window (axis) by health_band (legend), count of accounts, filtered to active accounts
- Table: customerID, segment, health_score, churn_risk, renewal_window, annual_revenue, expansion_opportunity. Filter `outreach_priority` to P1 and P2, sort by annual_revenue descending
- Note on the page: month-to-month accounts renew every month, so they sit in "Rolling monthly"

**Page 3: Segments**
- Scatter: x = engagement_index, y = MonthlyCharges, legend = segment, size = annual_revenue
- Table or matrix: segment, touch_model, accounts, churn rate, avg health, annual revenue
- Bar: expansion_opportunity count (exclude "None")
- Text box with `dim_segment[strategy]`

**Page 4: Early-Warning Signals**
- Bar: `warning_signals[churn_rate]` by signal, with base churn rate as a constant line
- Bar: `feature_importance[auc_drop]` by feature (top 8)

**Page 5: Playbook**
- Table from `playbook.csv`: id, trigger, action, owner, timing

## 4. Formatting

- Theme colours: blue `#2F5D8A`, green `#3C8D5A`, amber `#E0A030`, red `#C0392B`, grey `#8A8A8A`
- Page filter on Pages 1-3: `is_active` = 1 (except the churn-rate visual, which needs all accounts)
- Titles in plain words, no extra decoration

## 5. Finish

- Take a screenshot of each page and save as `reports/figures/dashboard_overview.png` and `dashboard_renewal_risk.png`
- Save the `.pbix` into `powerbi/`
- Add the two screenshots to the README under "Dashboard"
