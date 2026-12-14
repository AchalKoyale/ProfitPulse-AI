"""Stage 5B: Defensible Customer Churn Risk Machine-Learning Engine.

Methodology (Leakage-Free Temporal Split):
- Verifies that the dataset covers >= 150 days and has >= 50 active customers in an
  observation window before a 90-day outcome horizon.
- Observation window: transactions up to (max_date - 90 days).
- Churn target (y = 1): customer made 0 purchases in the final 90-day outcome window.
- Features extracted strictly from the observation window:
  order_count, total_spend, avg_order_value, avg_discount_pct, return_rate,
  distinct_categories, tenure_days, days_since_last_order_at_cutoff, region, segment.
- Trains Logistic Regression & Random Forest classifiers with stratified train/test split,
  selects the higher ROC-AUC model, reports full evaluation metrics (Accuracy, Precision,
  Recall, F1, ROC-AUC, Confusion Matrix), scores active customers into High/Medium/Low risk,
  and explicitly states model assumptions and limitations.
"""

from typing import Any, Dict, List
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def compute_churn_risk_model(df: pd.DataFrame) -> Dict[str, Any]:
    """Train, evaluate, and score customer churn risk when data supports a defensible definition."""
    if df.empty:
        return {"available": False, "reason": "No data available for churn modeling."}

    work = df[df["order_status"].str.lower() != "cancelled"].copy()
    work["order_dt"] = pd.to_datetime(work["order_date"])

    min_dt = work["order_dt"].min()
    max_dt = work["order_dt"].max()
    total_span_days = int((max_dt - min_dt).days)

    if total_span_days < 150:
        return {
            "available": False,
            "reason": (
                f"Dataset spans only {total_span_days} days. A defensible churn model requires at least "
                "150 days of history (60+ days observation window plus a 90-day churn outcome horizon) "
                "to avoid arbitrary or leaked labels."
            ),
            "limitations": [
                "Insufficient temporal span for out-of-time churn labeling.",
            ],
        }

    # Define temporal cutoff: 90 days before dataset end
    outcome_window_days = 90
    cutoff_dt = max_dt - pd.Timedelta(days=outcome_window_days)

    obs_df = work[work["order_dt"] <= cutoff_dt].copy()
    fut_df = work[work["order_dt"] > cutoff_dt].copy()

    if obs_df["customer_id"].nunique() < 50:
        return {
            "available": False,
            "reason": (
                f"Only {obs_df['customer_id'].nunique()} customers existed prior to the 90-day cutoff "
                f"({cutoff_dt.strftime('%Y-%m-%d')}). At least 50 cohort customers are required to train "
                "and validate a statistical churn classifier."
            ),
            "limitations": ["Insufficient cohort sample size in observation window."],
        }

    active_in_future = set(fut_df["customer_id"].unique())

    # Extract leakage-free features strictly from obs_df
    obs_agg = obs_df.groupby("customer_id", as_index=False).agg(
        obs_orders=("order_id", "nunique"),
        obs_spend=("net_revenue", "sum"),
        obs_avg_discount=("discount_pct", "mean"),
        obs_max_discount=("discount_pct", "max"),
        obs_returns=("order_status", lambda s: int((s.str.lower() == "returned").sum())),
        obs_categories=("category", "nunique"),
        obs_first=("order_dt", "min"),
        obs_last=("order_dt", "max"),
        region=("region", "last"),
        customer_segment=("customer_segment", "last"),
    )
    obs_agg["obs_aov"] = obs_agg["obs_spend"] / obs_agg["obs_orders"].clip(lower=1)
    obs_agg["obs_return_rate"] = obs_agg["obs_returns"] / obs_agg["obs_orders"].clip(lower=1)
    obs_agg["obs_tenure_days"] = (obs_agg["obs_last"] - obs_agg["obs_first"]).dt.days
    obs_agg["days_since_last_at_cutoff"] = (cutoff_dt - obs_agg["obs_last"]).dt.days
    obs_agg["churned"] = (~obs_agg["customer_id"].isin(active_in_future)).astype(int)

    class_counts = obs_agg["churned"].value_counts().to_dict()
    if len(class_counts) < 2 or min(class_counts.values()) < 10:
        return {
            "available": False,
            "reason": (
                "Insufficient class balance between retained and churned customers in the 90-day outcome window "
                f"(class distribution: {class_counts})."
            ),
            "limitations": ["Binary churn outcome lacks sufficient minority-class examples."],
        }

    num_features = [
        "obs_orders",
        "obs_spend",
        "obs_aov",
        "obs_avg_discount",
        "obs_max_discount",
        "obs_return_rate",
        "obs_categories",
        "obs_tenure_days",
        "days_since_last_at_cutoff",
    ]
    cat_features = ["region", "customer_segment"]

    X = obs_agg[num_features + cat_features]
    y = obs_agg["churned"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "num",
                Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]),
                num_features,
            ),
            (
                "cat",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("ohe", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                cat_features,
            ),
        ]
    )

    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
        "Random Forest": RandomForestClassifier(
            n_estimators=160, max_depth=6, min_samples_leaf=8, class_weight="balanced", random_state=42
        ),
    }

    best_name = ""
    best_pipeline = None
    best_auc = -1.0
    model_comparison: List[Dict[str, Any]] = []

    for name, clf in models.items():
        pipe = Pipeline([("prep", preprocessor), ("clf", clf)])
        pipe.fit(X_train, y_train)
        y_prob = pipe.predict_proba(X_test)[:, 1]
        y_pred = (y_prob >= 0.50).astype(int)

        auc = float(roc_auc_score(y_test, y_prob))
        acc = float(accuracy_score(y_test, y_pred))
        prec = float(precision_score(y_test, y_pred, zero_division=0))
        rec = float(recall_score(y_test, y_pred, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, zero_division=0))

        model_comparison.append(
            {
                "model": name,
                "roc_auc": round(auc, 3),
                "accuracy": round(acc, 3),
                "precision": round(prec, 3),
                "recall": round(rec, 3),
                "f1_score": round(f1, 3),
            }
        )
        if auc > best_auc:
            best_auc = auc
            best_name = name
            best_pipeline = pipe

    # Confusion matrix & feature importances for selected model
    y_test_prob = best_pipeline.predict_proba(X_test)[:, 1]
    y_test_pred = (y_test_prob >= 0.50).astype(int)
    cm = confusion_matrix(y_test, y_test_pred)
    tn, fp, fn, tp = [int(v) for v in cm.ravel()]

    best_metrics = next(m for m in model_comparison if m["model"] == best_name)

    feature_names = best_pipeline.named_steps["prep"].get_feature_names_out()
    clf_step = best_pipeline.named_steps["clf"]
    if hasattr(clf_step, "feature_importances_"):
        raw_imp = clf_step.feature_importances_
    else:
        raw_imp = np.abs(clf_step.coef_[0])
        raw_imp = raw_imp / (raw_imp.sum() + 1e-9)

    clean_fnames = [f.replace("num__", "").replace("cat__", "") for f in feature_names]
    imp_pairs = sorted(zip(clean_fnames, raw_imp), key=lambda x: x[1], reverse=True)[:10]
    feature_importance = [
        {"feature": f, "importance_pct": round(float(val) * 100.0, 2)} for f, val in imp_pairs
    ]

    # Score ALL current customers up to max_dt using full-history features
    full_agg = work.groupby("customer_id", as_index=False).agg(
        obs_orders=("order_id", "nunique"),
        obs_spend=("net_revenue", "sum"),
        obs_avg_discount=("discount_pct", "mean"),
        obs_max_discount=("discount_pct", "max"),
        obs_returns=("order_status", lambda s: int((s.str.lower() == "returned").sum())),
        obs_categories=("category", "nunique"),
        obs_first=("order_dt", "min"),
        obs_last=("order_dt", "max"),
        region=("region", "last"),
        customer_segment=("customer_segment", "last"),
    )
    full_agg["obs_aov"] = full_agg["obs_spend"] / full_agg["obs_orders"].clip(lower=1)
    full_agg["obs_return_rate"] = full_agg["obs_returns"] / full_agg["obs_orders"].clip(lower=1)
    full_agg["obs_tenure_days"] = (full_agg["obs_last"] - full_agg["obs_first"]).dt.days
    full_agg["days_since_last_at_cutoff"] = (max_dt - full_agg["obs_last"]).dt.days

    scored_probs = best_pipeline.predict_proba(full_agg[num_features + cat_features])[:, 1]
    full_agg["churn_probability"] = scored_probs
    full_agg["risk_tier"] = pd.cut(
        full_agg["churn_probability"],
        bins=[-0.01, 0.35, 0.65, 1.01],
        labels=["Low Risk", "Medium Risk", "High Risk"],
    )

    tier_summary_df = full_agg.groupby("risk_tier", observed=False, as_index=False).agg(
        customers=("customer_id", "count"),
        revenue_at_stake=("obs_spend", "sum"),
        avg_prob=("churn_probability", "mean"),
    )
    risk_distribution = [
        {
            "risk_tier": str(r["risk_tier"]),
            "customers": int(r["customers"]),
            "revenue_exposed": round(float(r["revenue_at_stake"]) if pd.notna(r["revenue_at_stake"]) else 0.0, 2),
            "avg_probability_pct": round(float(r["avg_prob"]) * 100.0, 1) if pd.notna(r["avg_prob"]) else 0.0,
        }
        for _, r in tier_summary_df.iterrows()
    ]

    high_risk_top = (
        full_agg[full_agg["risk_tier"] == "High Risk"]
        .sort_values(["obs_spend", "churn_probability"], ascending=False)
        .head(20)
    )
    high_risk_customers = [
        {
            "customer_id": r["customer_id"],
            "region": r["region"],
            "customer_segment": r["customer_segment"],
            "orders": int(r["obs_orders"]),
            "lifetime_spend": round(float(r["obs_spend"]), 2),
            "avg_discount_pct": round(float(r["obs_avg_discount"]) * 100.0, 1),
            "days_inactive": int(r["days_since_last_at_cutoff"]),
            "churn_probability_pct": round(float(r["churn_probability"]) * 100.0, 1),
            "risk_tier": str(r["risk_tier"]),
        }
        for _, r in high_risk_top.iterrows()
    ]

    return {
        "available": True,
        "churn_definition": (
            f"Customer present prior to {cutoff_dt.strftime('%Y-%m-%d')} who placed 0 orders during the "
            f"subsequent {outcome_window_days}-day observation horizon ({cutoff_dt.strftime('%Y-%m-%d')} to {max_dt.strftime('%Y-%m-%d')})."
        ),
        "cohort_size": int(len(obs_agg)),
        "observed_churn_rate_pct": round(float(obs_agg["churned"].mean()) * 100.0, 2),
        "selected_model": best_name,
        "evaluation_metrics": best_metrics,
        "model_comparison": model_comparison,
        "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "feature_importance": feature_importance,
        "risk_distribution": risk_distribution,
        "high_risk_customers": high_risk_customers,
        "limitations": [
            "Churn is defined using a 90-day inactivity threshold; seasonal or annual buyers (e.g., holiday-only shoppers) may be misclassified as churned if purchase cycles exceed 90 days.",
            "Transaction logs do not capture off-platform signals such as email unsubscribes, customer support tickets, NPS scores, or competitor promotions.",
            "Class imbalance and promotional seasonality can shift precision-recall trade-offs; threshold tuning (default 0.50) should match CRM retention campaign budgets.",
            "In simulated datasets, behavioral signals are synthetic and yield cleaner separability than noisy production clickstream logs.",
        ],
    }
