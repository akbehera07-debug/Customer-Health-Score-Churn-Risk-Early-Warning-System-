# Renewal-risk dashboard

Power BI file: `powerbi/renewal_risk_dashboard.pbix`. Tables come from `powerbi/data/`, measures from `powerbi/dax_measures.dax`.

## Data model

`fact_customers` has one row per account. Two lookup tables join to it on a single key each (many to one):

- `dim_health_band` on `health_band` (sort order and colour)
- `dim_segment` on `segment` (touch model and strategy text)

`playbook`, `warning_signals` and `feature_importance` stand alone and feed the last two pages.

## Pages

**Overview.** Active accounts, average health score, active annual revenue, revenue at risk and its share. A donut of active accounts by health band and a column chart of churn rate by band. Slicers for contract, internet service and segment.

**Renewal risk.** Renewals due in 90 days, how many of those are At-Risk or Critical, the revenue renewing, and the P1 account count. A stacked column of accounts by renewal window, split by health band. A table of P1 and P2 accounts sorted by annual revenue, with segment, health score, churn risk, renewal window and expansion opportunity. Month-to-month accounts renew every month, so they sit in the "Rolling monthly" window.

**Segments.** Scatter of engagement index against monthly charge, coloured by segment and sized by annual revenue. A table of accounts, churn rate, average health and revenue per segment. Expansion opportunities by type.

**Early-warning signals.** Churn rate when each signal is present, against the 26.5% base rate. Top model features by permutation importance.

**Playbook.** The trigger, action, owner and timing table from `playbook.csv`.

## Conventions

- Pages 1 to 3 filter to active accounts (`is_active` = 1). The churn-rate visuals use all accounts, since churn needs the accounts that left.
- Colours: blue `#2F5D8A`, green `#3C8D5A`, amber `#E0A030`, red `#C0392B`, grey `#8A8A8A`.
