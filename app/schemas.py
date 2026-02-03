from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal

# Generic Response Schema
class MessageResponse(BaseModel):
    message: str
    detail: Optional[str] = None

# Product Schemas
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    stock: int = 0

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None

class ProductResponse(ProductBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# Customer Schemas
class CustomerBase(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    address: Optional[str] = None

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None

class CustomerResponse(CustomerBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

# KPI Dashboard Filter Schema
class DashboardFilter(BaseModel):
    month: Optional[str] = None
    year: Optional[int] = None
    date_from: Optional[date] = None
    date_to: Optional[date] = None
    outlet: Optional[str] = None
    model: Optional[str] = None
    sales_officer: Optional[str] = None
    mode: Optional[str] = None
    source: Optional[str] = None

# KPI Response Schema
class KPICountsResponse(BaseModel):
    enquiries: int
    test_drives: int
    orders: int
    retails: int
    replacements: int
    enquiry_to_td_ratio: float
    enquiry_to_order_ratio: float
    order_to_retail_ratio: float
