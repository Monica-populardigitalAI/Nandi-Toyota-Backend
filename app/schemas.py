from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal

# Generic Response Schema
class MessageResponse(BaseModel):
    message: str
    detail: Optional[str] = None

# KPI Dashboard Filter Schema
class DashboardFilter(BaseModel):
    month: Optional[str] = None
    year: Optional[int] = None
    date_from: Optional[date] = None
    date_to: Optional[date] = None
    outlet: Optional[str] = None
    model: Optional[str] = None
    sales_officer: Optional[str] = None
    sales_officer_name: Optional[str] = None
    mode: Optional[str] = None
    source: Optional[str] = None
    test_drive_given: Optional[str] = None

# KPI Response Schema
class KPICountsResponse(BaseModel):
    enquiries: int
    test_drives: int
    test_drives_yes: int
    test_drives_no: int
    orders: int
    retails: int
    replacements: int
    enquiry_to_td_ratio: float
    enquiry_to_order_ratio: float
    td_to_order_ratio: float
    order_to_retail_ratio: float
    replacement_to_retail_ratio: float
    enquiries_diff: float = 0.0
    test_drives_diff: float = 0.0
    orders_diff: float = 0.0
    retails_diff: float = 0.0
    replacements_diff: float = 0.0
    
    # Applied Filter Range (for UI sync)
    date_from: Optional[date] = None
    date_to: Optional[date] = None

class TrendlinePoint(BaseModel):
    period: str  # YYYY-MM-DD or YYYY-MM
    enquiries: int = 0
    test_drives: int = 0
    orders: int = 0
    retails: int = 0

class TrendlineResponse(BaseModel):
    data: List[TrendlinePoint]

# Filter Options Response Schema
class FilterOptionsResponse(BaseModel):
    months: List[str]
    outlets: List[str]
    models: List[str]
    modes: List[str]
    sales_officers: List[str]
    default_date_from: date
    default_date_to: date
class TargetVsActualPoint(BaseModel):
    label: str
    target: int = 0
    actual: int = 0

class TargetVsActualResponse(BaseModel):
    data: List[TargetVsActualPoint]

class DrillDownRequest(BaseModel):
    viewType: str  # 'tkm' or 'pg'
    groupBy: str   # 'month', 'outlet', 'sales_officer', 'model', 'mode'
    filters: DashboardFilter

class SalesOfficerPerformance(BaseModel):
    name: str
    retails: int

class PerformanceResponse(BaseModel):
    top_performers: List[SalesOfficerPerformance]
    bottom_performers: List[SalesOfficerPerformance]
