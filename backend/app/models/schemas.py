"""Pydantic request and response models for ProfitPulse AI API."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class FilterParams(BaseModel):
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    region: Optional[str] = None
    category: Optional[str] = None


class SimulationRequest(BaseModel):
    price_change_pct: float = Field(0.0, ge=-50.0, le=100.0, description="Product price change (%)")
    discount_rate_pct: Optional[float] = Field(
        None, ge=0.0, le=60.0, description="Target average discount rate (%). None uses current baseline."
    )
    discount_change_pts: float = Field(
        0.0, ge=-30.0, le=30.0, description="Percentage-point delta on discount rate if target not supplied."
    )
    marketing_spend_change_pct: float = Field(0.0, ge=-80.0, le=200.0, description="Marketing spend change (%)")
    retention_rate_delta_pts: float = Field(
        0.0, ge=-30.0, le=40.0, description="Retention rate change in percentage points"
    )
    operating_cost_change_pct: float = Field(0.0, ge=-50.0, le=100.0, description="Operating cost change (%)")
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    region: Optional[str] = None
    category: Optional[str] = None


class DatasetInfo(BaseModel):
    dataset_id: int
    name: str
    source_type: str
    is_simulated: bool
    uploaded_at: str
    raw_row_count: int
    clean_row_count: int
    capabilities: Dict[str, Any]


class ApiHealth(BaseModel):
    status: str
    active_dataset: Optional[DatasetInfo] = None
