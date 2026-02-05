from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from typing import List, Optional, Tuple
from app.database import get_db
from app.models import ProdEnquiry, ProdOrder, ProdRetail, Outlets, TargetsPG, TargetsTKM
from app.schemas import (
    DashboardFilter, KPICountsResponse, FilterOptionsResponse, 
    TrendlineResponse, TrendlinePoint, TargetVsActualPoint, 
    TargetVsActualResponse, DrillDownRequest, SalesOfficerPerformance, 
    PerformanceResponse
)
from app.constants import MONTHS, OUTLETS, MODELS, MODES, FALLBACK_SALES_OFFICERS
from datetime import date, timedelta, datetime
import calendar

router = APIRouter(prefix="/api", tags=["dashboard"])

def get_shifted_date_range(start_date: date, end_date: date) -> Tuple[date, date]:
    """Calculates the date range for the previous period based on exact dates."""
    duration = end_date - start_date
    new_to = start_date - timedelta(days=1)
    new_from = new_to - duration
    return new_from, new_to

def resolve_date_range(filters: DashboardFilter) -> Tuple[Optional[date], Optional[date]]:
    """
    Determines the effective Date Range based on filters.
    Priority:
    1. Month Filter (Force calculates full month range)
    2. Explicit Date Range (date_from / date_to)
    3. Year Filter (Full year)
    4. Default (Current Month)
    """
    
    # 1. Month Filter Priority
    if filters.month:
        month_map = {m: i for i, m in enumerate(MONTHS, 1)}
        m_num = month_map.get(filters.month)
        if m_num:
            target_year = filters.year or date.today().year
            _, last_day = calendar.monthrange(target_year, m_num)
            return date(target_year, m_num, 1), date(target_year, m_num, last_day)

    # 2. Explicit Date Range
    if filters.date_from and filters.date_to:
        return filters.date_from, filters.date_to
        
    # 3. Year Filter Only
    if filters.year:
        return date(filters.year, 1, 1), date(filters.year, 12, 31)

    # 4. Default to YTD (Current Year)
    today = date.today()
    return date(today.year, 1, 1), today

def apply_filters_to_query(db: Session, filters: DashboardFilter, start_date: date, end_date: date):
    """
    Applies common filters and the RESOLVED date range query.
    """
    enq_query = db.query(ProdEnquiry)
    order_query = db.query(ProdOrder)
    retail_query = db.query(ProdRetail)

    # 1. Outlet Filter
    if filters.outlet:
        target_outlet = filters.outlet.lower()
        enq_query = enq_query.filter(func.lower(ProdEnquiry.outlet) == target_outlet)
        order_query = order_query.filter(func.lower(ProdOrder.outlet) == target_outlet)
        retail_query = retail_query.filter(func.lower(ProdRetail.outlet) == target_outlet)
    
    # 2. Model Filter
    if filters.model:
        target_model = filters.model.lower()
        enq_query = enq_query.filter(func.lower(ProdEnquiry.model) == target_model)
        order_query = order_query.filter(func.lower(ProdOrder.model) == target_model)
        retail_query = retail_query.filter(func.lower(ProdRetail.model) == target_model)
        
    # 3. Sales Officer Filter (Combined)
    so_value = filters.sales_officer or filters.sales_officer_name
    if so_value:
        target_so = so_value.lower()
        enq_query = enq_query.filter(func.lower(ProdEnquiry.sales_officer) == target_so)
        order_query = order_query.filter(func.lower(ProdOrder.sales_officer_name) == target_so)
        retail_query = retail_query.filter(func.lower(ProdRetail.sales_officer_name) == target_so)

    # 4. Mode Filter
    if filters.mode:
        target_mode = filters.mode.lower()
        enq_query = enq_query.filter(func.lower(ProdEnquiry.mode) == target_mode)
        retail_query = retail_query.filter(func.lower(ProdRetail.mode) == target_mode)

    # 5. Source Filter
    if filters.source:
        enq_query = enq_query.filter(func.lower(ProdEnquiry.source) == filters.source.lower())

    # 6. Apply Resolved Date Range
    if start_date and end_date:
        enq_query = enq_query.filter(ProdEnquiry.enquiry_date.between(start_date, end_date))
        order_query = order_query.filter(ProdOrder.order_date.between(start_date, end_date))
        retail_query = retail_query.filter(ProdRetail.delivery_date.between(start_date, end_date))

    return enq_query, order_query, retail_query

def calculate_counts(enq_query, order_query, retail_query, filters: DashboardFilter = None):
    """Calculates counts returning a dictionary."""
    enquiries = enq_query.count()
    orders = order_query.count()
    retails = retail_query.count()
    replacements = enq_query.filter(func.lower(ProdEnquiry.demand_structure) == 'replacement').count()
    
    # Toggle Logic for Test Drives
    toggle_val = 'yes'
    if filters and filters.test_drive_given:
        toggle_val = filters.test_drive_given.lower()
    
    td_yes = enq_query.filter(func.lower(ProdEnquiry.test_drive_given) == 'yes').count()
    td_no = enq_query.filter(func.lower(ProdEnquiry.test_drive_given) == 'no').count()

    test_drives = td_yes if toggle_val == 'yes' else td_no
    
    return {
        "enquiries": enquiries,
        "orders": orders,
        "retails": retails,
        "replacements": replacements,
        "test_drives": test_drives,
        "test_drives_yes": td_yes,
        "test_drives_no": td_no
    }

def calculate_diff(current, previous):
    if previous > 0:
        return ((current - previous) / previous) * 100
    return 100.0 if current > 0 else 0.0

@router.get("/filters", response_model=FilterOptionsResponse)
def get_filter_options(db: Session = Depends(get_db)):
    """Fetch all filter options for the dashboard."""
    try:
        today = date.today()
        default_from = date(today.year, 1, 1)
        default_to = today

        db_officers = db.query(Outlets.outlet_assigned_so).filter(
            Outlets.outlet_assigned_so.isnot(None),
            Outlets.outlet_assigned_so != ""
        ).distinct().all()
        
        sales_officers = [o[0] for o in db_officers if o[0]]
        if not sales_officers:
            sales_officers = FALLBACK_SALES_OFFICERS
            
        sales_officers = sorted(list(set(sales_officers)))

        return FilterOptionsResponse(
            months=MONTHS,
            outlets=OUTLETS,
            models=MODELS,
            modes=MODES,
            sales_officers=sales_officers,
            default_date_from=default_from,
            default_date_to=default_to
        )
    except Exception as e:
        today = date.today()
        _, last_day = calendar.monthrange(today.year, today.month)
        return FilterOptionsResponse(
            months=MONTHS,
            outlets=OUTLETS,
            models=MODELS,
            modes=MODES,
            sales_officers=FALLBACK_SALES_OFFICERS,
            default_date_from=date(today.year, 1, 1),
            default_date_to=today
        )

@router.post("/kpi-counts", response_model=KPICountsResponse)
def get_kpi_counts(filters: DashboardFilter, db: Session = Depends(get_db)):
    try:
        # 1. Resolve Effective Date Range (Prioritizing Month if present)
        start_date, end_date = resolve_date_range(filters)

        # 2. Get Current Counts
        curr_enq, curr_ord, curr_ret = apply_filters_to_query(db, filters, start_date, end_date)
        current_data = calculate_counts(curr_enq, curr_ord, curr_ret, filters)
        
        # 3. Get Previous Period Counts
        prev_start, prev_end = get_shifted_date_range(start_date, end_date)
        
        prev_enq, prev_ord, prev_ret = apply_filters_to_query(db, filters, prev_start, prev_end)
        prev_data = calculate_counts(prev_enq, prev_ord, prev_ret, filters)
            
        # 4. Calculate Diffs
        diffs = {
            "enquiries_diff": calculate_diff(current_data["enquiries"], prev_data["enquiries"]),
            "orders_diff": calculate_diff(current_data["orders"], prev_data["orders"]),
            "retails_diff": calculate_diff(current_data["retails"], prev_data["retails"]),
            "replacements_diff": calculate_diff(current_data["replacements"], prev_data["replacements"]),
            "test_drives_diff": calculate_diff(current_data["test_drives"], prev_data["test_drives"]), 
        }

        # 5. Calculate Ratios (Using 'test_drives' which respects toggle)
        
        # Enquiry -> Test Drive (uses toggle value)
        enq_to_td = (current_data["test_drives"] / current_data["enquiries"] * 100) if current_data["enquiries"] > 0 else 0
        # Test Drive -> Order (Orders relative to the toggled TD count)
        td_to_order = (current_data["orders"] / current_data["test_drives"] * 100) if current_data["test_drives"] > 0 else 0
        
        # Standard Conversion Ratios
        enq_to_order = (current_data["orders"] / current_data["enquiries"] * 100) if current_data["enquiries"] > 0 else 0
        order_to_retail = (current_data["retails"] / current_data["orders"] * 100) if current_data["orders"] > 0 else 0
        rep_to_retail = (current_data["retails"] / current_data["replacements"] * 100) if current_data["replacements"] > 0 else 0

        return KPICountsResponse(
            enquiries=current_data["enquiries"],
            test_drives=current_data["test_drives"],
            test_drives_yes=current_data["test_drives_yes"],
            test_drives_no=current_data["test_drives_no"],
            orders=current_data["orders"],
            retails=current_data["retails"],
            replacements=current_data["replacements"],
            
            # Ratios
            enquiry_to_td_ratio=round(enq_to_td, 2),
            enquiry_to_order_ratio=round(enq_to_order, 2),
            td_to_order_ratio=round(td_to_order, 2),
            order_to_retail_ratio=round(order_to_retail, 2),
            replacement_to_retail_ratio=round(rep_to_retail, 2),
            
            # Trends
            enquiries_diff=round(diffs["enquiries_diff"], 2),
            test_drives_diff=round(diffs["test_drives_diff"], 2),
            orders_diff=round(diffs["orders_diff"], 2),
            retails_diff=round(diffs["retails_diff"], 2),
            replacements_diff=round(diffs["replacements_diff"], 2),
            
            # Effective Date Range
            date_from=start_date,
            date_to=end_date
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/trendline-data", response_model=List[TrendlinePoint])
def get_trendline_data(filters: DashboardFilter, db: Session = Depends(get_db)):
    """API Endpoint to fetch Daily Count Data for Trendlines (Sparklines)."""
    try:
        start_date, end_date = resolve_date_range(filters)
        
        # Apply filters to base queries
        enq_query, order_query, retail_query = apply_filters_to_query(db, filters, start_date, end_date)
        
        # Toggle Logic for Test Drives
        toggle_val = (filters.test_drive_given or 'yes').lower()
        
        # Helper to Group by Date
        def get_daily_counts(base_query, date_col):
            results = base_query.with_entities(
                func.date(date_col).label('date'),
                func.count().label('count')
            ).group_by(func.date(date_col)).all()
            return {str(r.date): r.count for r in results if r.date}

        # 1. Enquiries Trend
        enq_counts = get_daily_counts(enq_query, ProdEnquiry.enquiry_date)
        
        # 2. Orders Trend
        order_counts = get_daily_counts(order_query, ProdOrder.order_date)
        
        # 3. Retails Trend
        retail_counts = get_daily_counts(retail_query, ProdRetail.delivery_date)
        
        # 4. Test Drives Trend (Filtered by Toggle)
        td_query = enq_query.filter(func.lower(ProdEnquiry.test_drive_given) == toggle_val)
        td_counts = get_daily_counts(td_query, ProdEnquiry.enquiry_date)
        
        # Merge results into time series
        data_points = []
        if start_date and end_date:
            delta = (end_date - start_date).days + 1
            # Safety cap for very long ranges (e.g. if user views 20 years)
            if delta > 3660: # 10 years
                delta = 366
                # We could implement monthly grouping fallback here if needed, but for now strict daily
            
            for i in range(delta):
                d = start_date + timedelta(days=i)
                d_str = str(d)
                
                data_points.append(TrendlinePoint(
                    period=d_str,
                    enquiries=enq_counts.get(d_str, 0),
                    orders=order_counts.get(d_str, 0),
                    retails=retail_counts.get(d_str, 0),
                    test_drives=td_counts.get(d_str, 0)
                ))
                
        return data_points

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/target-vs-actual", response_model=TargetVsActualResponse)
def get_target_vs_actual(req: DrillDownRequest, db: Session = Depends(get_db)):
    """
    API for Target vs Actual Chart with dynamic Drill-Down.
    Actuals = ProdRetail count.
    Targets = TargetsPG or TargetsTKM sum.
    """
    try:
        view_type = req.viewType.lower() # 'pg' or 'tkm'
        group_by = req.groupBy.lower()   # 'month', 'outlet', 'sales_officer', 'model', 'mode'
        filters = req.filters

        # 1. Resolve Date Range
        start_date, end_date = resolve_date_range(filters)

        # 2. Setup Base Queries
        # Apply filters to Retail (Actuals)
        _, _, retail_query = apply_filters_to_query(db, filters, start_date, end_date)
        
        # Apply filters to Targets
        target_model = TargetsPG if view_type == 'pg' else TargetsTKM
        target_val_col = TargetsPG.pg_target if view_type == 'pg' else TargetsTKM.tkm_target
        
        target_query = db.query(target_model)
        
        # Target Filtering (Simplified matching for Targets table structure)
        if filters.outlet:
            target_query = target_query.filter(func.lower(target_model.outlet_name) == filters.outlet.lower())
        if filters.model:
            target_query = target_query.filter(func.lower(target_model.model) == filters.model.lower())
        
        # Map date range to unique months/years for target aggregation
        months_covered = []
        if start_date and end_date:
            curr = start_date.replace(day=1)
            while curr <= end_date:
                m_name = MONTHS[curr.month - 1]
                months_covered.append((curr.year, m_name))
                if curr.month == 12:
                    curr = curr.replace(year=curr.year + 1, month=1)
                else:
                    curr = curr.replace(month=curr.month + 1)
        
        # 3. Aggregation Logic
        results = []
        
        if group_by == 'month':
            if view_type == 'pg':
                # Financial Year: April to March
                month_order = MONTHS[3:] + MONTHS[:3]
            else:
                # Calendar Year: Jan to Dec
                month_order = MONTHS
            
            actuals_db = retail_query.with_entities(
                func.month(ProdRetail.delivery_date).label('m'),
                func.count().label('actual')
            ).group_by(func.month(ProdRetail.delivery_date)).all()
            
            actual_map = {MONTHS[r.m - 1]: r.actual for r in actuals_db if r.m}
            
            target_query_month = target_query
            if filters.year:
                target_query_month = target_query_month.filter(target_model.year == filters.year)
            
            targets_db = target_query_month.with_entities(
                target_model.month,
                func.sum(target_val_col).label('target')
            ).group_by(target_model.month).all()
            
            target_map = {r.month: int(r.target) for r in targets_db if r.month}
            
            for m in month_order:
                results.append(TargetVsActualPoint(
                    label=m,
                    target=target_map.get(m, 0),
                    actual=actual_map.get(m, 0)
                ))

        elif group_by == 'outlet':
            actuals_db = retail_query.with_entities(
                ProdRetail.outlet,
                func.count().label('actual')
            ).group_by(ProdRetail.outlet).all()
            
            target_query_outlet = target_query
            if months_covered:
                from sqlalchemy import or_, and_
                conditions = [and_(target_model.year == y, target_model.month == m) for y, m in months_covered]
                if conditions:
                    target_query_outlet = target_query_outlet.filter(or_(*conditions))

            targets_db = target_query_outlet.with_entities(
                target_model.outlet_name,
                func.sum(target_val_col).label('target')
            ).group_by(target_model.outlet_name).all()
            
            all_outlets = set([r.outlet for r in actuals_db if r.outlet] + [r.outlet_name for r in targets_db if r.outlet_name])
            act_map = {r.outlet: r.actual for r in actuals_db}
            tgt_map = {r.outlet_name: int(r.target) for r in targets_db}
            
            for label in sorted(list(all_outlets)):
                results.append(TargetVsActualPoint(
                    label=label,
                    target=tgt_map.get(label, 0),
                    actual=act_map.get(label, 0)
                ))

        elif group_by == 'sales_officer':
            actuals_db = retail_query.with_entities(
                ProdRetail.sales_officer_name,
                func.count().label('actual')
            ).group_by(ProdRetail.sales_officer_name).all()
            
            for r in actuals_db:
                if r.sales_officer_name:
                    results.append(TargetVsActualPoint(label=r.sales_officer_name, target=0, actual=r.actual))

        elif group_by == 'model':
            actuals_db = retail_query.with_entities(
                ProdRetail.model,
                func.count().label('actual')
            ).group_by(ProdRetail.model).all()
            
            target_query_model = target_query
            if months_covered:
                from sqlalchemy import or_, and_
                conditions = [and_(target_model.year == y, target_model.month == m) for y, m in months_covered]
                if conditions:
                    target_query_model = target_query_model.filter(or_(*conditions))

            targets_db = target_query_model.with_entities(
                target_model.model,
                func.sum(target_val_col).label('target')
            ).group_by(target_model.model).all()
            
            all_models = set([r.model for r in actuals_db if r.model] + [r.model for r in targets_db if r.model])
            act_map = {r.model: r.actual for r in actuals_db}
            tgt_map = {r.model: int(r.target) for r in targets_db}
            
            for label in sorted(list(all_models)):
                results.append(TargetVsActualPoint(label=label, target=tgt_map.get(label, 0), actual=act_map.get(label, 0)))

        elif group_by in ['mode', 'source']:
            actuals_db = retail_query.with_entities(
                ProdRetail.mode,
                func.count().label('actual')
            ).group_by(ProdRetail.mode).all()
            
            for r in actuals_db:
                if r.mode:
                    results.append(TargetVsActualPoint(label=r.mode, target=0, actual=r.actual))

        return TargetVsActualResponse(data=results)

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sales-officer-performance", response_model=PerformanceResponse)
def get_sales_officer_performance(filters: DashboardFilter, db: Session = Depends(get_db)):
    """
    API Endpoint to fetch Top 5 and Bottom 5 Sales Officers by Retail Count.
    """
    try:
        # 1. Resolve Effective Date Range
        start_date, end_date = resolve_date_range(filters)

        # 2. Setup Base Query
        # We use apply_filters_to_query to respect outlet, model, etc.
        _, _, retail_query = apply_filters_to_query(db, filters, start_date, end_date)

        # 3. Aggregate by Sales Officer
        # Using ProdRetail.sales_officer_name for grouping
        performance_results = retail_query.with_entities(
            ProdRetail.sales_officer_name,
            func.count().label('retails')
        ).group_by(ProdRetail.sales_officer_name).order_by(text('retails DESC')).all()

        # 4. Map to response structure
        all_performers = []
        for r in performance_results:
            name = (r.sales_officer_name or "Unknown").strip() or "Unknown"
            all_performers.append(SalesOfficerPerformance(name=name, retails=int(r.retails)))

        # 5. Extract Top 5 and Bottom 5
        # Top 5: First 5 entries in descending order
        top_5 = all_performers[:5]
        
        # Bottom 5: Last 5 entries. 
        # If there are fewer than 10 performers, these lists might overlap, which is expected.
        # We take the last 5 and reverse if we want them in ascending order of count
        bottom_5 = all_performers[-5:] if len(all_performers) > 0 else []
        # Reverse bottom_5 so it starts with the absolute lowest performer for the API consistency
        # although the frontend can sort as well.
        bottom_5.reverse() 
        
        return PerformanceResponse(
            top_performers=top_5,
            bottom_performers=bottom_5
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
