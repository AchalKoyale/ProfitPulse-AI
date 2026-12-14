"""Stage 5C: Sales Forecasting Engine with Confidence Intervals.

Fits a Ridge regression time-series model with linear trend + Fourier seasonal
components on monthly aggregated net revenue, performs an out-of-sample holdout
backtest (when >= 8 months exist), and produces 6-month ahead forecasts with
95% prediction intervals derived from residual standard error.
"""

from typing import Any, Dict, List
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_percentage_error, mean_squared_error, r2_score


def _build_time_features(t_indices: np.ndarray, months: np.ndarray) -> np.ndarray:
    """Construct trend + annual harmonic Fourier features for monthly forecasting."""
    angle1 = 2.0 * np.pi * months / 12.0
    angle2 = 4.0 * np.pi * months / 12.0
    return np.column_stack(
        [
            t_indices,
            np.sin(angle1),
            np.cos(angle1),
            np.sin(angle2),
            np.cos(angle2),
        ]
    )


def compute_sales_forecast(df: pd.DataFrame, horizon_months: int = 6) -> Dict[str, Any]:
    """Forecast monthly revenue with backtest metrics and 95% confidence intervals."""
    if df.empty:
        return {"available": False, "reason": "No transactions available for forecasting."}

    work = df.copy()
    work["order_dt"] = pd.to_datetime(work["order_date"])
    work["year_month"] = work["order_dt"].dt.to_period("M")

    monthly = (
        work.groupby("year_month", as_index=False)
        .agg(
            actual_revenue=("net_revenue", "sum"),
            orders=("order_id", "nunique"),
        )
        .sort_values("year_month")
    )

    n_periods = len(monthly)
    if n_periods < 6:
        return {
            "available": False,
            "reason": (
                f"Only {n_periods} monthly period(s) exist. At least 6 months of historical data "
                "are required to fit trend/seasonality and compute valid confidence intervals."
            ),
            "limitations": ["Insufficient monthly history for statistical time-series forecasting."],
        }

    monthly["t"] = np.arange(n_periods, dtype=float)
    monthly["month_num"] = monthly["year_month"].apply(lambda p: int(p.month))
    monthly["label"] = monthly["year_month"].astype(str)

    X_all = _build_time_features(monthly["t"].to_numpy(), monthly["month_num"].to_numpy())
    y_all = monthly["actual_revenue"].to_numpy(dtype=float)

    # Backtest on last min(4, n//4) months if >= 8 months exist
    backtest_metrics: Dict[str, Any] = {"available": False}
    if n_periods >= 8:
        test_len = min(4, max(2, n_periods // 5))
        X_tr, X_te = X_all[:-test_len], X_all[-test_len:]
        y_tr, y_te = y_all[:-test_len], y_all[-test_len:]
        bt_model = Ridge(alpha=1.0)
        bt_model.fit(X_tr, y_tr)
        bt_pred = np.maximum(0.0, bt_model.predict(X_te))
        mape = float(mean_absolute_percentage_error(np.maximum(y_te, 1.0), bt_pred) * 100.0)
        rmse = float(np.sqrt(mean_squared_error(y_te, bt_pred)))
        r2 = float(r2_score(y_te, bt_pred)) if len(y_te) >= 2 else 0.0
        backtest_metrics = {
            "available": True,
            "holdout_months": int(test_len),
            "mape_pct": round(mape, 2),
            "rmse": round(rmse, 2),
            "r2_score": round(r2, 3),
        }

    # Fit full model for in-sample fit + horizon forecast
    model = Ridge(alpha=1.0)
    model.fit(X_all, y_all)
    fitted = np.maximum(0.0, model.predict(X_all))
    residuals = y_all - fitted
    # Degrees-of-freedom adjusted residual standard error
    dof = max(1, n_periods - X_all.shape[1] - 1)
    sigma = float(np.sqrt(np.sum(residuals ** 2) / dof))

    historical_series: List[Dict[str, Any]] = []
    for i, row in monthly.iterrows():
        historical_series.append(
            {
                "period": row["label"],
                "actual_revenue": round(float(row["actual_revenue"]), 2),
                "predicted_revenue": round(float(fitted[i]), 2),
                "orders": int(row["orders"]),
                "is_forecast": False,
            }
        )

    last_period = monthly["year_month"].iloc[-1]
    forecast_series: List[Dict[str, Any]] = []
    total_forecast_rev = 0.0

    for h in range(1, horizon_months + 1):
        fut_period = last_period + h
        t_val = float(n_periods - 1 + h)
        m_val = int(fut_period.month)
        X_fut = _build_time_features(np.array([t_val]), np.array([m_val]))
        point_pred = max(0.0, float(model.predict(X_fut)[0]))
        # Interval widens modestly with horizon sqrt(1 + h/n)
        margin_err = 1.96 * sigma * float(np.sqrt(1.0 + (h / max(6.0, float(n_periods)))))
        ci_low = max(0.0, point_pred - margin_err)
        ci_high = point_pred + margin_err
        total_forecast_rev += point_pred
        forecast_series.append(
            {
                "period": str(fut_period),
                "actual_revenue": None,
                "predicted_revenue": round(point_pred, 2),
                "ci_lower_95": round(ci_low, 2),
                "ci_upper_95": round(ci_high, 2),
                "is_forecast": True,
            }
        )

    recent_6m_avg = float(monthly["actual_revenue"].tail(min(6, n_periods)).mean())
    forecast_avg = total_forecast_rev / horizon_months
    projected_change_pct = round(((forecast_avg - recent_6m_avg) / max(recent_6m_avg, 1.0)) * 100.0, 2)

    return {
        "available": True,
        "model_type": "Ridge Time-Series Regression (Linear Trend + 1st/2nd Order Annual Fourier Seasonality)",
        "confidence_level_pct": 95,
        "historical_periods": int(n_periods),
        "horizon_months": int(horizon_months),
        "residual_std_error": round(sigma, 2),
        "backtest_metrics": backtest_metrics,
        "recent_monthly_avg_revenue": round(recent_6m_avg, 2),
        "projected_monthly_avg_revenue": round(forecast_avg, 2),
        "projected_total_revenue": round(total_forecast_rev, 2),
        "projected_change_vs_recent_pct": projected_change_pct,
        "series": historical_series + forecast_series,
        "limitations": [
            "Model extrapolates historical trend and calendar seasonality; it does not anticipate unscheduled macro shocks, supply disruptions, or major new promotional campaigns.",
            "Confidence intervals assume normally distributed, homoscedastic historical residuals.",
        ],
    }
