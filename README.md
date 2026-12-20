# Customer Health Score & Churn-Risk Early-Warning System

Customer success analytics on the Telco customer churn dataset (7,043 accounts). The project scores account health, predicts churn, segments the base by value and engagement, and turns the findings into a dashboard, an onboarding plan and a churn-prevention playbook.

**Tools:** Python (pandas, scikit-learn, matplotlib), Power BI, DAX

## Key results

- 26.5% of the base churned. Churn by health band: Healthy 9%, At-Risk 23%, Critical 45%.
- The churn model (gradient boosting) reaches 0.85 ROC-AUC on held-out data. At the chosen threshold it catches 70% of churners with 57% precision.
- Strongest early-warning signals: contract type, tenure, internet service type, online security, tech support and payment method.
- Internet customers with no add-ons churn at 57%. Accounts in their first 12 months churn at 47%. Two-year contracts churn at 3%.
- The "Under-served high value" segment (high spend, low engagement) is 15% of accounts and churns at 55%.
- Of 5,174 active accounts, about half of annual revenue (2.0M of 3.8M) sits in At-Risk or Critical accounts. Month-to-month accounts are 43% of active accounts and are open to leave every month.

## Project structure

```
data/
  raw/                  original dataset
  processed/            scored customer files
src/
  01_health_score.py    weighted health score and bands
  02_churn_model.py     model comparison, signals, churn probability
  03_segmentation.py    segments, touch model, renewal window, upsell flags
  04_charts.py          README charts
  05_powerbi_export.py  Power BI tables and playbook
docs/
  health_score_method.md
  onboarding_30_60_90.md
  churn_prevention_playbook.md
  powerbi_dashboard_guide.md
powerbi/
  data/                 tables loaded into Power BI
  dax_measures.dax
reports/                model results and figures
models/                 saved model
```

## How to run

```bash
pip install -r requirements.txt
bash run_all.sh
```

Run order matters: each script reads the output of the one before it.

## Method

**Health score (0-100).** Weighted average of usage (20%), engagement (25%), tenure (25%) and payment (30%). Bands: Healthy 60+, At-Risk 30-59.9, Critical below 30. The score is built from business logic and checked against churn afterwards, not fitted to it. Details in [docs/health_score_method.md](docs/health_score_method.md).

![Churn by health band](reports/figures/churn_by_health_band.png)

**Churn model.** Logistic regression, random forest and gradient boosting compared with 5-fold cross-validation on an 80% training split. Gradient boosting scored best.

| Model | CV AUC | Test AUC | Test PR-AUC |
|---|---|---|---|
| Gradient Boosting | 0.849 | 0.845 | 0.658 |
| Random Forest | 0.845 | 0.840 | 0.641 |
| Logistic Regression | 0.845 | 0.839 | 0.630 |

Churn probabilities for every account are out-of-fold, so no account is scored by a model that saw it. Signal strength comes from permutation importance on the held-out set.

![Feature importance](reports/figures/feature_importance.png)
![Warning signals](reports/figures/warning_signals.png)

**Segmentation.** Value is monthly charge (70 or more is high). Engagement is the average of the usage and add-on scores (0.5 or more is high).

| Segment | Touch model | Accounts | Churn |
|---|---|---|---|
| Champions | High-touch | 2,514 | 27% |
| Under-served high value | High-touch | 1,077 | 55% |
| Engaged growers | Tech-touch | 595 | 9% |
| Low-touch base | Tech-touch | 2,857 | 19% |

![Segments](reports/figures/segment_matrix.png)

Upsell flags (move to annual, support bundle, extra line, streaming) are only set for active accounts that are not Critical.

## Deliverables

- Dashboard: build steps in [docs/powerbi_dashboard_guide.md](docs/powerbi_dashboard_guide.md), measures in [powerbi/dax_measures.dax](powerbi/dax_measures.dax)
- Onboarding plan: [docs/onboarding_30_60_90.md](docs/onboarding_30_60_90.md)
- Playbook (trigger, action, owner): [docs/churn_prevention_playbook.md](docs/churn_prevention_playbook.md)

## Assumptions and limits

- No real usage logs exist in this dataset. Usage and engagement are proxied by service and add-on adoption.
- Renewal timing is derived from tenure and contract length, assuming contracts renew on their anniversary. Month-to-month accounts are shown as "Rolling monthly".
- Churn is a single snapshot, so the findings show association, not cause.
- Playbook targets and onboarding targets are starting points, not validated benchmarks.
- The dataset does not state a currency, so revenue figures are in the dataset's own units.

## Dataset

IBM sample dataset "Telco Customer Churn" (`WA_Fn-UseC_-Telco-Customer-Churn.csv`).
