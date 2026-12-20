# Health Score Method

Each account gets a score from 0 to 100. It is a weighted average of four pillars, each scaled 0 to 1.

| Pillar | Weight | What it measures | Fields used |
|---|---|---|---|
| Usage | 20% | Share of core services in use (phone, multiple lines, internet, streaming TV, streaming movies) | PhoneService, MultipleLines, InternetService, StreamingTV, StreamingMovies |
| Engagement | 25% | Share of support and protection add-ons taken (security, backup, device protection, tech support) | OnlineSecurity, OnlineBackup, DeviceProtection, TechSupport |
| Tenure | 25% | Months with the company, capped at 60 | tenure |
| Payment | 30% | Contract commitment (60%) and payment method friction (40%) | Contract, PaymentMethod |

Payment scoring:
- Contract: month-to-month 0, one year 0.6, two year 1.0
- Payment method: bank transfer or credit card (auto) 1.0, mailed check 0.5, electronic check 0

## Bands

| Band | Score | Meaning |
|---|---|---|
| Healthy | 60 and above | Stable, monitor |
| At-Risk | 30 to 59.9 | Needs a nudge |
| Critical | below 30 | Needs direct action |

Cut-offs were picked so each band is a workable size for a CS team (about 29%, 38% and 34% of the base).

## Check against actual churn

The score was built from business logic, not fitted to the churn column. Churn is used only to check it.

| Band | Accounts | Churn rate |
|---|---|---|
| Healthy | 2,018 | 9.1% |
| At-Risk | 2,656 | 23.0% |
| Critical | 2,369 | 45.3% |

Used alone, the score gives an AUC of 0.73 against churn. The churn model in `src/02_churn_model.py` reaches about 0.85 because it learns interactions the simple score does not.

## Limits

- The dataset has no real product usage logs, logins or support tickets. Usage and engagement are proxied by service and add-on adoption.
- Weights are judgement calls. In a live setting they should be re-tuned against retention outcomes.
- Churn here is a single snapshot, so the score shows association, not cause.
