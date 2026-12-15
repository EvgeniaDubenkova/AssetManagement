from typing import Any, Dict, List

from pydantic import BaseModel


class DescriptiveStats(BaseModel):
    count: int
    mean: float
    median: float
    variance: float
    std_dev: float
    cv: float
    min: float
    max: float
    skewness: float
    excess_kurtosis: float
    ci95_lower: float
    ci95_upper: float


class ParetoInfo(BaseModel):
    threshold_percent: float
    assets_count: int
    assets_percent: float
    value_percent: float
    top: List[Dict[str, Any]]


class AnalyticsOverviewResponse(BaseModel):
    descriptive: DescriptiveStats
    gini: float
    hhi_by_department: float
    pareto: ParetoInfo
    by_department_value: Dict[str, float]
    by_category_value: Dict[str, float]
    total_residual_value: float


class TopsisResponse(BaseModel):
    method: str
    criteria: List[Dict[str, Any]]
    ranking: List[Dict[str, Any]]


class ForecastResponse(BaseModel):
    method: str
    months: int
    series: List[Dict[str, float]]
    trend: Dict[str, float]
    forecast: Dict[str, float]
    current_value: float


class DepreciationMethodResponse(BaseModel):
    key: str
    label: str
    formula: str
    description: str


class DepreciationScheduleResponse(BaseModel):
    method: str
    method_label: str
    formula: str
    annual_rate: float
    factor: float
    salvage_rate: float
    salvage_value: float
    useful_life: float
    years_in_use: float
    schedule: List[Dict[str, float]]
    depreciated_amount: float
    residual_value: float
    depreciation_percent: float
