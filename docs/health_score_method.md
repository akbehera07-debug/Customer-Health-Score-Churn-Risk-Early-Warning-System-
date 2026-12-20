# Health score method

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

The cut-offs were set after looking at band sizes, so that each band is a workable caseload for a CS team (29%, 38% and 34% of accounts).

## Check against churn

The weights were set from business reasoning before looking at churn results. Churn was then used to check the score.

| Band | Accounts | Churn rate |
|---|---|---|
| Healthy | 2,018 | 9.1% |
| At-Risk | 2,656 | 23.0% |
| Critical | 2,369 | 45.3% |

On its own the score gives an AUC of 0.73 against churn. The churn model in `src/02_churn_model.py` reaches about 0.85 because it picks up interactions that a fixed-weight score cannot.

## Limits

- The dataset has no product usage logs, logins or support tickets. Usage and engagement are proxied by service and add-on adoption.
- Contract and payment method carry 30% of the weight and are well-known churn drivers, so the band-versus-churn table is a sanity check, not an independent test.
- The cut-offs were tuned on this same data.
- Churn is a single snapshot, so the score shows association only.
