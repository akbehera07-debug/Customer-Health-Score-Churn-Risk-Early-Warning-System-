"""Churn prediction model and early-warning signals."""
import json
import joblib
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, classification_report,
                             roc_auc_score)
from sklearn.model_selection import (StratifiedKFold, cross_val_predict,
                                     cross_val_score, train_test_split)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "data/processed/customers_health.csv"
SEED = 42

df = pd.read_csv(IN)
y = df["Churn_Flag"]

num_cols = ["tenure", "MonthlyCharges", "SeniorCitizen"]
cat_cols = ["gender", "Partner", "Dependents", "PhoneService", "MultipleLines",
            "InternetService", "OnlineSecurity", "OnlineBackup", "DeviceProtection",
            "TechSupport", "StreamingTV", "StreamingMovies", "Contract",
            "PaperlessBilling", "PaymentMethod"]
X = df[num_cols + cat_cols]


def build(model):
    pre = ColumnTransformer([
        ("num", StandardScaler(), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
    ])
    return Pipeline([("pre", pre), ("model", model)])


models = {
    "Logistic Regression": build(LogisticRegression(max_iter=1000, C=0.5)),
    "Random Forest": build(RandomForestClassifier(n_estimators=300, min_samples_leaf=10,
                                                  random_state=SEED, n_jobs=-1)),
    "Gradient Boosting": build(GradientBoostingClassifier(n_estimators=150, max_depth=3,
                                                          learning_rate=0.05, random_state=SEED)),
}

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
cv = StratifiedKFold(5, shuffle=True, random_state=SEED)

rows = []
for name, pipe in models.items():
    cv_auc = cross_val_score(pipe, X_tr, y_tr, cv=cv, scoring="roc_auc").mean()
    pipe.fit(X_tr, y_tr)
    p = pipe.predict_proba(X_te)[:, 1]
    rows.append({"model": name, "cv_auc": round(cv_auc, 4),
                 "test_auc": round(roc_auc_score(y_te, p), 4),
                 "test_pr_auc": round(average_precision_score(y_te, p), 4)})
results = pd.DataFrame(rows).sort_values("cv_auc", ascending=False)
print(results.to_string(index=False))
results.to_csv(ROOT / "reports/model_comparison.csv", index=False)

best_name = results.iloc[0]["model"]
best = models[best_name]
print("\nSelected:", best_name)

# threshold chosen to catch ~70% of churners on the test set
p_te = best.predict_proba(X_te)[:, 1]
thr = float(np.quantile(p_te[y_te == 1], 0.30))
pred = (p_te >= thr).astype(int)
print(f"threshold {thr:.3f}")
print(classification_report(y_te, pred, target_names=["Stayed", "Churned"], digits=3))

# out-of-fold probabilities for every account (no account scored by a model that saw it)
df["churn_prob"] = cross_val_predict(best, X, y, cv=cv, method="predict_proba")[:, 1].round(4)

# final model on all data
best.fit(X, y)
joblib.dump(best, ROOT / "models/churn_model.joblib")

# early-warning signals: permutation importance on the held-out set
best.fit(X_tr, y_tr)
imp = permutation_importance(best, X_te, y_te, scoring="roc_auc", n_repeats=15,
                             random_state=SEED, n_jobs=-1)
signals = (pd.DataFrame({"feature": X.columns, "auc_drop": imp.importances_mean.round(4),
                         "std": imp.importances_std.round(4)})
           .sort_values("auc_drop", ascending=False))
signals.to_csv(ROOT / "reports/feature_importance.csv", index=False)
print("\nTop signals\n", signals.head(8).to_string(index=False))

# readable warning flags: churn rate when the flag is present vs the base rate
base = y.mean()
flags = {
    "Month-to-month contract": df["Contract"] == "Month-to-month",
    "Tenure 12 months or less": df["tenure"] <= 12,
    "Pays by electronic check": df["PaymentMethod"] == "Electronic check",
    "Fiber optic internet": df["InternetService"] == "Fiber optic",
    "No tech support (internet user)": (df["TechSupport"] == "No"),
    "No online security (internet user)": (df["OnlineSecurity"] == "No"),
    "Zero add-ons (internet user)": (df["InternetService"] != "No") & (df["addon_count"] == 0),
    "Monthly charge above 80": df["MonthlyCharges"] > 80,
    "Paperless billing": df["PaperlessBilling"] == "Yes",
    "Senior citizen": df["SeniorCitizen"] == 1,
    "Two-year contract": df["Contract"] == "Two year",
    "Tenure above 48 months": df["tenure"] > 48,
}
out = []
for k, m in flags.items():
    out.append({"signal": k, "accounts": int(m.sum()),
                "churn_rate": round(y[m].mean(), 3),
                "lift_vs_base": round(y[m].mean() / base, 2)})
sig = pd.DataFrame(out).sort_values("lift_vs_base", ascending=False)
sig.to_csv(ROOT / "reports/warning_signals.csv", index=False)
print(f"\nBase churn {base:.3f}\n", sig.to_string(index=False))

# does the hand-built health score agree with actual churn?
print("\nHealth score alone, AUC:", round(roc_auc_score(y, 100 - df["health_score"]), 3))

df[["customerID", "churn_prob"]].to_csv(ROOT / "data/processed/churn_predictions.csv", index=False)
json.dump({"selected_model": best_name, "threshold": round(thr, 4),
           "health_score_auc": round(roc_auc_score(y, 100 - df["health_score"]), 3)},
          open(ROOT / "reports/model_summary.json", "w"), indent=2)
