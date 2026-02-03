from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Date, DECIMAL, ForeignKey, Boolean
from sqlalchemy.sql import func
from app.database import Base


# Example Models
class Product(Base):
    """Example Product model"""
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Customer(Base):
    """Example Customer model"""
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


# Raw Data Tables
class RawEnquiry(Base):
    """Raw Enquiry data table"""
    __tablename__ = "raw_enquiry"

    enquiry_no = Column(String(100), primary_key=True)
    dealer_group = Column(String(255))
    dealer_group_code = Column(String(50))
    dealer_code = Column(String(50), primary_key=True)
    dealer_name = Column(String(255))
    ctdms_enq_no = Column(String(100))
    team = Column(String(255))
    enquiry_date = Column(Date, nullable=False)
    enquiry_name = Column(String(255))
    address = Column(Text)
    pincode = Column(String(20))
    contact_number = Column(String(50))
    demand_structure = Column(String(100))
    purpose = Column(String(100))
    mode = Column(String(100))
    source = Column(String(255))
    model = Column(String(255))
    suffix = Column(String(255))
    ext_color = Column(String(100))
    int_color = Column(String(100))
    qty = Column(DECIMAL(10, 2), default=1.00)
    fuel_type = Column(String(50))
    competitor_model_considered = Column(String(255))
    enq_age = Column(DECIMAL(10, 2))
    no_of_follow_ups = Column(DECIMAL(10, 2), default=0)
    duration_since_not_followed_up = Column(DECIMAL(10, 2))
    test_drive_given = Column(String(10))
    test_drive_date = Column(Date)
    last_follow_up_date = Column(Date)
    sales_officer = Column(String(255))
    status = Column(String(100))
    reason_for_dropped = Column(Text)
    outlet = Column(String(255))
    enquiry_age_days = Column(DECIMAL(10, 2))
    enquiry_normalized_so = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class RawOrder(Base):
    """Raw Order data table"""
    __tablename__ = "raw_order"

    order_no = Column(String(100), primary_key=True)
    dealer_code = Column(String(50), primary_key=True, nullable=False)
    dealer_display_name = Column(String(255))
    order_date = Column(Date, nullable=False)
    order_status = Column(String(100))
    model = Column(String(255))
    suffix_code = Column(String(50))
    suffix_description = Column(Text)
    ext_color_description = Column(String(255))
    vin_number = Column(String(100))
    customer_code = Column(String(100))
    customer_name = Column(String(255))
    institutional_enquiry_type = Column(String(100))
    institutional_group_type = Column(String(100))
    organization_name = Column(String(255))
    institutional_group_category = Column(String(100))
    new_organization_name = Column(String(255))
    team_leader = Column(String(255))
    sales_officer = Column(String(255))
    received_amount = Column(DECIMAL(12, 2), default=0.00)
    interior_color_code = Column(String(50))
    interior_color_name = Column(String(255))
    cosmos_interior_color_code = Column(String(50))
    enquiry_no = Column(String(100))
    ext_clr_cd = Column(String(50))
    ext_clr_dsc = Column(String(255))
    order_id = Column(String(100))
    outlet = Column(String(255))
    sales_officer_name = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class RawRetail(Base):
    """Raw Retail/Delivery data table"""
    __tablename__ = "raw_retail"

    delivery_note_no = Column(String(100), primary_key=True)
    dealer_code = Column(String(50), primary_key=True, nullable=False)
    rsbu = Column(String(100))
    dealer_group_code = Column(String(50))
    dealer_group_name = Column(String(255))
    party_code = Column(String(100))
    dealer_display_name = Column(String(255))
    dealer_state = Column(String(100))
    dealer_city = Column(String(255))
    order_no = Column(String(100))
    order_date = Column(Date)
    customer_type = Column(String(100))
    customer_name = Column(String(255))
    model = Column(String(255))
    suffix_code = Column(String(50))
    suffix_description = Column(Text)
    vin_nbr = Column(String(100), unique=True)
    invoice_no = Column(String(100))
    invoice_date = Column(Date)
    delivery_date = Column(Date)
    initial_likely_delivery_date = Column(Date)
    last_committed_delivery_date = Column(Date)
    delivery_status = Column(String(100))
    reason_for_deviation = Column(Text)
    insurance_company_name = Column(String(255))
    financier_name = Column(String(255))
    sales_officer_name = Column(String(255))
    delivery_lead_time = Column(DECIMAL(10, 2))
    institutional_enquiry_type = Column(String(100))
    sub_category_1 = Column(String(255))
    organisation_name = Column(String(255))
    sub_category_2 = Column(String(255))
    new_organization_name = Column(String(255))
    dsa_dma = Column(String(100))
    billing_description = Column(String(255))
    order_fifo = Column(DECIMAL(10, 2))
    vehicle_fifo = Column(DECIMAL(10, 2))
    occupation = Column(String(100))
    lease_company_name = Column(String(255))
    lease_type = Column(String(100))
    lessee_name = Column(String(255))
    pincode = Column(String(20))
    location = Column(String(255))
    district = Column(String(100))
    state = Column(String(100))
    classification = Column(String(100))
    rural_urban = Column(String(50))
    interior_color_code = Column(String(50))
    interior_color_name = Column(String(255))
    cosmos_interior_color_code = Column(String(50))
    icrop_enquiry_nbr = Column(String(100))
    exterior_color_desc = Column(String(255))
    exterior_color_cd = Column(String(50))
    order_id = Column(String(100))
    allocation_vin_no = Column(String(100))
    enquiry_no = Column(String(100))
    enq_date = Column(Date)
    test_drive_yes_no = Column(String(10))
    td_date = Column(Date)
    enq_test_lt = Column(DECIMAL(10, 2))
    enq_ord_lt = Column(DECIMAL(10, 2))
    ord_retail_lt = Column(DECIMAL(10, 2))
    enq_month = Column(String(50))
    order_month = Column(String(50))
    td_month = Column(String(50))
    outlet = Column(String(255))
    mode = Column(String(100))
    delivery_normalized_so = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class RawInvoice(Base):
    """Raw Invoice data table"""
    __tablename__ = "raw_invoice"

    invoice_no = Column(String(100), primary_key=True)
    dealer_code = Column(String(50), primary_key=True, nullable=False)
    dealer_display_name = Column(String(255))
    invoice_date = Column(Date, nullable=False)
    model = Column(String(255))
    vin_nbr = Column(String(100))
    invoice_amount = Column(DECIMAL(15, 2), default=0.00)
    sales_officer = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


# Production Data Tables
class ProdEnquiry(Base):
    """Production Enquiry data table"""
    __tablename__ = "prod_enquiry"

    enquiry_no = Column(String(100), primary_key=True)
    dealer_group = Column(String(255))
    dealer_group_code = Column(String(50))
    dealer_code = Column(String(50), primary_key=True)
    dealer_name = Column(String(255))
    ctdms_enq_no = Column(String(100))
    team = Column(String(255))
    enquiry_date = Column(Date, nullable=False)
    enquiry_name = Column(String(255))
    address = Column(Text)
    pincode = Column(String(20))
    contact_number = Column(String(50))
    demand_structure = Column(String(100))
    purpose = Column(String(100))
    mode = Column(String(100))
    source = Column(String(255))
    model = Column(String(255))
    suffix = Column(String(255))
    ext_color = Column(String(100))
    int_color = Column(String(100))
    qty = Column(DECIMAL(10, 2), default=1.00)
    fuel_type = Column(String(50))
    competitor_model_considered = Column(String(255))
    enq_age = Column(DECIMAL(10, 2))
    no_of_follow_ups = Column(DECIMAL(10, 2), default=0)
    duration_since_not_followed_up = Column(DECIMAL(10, 2))
    test_drive_given = Column(String(10))
    test_drive_date = Column(Date)
    last_follow_up_date = Column(Date)
    sales_officer = Column(String(255))
    status = Column(String(100))
    reason_for_dropped = Column(Text)
    outlet = Column(String(255))
    enquiry_age_days = Column(DECIMAL(10, 2))
    enquiry_normalized_so = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class ProdOrder(Base):
    """Production Order data table"""
    __tablename__ = "prod_order"

    order_no = Column(String(100), primary_key=True)
    dealer_code = Column(String(50), primary_key=True, nullable=False)
    dealer_display_name = Column(String(255))
    order_date = Column(Date, nullable=False)
    order_status = Column(String(100))
    model = Column(String(255))
    suffix_code = Column(String(50))
    suffix_description = Column(Text)
    ext_color_description = Column(String(255))
    vin_number = Column(String(100))
    customer_code = Column(String(100))
    customer_name = Column(String(255))
    institutional_enquiry_type = Column(String(100))
    institutional_group_type = Column(String(100))
    organization_name = Column(String(255))
    institutional_group_category = Column(String(100))
    new_organization_name = Column(String(255))
    team_leader = Column(String(255))
    sales_officer = Column(String(255))
    received_amount = Column(DECIMAL(12, 2), default=0.00)
    interior_color_code = Column(String(50))
    interior_color_name = Column(String(255))
    cosmos_interior_color_code = Column(String(50))
    enquiry_no = Column(String(100))
    ext_clr_cd = Column(String(50))
    ext_clr_dsc = Column(String(255))
    order_id = Column(String(100))
    outlet = Column(String(255))
    sales_officer_name = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class ProdRetail(Base):
    """Production Retail data table"""
    __tablename__ = "prod_retail"

    delivery_note_no = Column(String(100), primary_key=True)
    dealer_code = Column(String(50), primary_key=True, nullable=False)
    rsbu = Column(String(100))
    dealer_group_code = Column(String(50))
    dealer_group_name = Column(String(255))
    party_code = Column(String(100))
    dealer_display_name = Column(String(255))
    main_outlet = Column(String(255))
    dealer_state = Column(String(100))
    dealer_city = Column(String(255))
    order_no = Column(String(100))
    order_date = Column(Date)
    customer_type = Column(String(100))
    customer_name = Column(String(255))
    model = Column(String(255))
    suffix_code = Column(String(50))
    suffix_description = Column(Text)
    vin_nbr = Column(String(100), unique=True)
    invoice_no = Column(String(100))
    invoice_date = Column(Date)
    delivery_date = Column(Date)
    initial_likely_delivery_date = Column(Date)
    last_committed_delivery_date = Column(Date)
    delivery_status = Column(String(100))
    reason_for_deviation = Column(Text)
    insurance_company_name = Column(String(255))
    financier_name = Column(String(255))
    sales_officer_name = Column(String(255))
    delivery_normalized_so = Column(String(255))
    delivery_lead_time = Column(DECIMAL(10, 2))
    institutional_enquiry_type = Column(String(100))
    sub_category_1 = Column(String(255))
    organisation_name = Column(String(255))
    sub_category_2 = Column(String(255))
    new_organization_name = Column(String(255))
    dsa_dma = Column(String(100))
    billing_description = Column(String(255))
    order_fifo = Column(DECIMAL(10, 2))
    vehicle_fifo = Column(DECIMAL(10, 2))
    occupation = Column(String(100))
    lease_company_name = Column(String(255))
    lease_type = Column(String(100))
    lessee_name = Column(String(255))
    pincode = Column(String(20))
    location = Column(String(255))
    district = Column(String(100))
    state = Column(String(100))
    classification = Column(String(100))
    rural_urban = Column(String(50))
    interior_color_code = Column(String(50))
    interior_color_name = Column(String(255))
    cosmos_interior_color_code = Column(String(50))
    icrop_enquiry_nbr = Column(String(100))
    exterior_color_desc = Column(String(255))
    exterior_color_cd = Column(String(50))
    order_id = Column(String(100))
    allocation_vin_no = Column(String(100))
    enquiry_no = Column(String(100))
    enq_date = Column(Date)
    test_drive_yes_no = Column(String(10))
    td_date = Column(Date)
    enq_test_lt = Column(DECIMAL(10, 2))
    enq_ord_lt = Column(DECIMAL(10, 2))
    ord_retail_lt = Column(DECIMAL(10, 2))
    enq_month = Column(String(50))
    order_month = Column(String(50))
    td_month = Column(String(50))
    outlet = Column(String(255))
    mode = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class ProdInvoice(Base):
    """Production Invoice data table"""
    __tablename__ = "prod_invoice"

    invoice_no = Column(String(100), primary_key=True)
    dealer_code = Column(String(50), nullable=False)
    dealer_display_name = Column(String(255))
    main_outlet = Column(String(255))
    invoice_date = Column(Date, nullable=False)
    model = Column(String(255))
    vin_nbr = Column(String(100))
    invoice_amount = Column(DECIMAL(15, 2), default=0.00)
    sales_officer = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


# Lookup Tables
class Role(Base):
    """Role table"""
    __tablename__ = "role"

    role_id = Column(Integer, primary_key=True, autoincrement=True)
    role_name = Column(String(255), nullable=False, unique=True)
    dashboard_access_level = Column(String(255))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class MainOutlet(Base):
    """Main Outlets table"""
    __tablename__ = "main_outlets"

    main_outlet_id = Column(String(36), primary_key=True)
    main_outlet_name = Column(String(255), nullable=False, unique=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class SuboutletMapping(Base):
    """Suboutlet Mapping table"""
    __tablename__ = "suboutlet_mapping"

    suboutlet_id = Column(String(36), primary_key=True)
    suboutlet_name = Column(String(255), nullable=False)
    main_outlet_id = Column(String(36), ForeignKey('main_outlets.main_outlet_id', ondelete='RESTRICT', onupdate='CASCADE'), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class User(Base):
    """Users table"""
    __tablename__ = "users"

    emp_id = Column(String(50), primary_key=True)
    name = Column(String(255), nullable=False)
    role_id = Column(Integer, ForeignKey('role.role_id', ondelete='RESTRICT', onupdate='CASCADE'), nullable=False)
    region = Column(String(255))
    tenure_years = Column(Integer)
    experience_years = Column(Integer)
    salesofficer_name = Column(String(255))
    main_outlet_id = Column(String(36), ForeignKey('main_outlets.main_outlet_id', ondelete='SET NULL', onupdate='CASCADE'))
    suboutlet_id = Column(String(36), ForeignKey('suboutlet_mapping.suboutlet_id', ondelete='SET NULL', onupdate='CASCADE'))
    is_active = Column(Boolean, default=True)
    email = Column(String(255))
    phone = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class UserRoleMapping(Base):
    """User Role Mapping table"""
    __tablename__ = "user_role_mapping"

    id = Column(Integer, primary_key=True, autoincrement=True)
    role_id = Column(Integer, ForeignKey('role.role_id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    emp_id = Column(String(50), ForeignKey('users.emp_id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    assigned_date = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Outlets(Base):
    """Outlets table"""
    __tablename__ = "outlets"

    emp_id = Column(String(50), primary_key=True)
    sl_no = Column(Integer)
    outlet_assigned_so = Column(String(255))
    outlets = Column(String(255))
    sub_outlets = Column(String(255))
    hr_name = Column(String(255))
    ctdms_name = Column(String(255))
    employee_id = Column(String(50))
    date_of_join = Column(Date)
    personal_email = Column(String(255))
    tenure_years = Column(DECIMAL(10, 2))
    suboutlet_id = Column(String(36), ForeignKey('suboutlet_mapping.suboutlet_id', ondelete='SET NULL', onupdate='CASCADE'))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class TargetsPG(Base):
    """PG Targets table"""
    __tablename__ = "targets_pg"

    id = Column(Integer, primary_key=True, autoincrement=True)
    year = Column(Integer, nullable=False)
    month = Column(String(20), nullable=False)
    model = Column(String(255), nullable=True)
    outlet = Column(String(255), nullable=True)
    pg_target = Column(Integer, nullable=False, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class TargetsTKM(Base):
    """TKM Targets table"""
    __tablename__ = "targets_tkm"

    id = Column(Integer, primary_key=True, autoincrement=True)
    year = Column(Integer, nullable=False)
    month = Column(String(20), nullable=False)
    model = Column(String(255), nullable=True)
    outlet = Column(String(255), nullable=True)
    tkm_target = Column(Integer, nullable=False, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


# Fact Tables
class FactEnquiry(Base):
    """Fact Enquiry table"""
    __tablename__ = "fact_enquiry"

    id = Column(Integer, primary_key=True, autoincrement=True)
    outlet = Column(String(255))
    sales_officer = Column(String(255))
    model = Column(String(255))
    source = Column(String(255))
    mode = Column(String(100))
    enquiry_date = Column(Date, nullable=False)
    enquiry_count = Column(Integer, nullable=False, default=0)
    test_drive_count = Column(Integer, nullable=False, default=0)
    order_count = Column(Integer, nullable=False, default=0)
    retail_count = Column(Integer, nullable=False, default=0)
    replacement_count = Column(Integer, nullable=False, default=0)
    enquiry_to_td_ratio = Column(DECIMAL(10, 2))
    enquiry_to_order_ratio = Column(DECIMAL(10, 2))
    enquiry_to_retail_ratio = Column(DECIMAL(10, 2))
    order_to_retail_ratio = Column(DECIMAL(10, 2))
    enquiry_to_td_lead_time = Column(DECIMAL(10, 2))
    enquiry_to_order_lead_time = Column(DECIMAL(10, 2))
    order_to_retail_lead_time = Column(DECIMAL(10, 2))
    enquiry_to_retail_lead_time = Column(DECIMAL(10, 2))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class FactMonthlySummary(Base):
    """Fact Monthly Summary table"""
    __tablename__ = "fact_monthly_summary"

    id = Column(Integer, primary_key=True, autoincrement=True)
    outlet = Column(String(255))
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    enquiry_count = Column(Integer, nullable=False, default=0)
    test_drive_count = Column(Integer, nullable=False, default=0)
    order_count = Column(Integer, nullable=False, default=0)
    retail_count = Column(Integer, nullable=False, default=0)
    replacement_count = Column(Integer, nullable=False, default=0)
    target_retail = Column(DECIMAL(10, 2))
    actual_retail = Column(DECIMAL(10, 2))
    enquiry_to_td_ratio = Column(DECIMAL(10, 2))
    enquiry_to_order_ratio = Column(DECIMAL(10, 2))
    order_to_retail_ratio = Column(DECIMAL(10, 2))
    enquiry_to_retail_ratio = Column(DECIMAL(10, 2))
    enquiry_to_replacement_ratio = Column(DECIMAL(10, 2))
    replacement_to_order_ratio = Column(DECIMAL(10, 2))
    replacement_to_retail_ratio = Column(DECIMAL(10, 2))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class AgingStock(Base):
    """Aging Stock table"""
    __tablename__ = "aging_stock"

    chassis_no = Column(String(100), primary_key=True)
    sr_no = Column(Integer)
    dealer_code = Column(String(50))
    invoice_no = Column(String(100))
    grn_date = Column(Date)
    model_code = Column(String(50))
    variant_code = Column(String(50))
    colour_code = Column(String(50))
    colour_name = Column(String(100))
    model_name = Column(String(255))
    variant_name = Column(String(255))
    engine_no = Column(String(100))
    key_no = Column(String(100))
    price = Column(DECIMAL(15, 2), default=0.00)
    emission_type = Column(String(50))
    demo_location_name = Column(String(255))
    status = Column(String(100))
    financier_name = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
