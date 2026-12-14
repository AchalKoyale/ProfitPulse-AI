"""Shared financial and statistical helper functions."""

from typing import Any, Optional
import math
import numpy as np
import pandas as pd


def sanitize_for_json(obj: Any) -> Any:
    """Recursively convert NumPy scalars to native Python types and NaN/Inf floats to None/0."""
    if obj is None:
        return None
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        val = float(obj)
        return None if (math.isnan(val) or math.isinf(val)) else val
    if isinstance(obj, float):
        return None if (math.isnan(obj) or math.isinf(obj)) else obj
    if isinstance(obj, dict):
        return {str(k): sanitize_for_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize_for_json(v) for v in obj]
    return obj


def safe_div(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Safely divide two numbers, returning default when denominator is zero or NaN."""
    if denominator is None or np.isnan(denominator) or denominator == 0:
        return float(default)
    val = numerator / denominator
    if np.isnan(val) or np.isinf(val):
        return float(default)
    return float(val)


def round_currency(value: Optional[float], digits: int = 2) -> Optional[float]:
    """Round currency/metric values safely, preserving None."""
    if value is None or (isinstance(value, float) and (np.isnan(value) or np.isinf(value))):
        return None
    return round(float(value), digits)


def compute_margin_pct(profit: float, revenue: float) -> float:
    """Compute profit margin percentage (0-100 scale)."""
    return round(safe_div(profit, revenue, 0.0) * 100.0, 2)


def compute_iqr_bounds(series: pd.Series, multiplier: float = 1.5) -> tuple[float, float]:
    """Calculate lower and upper IQR bounds for outlier detection."""
    clean = pd.to_numeric(series, errors="coerce").dropna()
    if clean.empty:
        return (float("-inf"), float("inf"))
    q1 = float(clean.quantile(0.25))
    q3 = float(clean.quantile(0.75))
    iqr = q3 - q1
    if iqr == 0:
        return (float(clean.min()), float(clean.max()))
    return (q1 - multiplier * iqr, q3 + multiplier * iqr)


def growth_pct(current: float, previous: float) -> float:
    """Compute percentage period-over-period growth."""
    if previous == 0:
        return 0.0
    return round(((current - previous) / abs(previous)) * 100.0, 2)
