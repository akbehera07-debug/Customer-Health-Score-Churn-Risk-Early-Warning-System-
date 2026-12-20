# Customer health score and churn-risk early-warning system

Analysis of the Telco customer churn dataset (7,043 accounts). It scores each account's health, predicts churn, splits the base by value and engagement, and ends with a renewal-risk dashboard, a 30/60/90-day onboarding plan and a churn-prevention playbook.

Tools: Python (pandas, scikit-learn, matplotlib), Power BI, DAX

## Key results

- 26.5% of accounts churned. By health band: Healthy 9%, At-Risk 23%, Critical 45%.
- Gradient boosting reaches 0.85 ROC-AUC on a held-out 20%. At the chosen threshold it catches 70% of churners with 57% precision.
- The model leans most on contract type, tenure, internet service, online security, monthly charge, tech support and payment method.
- Internet customers with no add-ons churn at 57%, accounts in their first 12 months at 47%, and two-year contracts at 3%.
- "Under-served high value" accounts (high spend, low engagement) are 15% of the base and churn at 55%.
- Of 5,174 active accounts, 2.0M of 3.8M annual revenue (52%) sits in At-Risk or Critical accounts. 43% of active accounts are month-to-month and can leave in any month.

## Repository layout

```
data/
  raw/                  original dataset
  processed/            scored customer files
src/
  01_health_score.py    weighted health score and bands
  02_churn_model.py     model comparison, signals, churn probability
  03_segmentation.py    segments, touch model, renewal window, upsell flags
  04_charts.py          charts used below
  05_powerbi_export.py  Power BI tables and playbook
docs/
  health_score_method.md
  dashboard_design.md
  onboarding_30_60_90.md
  churn_prevention_playbook.md
powerbi/
  data/                 tables loaded into Power BI
  dax_measures.dax
reports/                model results and figures
models/                 saved model (scikit-learn 1.9.1)
```

## Run it

```bash
pip install -r requirements.txt
bash run_all.sh
```

Each script reads the output of the one before it, so run them in order.

## Method

### Health score

A 0-100 score: usage 20%, engagement 25%, tenure 25%, payment 30%. Bands are Healthy (60+), At-Risk (30-59.9) and Critical (below 30). Weights were set from business reasoning and churn was used afterwards as a check. Details are in [docs/health_score_method.md](docs/health_score_method.md).

![Churn by health band](reports/figures/churn_by_health_band.png)

### Churn model

Three models were compared with 5-fold cross-validation on an 80% training split. Gradient boosting scored highest, though all three are within 0.01 AUC of each other.

| Model | CV AUC | Test AUC | Test PR-AUC |
|---|---|---|---|
| Gradient Boosting | 0.849 | 0.845 | 0.658 |
| Random Forest | 0.845 | 0.840 | 0.641 |
| Logistic Regression | 0.845 | 0.839 | 0.630 |

Churn probabilities for all accounts are out-of-fold, so no account is scored by a model that saw it. Feature importance is permutation importance on the held-out set.

![Feature importance](reports/figures/feature_importance.png)
![Warning signals](reports/figures/warning_signals.png)

### Segments

Value is monthly charge (70 or more is high). Engagement is the average of the usage and add-on scores (0.5 or more is high).

| Segment | Touch model | Accounts | Churn |
|---|---|---|---|
| Champions | High-touch | 2,514 | 27% |
| Under-served high value | High-touch | 1,077 | 55% |
| Engaged growers | Tech-touch | 595 | 9% |
| Low-touch base | Tech-touch | 2,857 | 19% |

![Segments](reports/figures/segment_matrix.png)

Upsell flags (move to annual, support bundle, extra line, streaming) are set only for active accounts that are not Critical.

## Other documents

- Dashboard layout and data model: [docs/dashboard_design.md](docs/dashboard_design.md). DAX measures: [powerbi/dax_measures.dax](powerbi/dax_measures.dax)
- Onboarding plan: [docs/onboarding_30_60_90.md](docs/onboarding_30_60_90.md)
- Playbook (trigger, action, owner): [docs/churn_prevention_playbook.md](docs/churn_prevention_playbook.md)

## Assumptions and limits

- The dataset has no usage logs. Usage and engagement are proxied by service and add-on adoption.
- Contract and payment method carry 30% of the score and are well-known churn drivers, so the band-versus-churn check is a sanity check and not an independent test. The band cut-offs were tuned on this data.
- Renewal timing is derived from tenure and contract length, assuming contracts renew on their anniversary. Month-to-month accounts appear as "Rolling monthly".
- Churn is one snapshot, so results show association only.
- Playbook and onboarding targets are starting points and have not been validated.
- The dataset gives no currency, so revenue is in its own units.

## Data

IBM sample dataset "Telco Customer Churn" (`WA_Fn-UseC_-Telco-Customer-Churn.csv`), also on [Kaggle](https://www.kaggle.com/datasets/blastchar/telco-customer-churn).

## License

MIT
