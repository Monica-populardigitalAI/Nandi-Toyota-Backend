from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from app.database import get_db
from app.models import ProdEnquiry, ProdOrder, ProdRetail
from app.schemas import DashboardFilter, KPICountsResponse
from datetime import date

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

@router.post("/kpi-counts", response_model=KPICountsResponse)
def get_kpi_counts(filters: DashboardFilter, db: Session = Depends(get_db)):
    """
    Fetch aggregated KPI counts based on filters.
    """
    try:
        # Base Queries
        enq_query = db.query(ProdEnquiry)
        order_query = db.query(ProdOrder)
        retail_query = db.query(ProdRetail)

        # Apply Filters
        if filters.outlet:
            enq_query = enq_query.filter(ProdEnquiry.outlet == filters.outlet)
            order_query = order_query.filter(ProdOrder.outlet == filters.outlet)
            retail_query = retail_query.filter(ProdRetail.outlet == filters.outlet)
        
        if filters.model:
            enq_query = enq_query.filter(ProdEnquiry.model == filters.model)
            order_query = order_query.filter(ProdOrder.model == filters.model)
            retail_query = retail_query.filter(ProdRetail.model == filters.model)
            
        if filters.sales_officer:
            enq_query = enq_query.filter(ProdEnquiry.sales_officer == filters.sales_officer)
            order_query = order_query.filter(ProdOrder.sales_officer == filters.sales_officer)
            retail_query = retail_query.filter(ProdRetail.sales_officer_name == filters.sales_officer)

        if filters.mode:
            enq_query = enq_query.filter(ProdEnquiry.mode == filters.mode)
            retail_query = retail_query.filter(ProdRetail.mode == filters.mode)

        if filters.source:
            enq_query = enq_query.filter(ProdEnquiry.source == filters.source)

        if filters.date_from and filters.date_to:
            enq_query = enq_query.filter(ProdEnquiry.enquiry_date.between(filters.date_from, filters.date_to))
            order_query = order_query.filter(ProdOrder.order_date.between(filters.date_from, filters.date_to))
            retail_query = retail_query.filter(ProdRetail.delivery_date.between(filters.date_from, filters.date_to))
        elif filters.year:
            enq_query = enq_query.filter(func.year(ProdEnquiry.enquiry_date) == filters.year)
            order_query = order_query.filter(func.year(ProdOrder.order_date) == filters.year)
            retail_query = retail_query.filter(func.year(ProdRetail.delivery_date) == filters.year)

        # Calculate Counts
        enquiries = enq_query.count()
        test_drives = enq_query.filter(ProdEnquiry.test_drive_given == 'Yes').count()
        orders = order_query.count()
        retails = retail_query.count()
        
        # Replacements - logic not fully defined in schema, defaulting to 0 or check specific field
        # Usually replacements are a subset of enquiries or retails
        replacements = 0 

        # Ratios
        enq_to_td = (test_drives / enquiries * 100) if enquiries > 0 else 0
        enq_to_order = (orders / enquiries * 100) if enquiries > 0 else 0
        order_to_retail = (retails / orders * 100) if orders > 0 else 0

        return KPICountsResponse(
            enquiries=enquiries,
            test_drives=test_drives,
            orders=orders,
            retails=retails,
            replacements=replacements,
            enquiry_to_td_ratio=round(enq_to_td, 2),
            enquiry_to_order_ratio=round(enq_to_order, 2),
            order_to_retail_ratio=round(order_to_retail, 2)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
