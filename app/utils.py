import pandas as pd
import numpy as np
import re
import logging
from datetime import datetime
from typing import List, Dict, Any
from app import config

logger = logging.getLogger(__name__)

def clean_sales_officer_name(name):
    """
    Clean and standardize sales officer names
    
    Removes:
    - Prefixes: MR., MS., M1., M2., M3., M4., etc.
    - Extra whitespace
    - Special characters like dots, dashes
    """
    if pd.isna(name) or name == '' or str(name).strip() == '':
        return 'UNKNOWN'
    
    name = str(name).strip().upper()
    
    prefixes = [
        r'^MR\.\s*', r'^MS\.\s*', r'^MRS\.\s*', r'^M\d+\.\s*',
        r'^DR\.\s*', r'^MISS\.\s*',
    ]
    
    for prefix in prefixes:
        name = re.sub(prefix, '', name, flags=re.IGNORECASE)
    
    name = re.sub(r'[\.\-_]+$', '', name)
    name = re.sub(r'\s+', ' ', name)
    name = re.sub(r'\s+[\.\-]+\s*$', '', name)
    name = re.sub(r'\.{2,}', '', name)
    name = re.sub(r'[^A-Z\s]', '', name)
    name = ' '.join(name.split())
    
    return name if name else 'UNKNOWN'


def clean_sales_officer_column(df, column_name):
    """Clean sales officer column in dataframe"""
    if column_name not in df.columns:
        logger.warning(f"Column '{column_name}' not found in dataframe")
        return df
    
    original_count = df[column_name].notna().sum()
    df[column_name] = df[column_name].apply(clean_sales_officer_name)
    cleaned_count = (df[column_name] != 'UNKNOWN').sum()
    
    logger.info(f"Cleaned {column_name}: {original_count} entries -> {cleaned_count} valid names")
    
    return df


def clean_numeric_value(val):
    """
    Clean numeric values:
    - Replace pandas NaN/NaT with None
    - Remove commas (e.g., '1,00,000' -> 100000)
    - Extract numeric part if possible
    """
    if pd.isna(val) or str(val).strip() in ['', '-', 'nan', 'None', 'NaT', '<NA>']:
        return None
    if isinstance(val, (int, float)):
        return val if not np.isnan(val) else None
        
    # Remove commas and whitespace
    cleaned = str(val).replace(',', '').strip()
    try:
        return float(cleaned)
    except ValueError:
        # Try to find the first numeric part
        match = re.search(r'[-+]?\d*\.?\d+', cleaned)
        if match:
            return float(match.group())
        return None


def clean_numeric_column(df, column_name):
    """Clean a numeric column in a dataframe"""
    if column_name in df.columns:
        df[column_name] = df[column_name].apply(clean_numeric_value)
    return df


def map_outlet_id(df):
    """Map outlet name to outlet_id based on config mapping (case-insensitive)"""
    # Create a lower-case mapping for case-insensitive matching
    id_map_lower = {str(k).lower().strip(): v for k, v in config.OUTLET_ID_MAPPING.items()}
    
    if 'outlet' in df.columns:
        df['outlet_id'] = df['outlet'].astype(str).str.lower().str.strip().map(id_map_lower)
    elif 'main_outlet' in df.columns:
        df['outlet_id'] = df['main_outlet'].astype(str).str.lower().str.strip().map(id_map_lower)
    
    return df


def standardize_column_names(df):
    """
    Standardize column names to match database schema
    Handles the actual Excel column names
    """
    # Create a mapping of possible Excel column names to standard database column names
    column_mapping = {
        # Enquiry columns
        'dealer group': 'dealer_group',
        'dealer group code': 'dealer_group_code',
        'dealer code': 'dealer_code',
        'dealer_code': 'dealer_code',
        'dealer cd': 'dealer_code',
        'dealer_cd': 'dealer_code',
        'dlr cd': 'dealer_code',
        'dlr_cd': 'dealer_code',
        'dlr code': 'dealer_code',
        'dlr_code': 'dealer_code',
        'outlet code': 'dealer_code',
        'outlet_code': 'dealer_code',
        'dealer name': 'dealer_name',
        'enquiry no': 'enquiry_no',
        'enquiry_no': 'enquiry_no',
        'enq no': 'enquiry_no',
        'enq_no': 'enquiry_no',
        'ctdms enq. no': 'ctdms_enq_no',
        'ctdms enq no': 'ctdms_enq_no',
        'team': 'team',
        'enquiry date': 'enquiry_date',
        'enquiry_date': 'enquiry_date',
        'enquiry name': 'enquiry_name',
        'address': 'address',
        'pincode': 'pincode',
        'contact number': 'contact_number',
        'demand structure': 'demand_structure',
        'purpose': 'purpose',
        'mode': 'mode',
        'source': 'source',
        'model': 'model',
        'suffix': 'suffix',
        'ext. color': 'ext_color',
        'ext color': 'ext_color',
        'int. color': 'int_color',
        'int color': 'int_color',
        'qty': 'qty',
        'fuel type': 'fuel_type',
        'competitor model considered': 'competitor_model_considered',
        'enq age': 'enq_age',
        'no of follow ups': 'no_of_follow_ups',
        'duration since not followed up': 'duration_since_not_followed_up',
        'test drive given': 'test_drive_given',
        'test drive date': 'test_drive_date',
        'last follow up date': 'last_follow_up_date',
        'sales officer': 'sales_officer',
        'status': 'status',
        'reason for dropped': 'reason_for_dropped',
        
        # Order columns - UPDATED for your actual Excel format
        'dealer display name': 'dealer_display_name',
        'order no': 'order_no',
        'order_no': 'order_no',
        'order date': 'order_date',
        'order status': 'order_status',
        'suffix code': 'suffix_code',
        'suffix description': 'suffix_description',
        'ext. color description': 'exterior_color_desc',
        'exterior color description': 'exterior_color_desc',
        'vin number': 'vin_nbr',
        'vin no': 'vin_nbr',
        'vin_no': 'vin_nbr',
        'vin nbr': 'vin_nbr',
        'vin_nbr': 'vin_nbr',
        'customer code': 'customer_code',
        'customer name': 'customer_name',
        'institutional enquiry type': 'institutional_enquiry_type',
        'institutional group type': 'sub_category_1',
        'organization name': 'organisation_name',
        'institutional group category': 'sub_category_2',
        'new organization name': 'new_organization_name',
        'team leader': 'team_leader',
        'sales officer name': 'sales_officer_name',
        'received amount': 'received_amount',
        'interior color code': 'interior_color_code',
        'interior color name': 'interior_color_name',
        'cosmos interior color code': 'cosmos_interior_color_code',
        'ext_clr_cd': 'exterior_color_cd',
        'ext_clr_dsc': 'exterior_color_desc',
        'order id': 'order_id',
        'invoice no': 'invoice_no',
        'invoice_no': 'invoice_no',
        'invoice date': 'invoice_date',
        'delivery date': 'delivery_date',
        'delivery  date': 'delivery_date',  # Handle extra space in Excel
        'delivery note no': 'delivery_note_no',
        'delivery_note_no': 'delivery_note_no',
        'del note no': 'delivery_note_no',
        'delivery note': 'delivery_note_no',
        'dlv note no': 'delivery_note_no',
        'dn no': 'delivery_note_no',
        'dn_no': 'delivery_note_no',
        'dn date': 'delivery_date',
        'dn_date': 'delivery_date',
        'retail date': 'delivery_date',
        'delivery date': 'delivery_date',
        'delivery_date': 'delivery_date',
        
        # Common columns
        'rsbu': 'rsbu',
        'party code': 'party_code',
        'dealer state': 'dealer_state',
        'dealer city': 'dealer_city',
        'customer type': 'customer_type',
        'enq date': 'enq_date',
        'enq_date': 'enq_date',
        'td date': 'td_date',
        'td_date': 'td_date',
        'test drive (yes/no)': 'test_drive_yes_no',
        'test_drive_(yes/no)': 'test_drive_yes_no',
        'sales officer name': 'sales_officer_name',
        'sales_officer_name': 'sales_officer_name',
        'sales officer name ': 'sales_officer_name',
        'order date.1': 'order_date1',
        'order_date.1': 'order_date1',
        '15:28': 'time_15_28',
        'classificaiton': 'classification',
        'sub category-1': 'sub_category_1',
        'sub category-2': 'sub_category_2',
    }
    
    # First, clean column names: strip, lowercase, normalize multiple spaces
    df.columns = (df.columns.str.strip()
                            .str.lower()
                            .str.replace(r'\s+', ' ', regex=True))  # Normalize multiple spaces to single space
    
    # Apply mapping
    df = df.rename(columns=column_mapping)
    
    # Final cleanup: replace non-alphanumeric with underscores for any unmapped columns
    # This handles symbols like -, (, ), /, :, .
    df.columns = df.columns.str.replace(r'[^a-z0-9_]', '_', regex=True)
    
    # Collapse multiple underscores and strip
    df.columns = df.columns.str.replace(r'_+', '_', regex=True).str.strip('_')
    
    # Remove duplicate columns (keep first occurrence)
    df = df.loc[:, ~df.columns.duplicated()]
    
    logger.info(f"Standardized column names. Final columns: {df.columns.tolist()}")
    
    return df


def remove_pii_columns(df, pii_columns=None):
    """Remove PII columns from dataframe"""
    if pii_columns is None:
        pii_columns = config.PII_COLUMNS
    
    cols_to_remove = [col for col in pii_columns if col in df.columns]
    if cols_to_remove:
        df = df.drop(columns=cols_to_remove)
        logger.info(f"Removed PII columns: {cols_to_remove}")
    return df


def robust_date_parser(val):
    """Robustly parse dates with common formats like DD-MM-YYYY"""
    if val is None or pd.isna(val):
        return None
        
    s_val = str(val).strip()
    if s_val in ['', '-', 'nan', 'None', 'NaT']:
        return None
        
    # Try standard dayfirst parsing
    try:
        dt = pd.to_datetime(val, dayfirst=True, errors='coerce')
        if pd.notna(dt):
            return dt.to_pydatetime().date()
    except:
        pass
        
    # Manual fallback for DD-MM-YYYY or DD/MM/YYYY
    try:
        # Normalize separator
        norm_val = s_val.replace('/', '-')
        if '-' in norm_val:
            parts = norm_val.split('-')
            if len(parts) >= 3:
                d, m, y = parts[0], parts[1], parts[2]
                # Handle cases like "20-01-2026 15:30"
                if ' ' in y:
                    y = y.split(' ')[0]
                
                if len(y) == 4 and len(d) <= 2:
                    from datetime import date
                    return date(int(y), int(m), int(d))
    except:
        pass
        
    return None

def clean_text_columns(df, columns):
    """Clean text columns: strip and uppercase"""
    for col in columns:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: str(x).strip().upper() if pd.notna(x) and str(x).lower() != 'nan' else None)
    return df


def transform_enquiry_data(df):
    """Transform enquiry data with proper column mapping"""
    logger.info("Transforming enquiry data...")
    logger.info(f"Original columns: {df.columns.tolist()}")
    
    # Standardize column names first
    df = standardize_column_names(df)
    
    # Remove PII
    df = remove_pii_columns(df)
    
    # Convert dates (day-first format)
    date_columns = ['enquiry_date', 'test_drive_date', 'last_follow_up_date']
    for col in date_columns:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce', dayfirst=True)
    
    # Convert numeric columns
    numeric_columns = ['qty', 'no_of_follow_ups']
    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Clean sales officer names
    if 'sales_officer' in df.columns:
        logger.info("Cleaning sales officer names in enquiry data...")
        df = clean_sales_officer_column(df, 'sales_officer')
    
    # Clean text columns
    text_cols = ['model', 'dealer_name', 'dealer_code', 'source', 'enquiry_no']
    df = clean_text_columns(df, text_cols)
    
    # Fill missing text columns
    text_cols_to_fill = ['model', 'dealer_name', 'source', 'purpose']
    for col in text_cols_to_fill:
        if col in df.columns:
            df[col] = df[col].fillna('')
    
    # Add main outlet mapping
    if 'dealer_name' in df.columns:
        df['main_outlet'] = df['dealer_name'].map(config.OUTLET_MAPPING).fillna(df['dealer_name'])
    else:
        df['main_outlet'] = ''
    
    # Calculate enquiry age if not present
    if 'enquiry_age_days' not in df.columns and 'enquiry_date' in df.columns:
        df['enquiry_age_days'] = (pd.Timestamp.today() - df['enquiry_date']).dt.days
    
    # Normalize sales officer name
    if 'sales_officer' in df.columns:
        df['enquiry_normalized_so'] = df['sales_officer'].str.strip().str.lower()
    
    # Clean numeric columns
    numeric_cols = ['qty', 'enq_age', 'no_of_follow_ups', 'duration_since_not_followed_up', 'enquiry_age_days']
    for col in numeric_cols:
        df = clean_numeric_column(df, col)
        
    # Map outlet_id
    df = map_outlet_id(df)
        
    logger.info(f"Transformed enquiry data: {len(df)} rows")
    if not df.empty:
        logger.debug(f"Sample data: {df.head(2).to_dict(orient='records')}")
    return df


def transform_order_data(df):
    """Transform order data with proper column mapping"""
    logger.info("Transforming order data...")
    logger.info(f"Original columns: {df.columns.tolist()}")
    
    # Standardize column names first
    df = standardize_column_names(df)
    
    # Remove PII
    df = remove_pii_columns(df)
    
    # Convert dates
    date_columns = ['order_date', 'invoice_date', 'delivery_date', 
                    'initial_likely_delivery_date', 'last_committed_delivery_date']
    for col in date_columns:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce', dayfirst=True)
    
    # Clean sales officer names
    if 'sales_officer_name' in df.columns:
        logger.info("Cleaning sales officer names in order data...")
        df = clean_sales_officer_column(df, 'sales_officer_name')
    elif 'sales_officer' in df.columns:
        df['sales_officer_name'] = df['sales_officer']
        df = clean_sales_officer_column(df, 'sales_officer_name')
    
    # Clean text columns
    text_cols = ['model', 'dealer_display_name', 'dealer_code', 'order_no']
    df = clean_text_columns(df, text_cols)
    
    # Clean numeric columns
    numeric_cols = ['received_amount', 'delivery_lead_time', 'order_id']
    for col in numeric_cols:
        df = clean_numeric_column(df, col)
    
    # Add main outlet mapping
    if 'dealer_display_name' in df.columns:
        df['main_outlet'] = df['dealer_display_name'].map(config.OUTLET_MAPPING).fillna(df['dealer_display_name'])
    elif 'dealer_name' in df.columns:
        df['main_outlet'] = df['dealer_name'].map(config.OUTLET_MAPPING).fillna(df['dealer_name'])
        df['dealer_display_name'] = df['dealer_name']
    else:
        df['main_outlet'] = ''
    
    # Normalize sales officer name
    if 'sales_officer_name' in df.columns:
        df['delivery_normalized_so'] = df['sales_officer_name'].str.strip().str.lower()
    
    # Create composite key
    if 'dealer_code' in df.columns and 'dealer_display_name' in df.columns and 'order_no' in df.columns:
        df['order_key_composite'] = (df['dealer_code'].astype(str).str.strip() + '~' + 
                                     df['dealer_display_name'].astype(str).str.strip() + '~' +
                                     df['order_no'].astype(str).str.strip())
    
    # Calculate delivery lead time
    if 'delivery_lead_time' not in df.columns:
        if 'delivery_date' in df.columns and 'order_date' in df.columns:
            df['delivery_lead_time'] = (df['delivery_date'] - df['order_date']).dt.days
            
    # Fill missing values
    fill_columns = {
        'rsbu': '', 'dealer_group_code': '', 'dealer_group_name': '',
        'party_code': '', 'dealer_state': '', 'dealer_city': '',
        'customer_type': '', 'invoice_no': '', 'delivery_note_no': '',
        'delivery_status': '', 'reason_for_deviation': '',
        'insurance_company_name': '', 'financier_name': '', 'dsa_dma': '',
        'billing_description': '', 'occupation': '', 'lease_company_name': '',
        'lease_type': '', 'classification': '', 'rural_urban': '',
        'icrop_enquiry_nbr': ''
    }
    
    for col, fill_value in fill_columns.items():
        if col not in df.columns:
            df[col] = fill_value
            
    # Map outlet_id
    df = map_outlet_id(df)
            
    logger.info(f"Transformed order data: {len(df)} rows")
    if not df.empty:
        logger.debug(f"Sample data: {df.head(2).to_dict(orient='records')}")
    return df


def transform_retail_data(df):
    """Transform retail/delivery data with proper column mapping"""
    logger.info("Transforming retail data...")
    logger.info(f"Original columns: {df.columns.tolist()}")
    
    # Standardize column names first
    df = standardize_column_names(df)
    
    # Remove PII
    df = remove_pii_columns(df)
    
    # Convert dates robustly
    date_columns = ['order_date', 'invoice_date', 'delivery_date',
                    'initial_likely_delivery_date', 'last_committed_delivery_date',
                    'enq_date', 'td_date', 'order_date1']
    for col in date_columns:
        if col in df.columns:
            logger.info(f"Parsing dates for column: {col}")
            df[col] = df[col].apply(robust_date_parser)
    
    # Clean sales officer names
    if 'sales_officer_name' in df.columns:
        logger.info("Cleaning sales officer names in retail data...")
        df = clean_sales_officer_column(df, 'sales_officer_name')
    elif 'sales_officer' in df.columns:
        df['sales_officer_name'] = df['sales_officer']
        df = clean_sales_officer_column(df, 'sales_officer_name')
    
    # Clean text columns
    text_cols = ['model', 'dealer_display_name', 'dealer_code', 'vin_nbr', 'delivery_note_no', 'order_no']
    df = clean_text_columns(df, text_cols)
    
    # Add main outlet mapping
    if 'dealer_display_name' in df.columns:
        df['main_outlet'] = df['dealer_display_name'].map(config.OUTLET_MAPPING).fillna(df['dealer_display_name'])
    elif 'dealer_name' in df.columns:
        df['main_outlet'] = df['dealer_name'].map(config.OUTLET_MAPPING).fillna(df['dealer_name'])
        df['dealer_display_name'] = df['dealer_name']
    else:
        df['main_outlet'] = ''
    
    # Ensure outlet column is populated (needed for filtering)
    # If the CSV already has an 'outlet' column, keep it. 
    # Only fill from main_outlet mapping if 'outlet' is missing or empty.
    if 'outlet' not in df.columns:
        df['outlet'] = df.get('main_outlet', '')
    else:
        # Fill nulls or empty strings from main_outlet mapping
        mask = df['outlet'].isna() | (df['outlet'].astype(str).str.strip() == '')
        if 'main_outlet' in df.columns:
            df.loc[mask, 'outlet'] = df.loc[mask, 'main_outlet']
    
    # Normalize sales officer name
    if 'sales_officer_name' in df.columns:
        df['delivery_normalized_so'] = df['sales_officer_name'].str.strip().str.lower()

    # Calculate delivery lead time
    if 'delivery_date' in df.columns and 'order_date' in df.columns:
        # Convert to datetime series to use .dt accessor
        dd = pd.to_datetime(df['delivery_date'], errors='coerce')
        od = pd.to_datetime(df['order_date'], errors='coerce')
        df['delivery_lead_time'] = (dd - od).dt.days
    
    # Map outlet_id
    df = map_outlet_id(df)

    # Create composite key for ProdRetail
    if 'dealer_code' in df.columns and 'delivery_note_no' in df.columns:
         df['composite_dealer_code_delivery_note_no'] = (
             df['dealer_code'].astype(str).str.strip() + '~' + 
             df['delivery_note_no'].astype(str).str.strip()
         )
         logger.info(f"Generated composite keys for {len(df)} records. Sample: {df['composite_dealer_code_delivery_note_no'].iloc[0] if not df.empty else 'N/A'}")

    # Clean numeric columns to avoid DataErrors (handling '-' and other non-numeric)
    retail_numeric_cols = [
        'delivery_lead_time', 'order_fifo', 'vehicle_fifo', 'order_id',
        'enq_test_lt', 'enq_ord_lt', 'ord_retail_lt'
    ]
    for col in retail_numeric_cols:
        if col in df.columns:
            df = clean_numeric_column(df, col)

    # Deduplicate to prevent batch insert IntegrityErrors
    if 'delivery_note_no' in df.columns and 'dealer_code' in df.columns:
        original_len = len(df)
        df = df.drop_duplicates(subset=['delivery_note_no', 'dealer_code'], keep='last')
        if len(df) < original_len:
            logger.info(f"Removed {original_len - len(df)} duplicate records from retail data")
    
    logger.info(f"Transformed retail data: {len(df)} rows")
    if not df.empty:
        logger.debug(f"Sample data: {df.head(2).to_dict(orient='records')}")
    return df


def transform_invoice_data(df):
    """Transform invoice data with proper column mapping"""
    logger.info("Transforming invoice data...")
    logger.info(f"Original columns: {df.columns.tolist()}")
    
    # Standardize column names first
    df = standardize_column_names(df)
    
    # Remove PII
    df = remove_pii_columns(df)
    
    # Convert dates
    if 'invoice_date' in df.columns:
        df['invoice_date'] = pd.to_datetime(df['invoice_date'], errors='coerce', dayfirst=True)
    
    # Convert invoice amounts
    if 'invoice_amount' in df.columns:
        df = clean_numeric_column(df, 'invoice_amount')
    
    # Clean sales officer names
    if 'sales_officer' in df.columns:
        logger.info("Cleaning sales officer names in invoice data...")
        df = clean_sales_officer_column(df, 'sales_officer')
    
    # Clean text columns
    text_cols = ['model', 'dealer_display_name', 'vin_nbr', 'invoice_no']
    df = clean_text_columns(df, text_cols)
    
    # Add main outlet mapping
    if 'dealer_display_name' in df.columns:
        df['main_outlet'] = df['dealer_display_name'].map(config.OUTLET_MAPPING).fillna(df['dealer_display_name'])
    elif 'dealer_name' in df.columns:
        df['main_outlet'] = df['dealer_name'].map(config.OUTLET_MAPPING).fillna(df['dealer_name'])
        df['dealer_display_name'] = df['dealer_name']
    else:
        df['main_outlet'] = ''
    
    # Map outlet_id
    df = map_outlet_id(df)
    
    logger.info(f"Transformed invoice data: {len(df)} rows")
    if not df.empty:
        logger.debug(f"Sample data: {df.head(2).to_dict(orient='records')}")
    return df


def transform_pg_target_data(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Transforms PG Target data which consists of multiple tables (one per outlet)
    stacked vertically or in a grid.
    """
    records = []
    current_outlet = None
    
    # Support for simple flat columnar format (with columns Month, Year, Model, PG_Target, Outlet)
    flat_cols = [str(c).lower() for c in df.columns]
    if 'pg_target' in flat_cols and 'month' in flat_cols and 'model' in flat_cols:
        logger.info("PG Target: Detected flat columnar format. Processing directly.")
        # Standardize our temporary copy for direct extraction
        df_flat = df.copy()
        df_flat.columns = [str(c).lower() for c in df_flat.columns]
        
        for _, row in df_flat.iterrows():
            m_name = str(row.get('month', ''))
            model = str(row.get('model', ''))
            target = row.get('pg_target')
            outlet = str(row.get('outlet_name', row.get('outlet', '')))
            
            if m_name and model and pd.notna(target):
                try:
                    year = int(row.get('year', 2025))
                    records.append({
                        "year": year, "month": m_name.strip().title(), "model": model.strip().upper(),
                        "outlet_name": outlet.strip().title() if outlet else "Unknown",
                        "outlet_id": str(row.get('outlet_id')) if pd.notna(row.get('outlet_id')) else None,
                        "dealer_name": None, "dealer_code": str(row.get('dealer_code')) if pd.notna(row.get('dealer_code')) else None,
                        "pg_target": int(float(target)), "is_active": True
                    })
                except: continue
        
        if records:
            logger.info(f"PG Target: Extracted {len(records)} records from flat format")
            return records

    # Support for simple table format (Outlet, Model, April, May...)
    months = ["April", "May", "June", "July", "Aug", "Sept", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar"]
    # We look for a header row that has 'Outlet' and 'Model'
    table_header_idx = -1
    for i, row in df.iterrows():
        row_vals = [str(v).lower() for v in row.values if pd.notna(v)]
        if 'outlet' in row_vals and 'model' in row_vals:
            table_header_idx = i
            break
    
    if table_header_idx != -1:
        logger.info(f"Found table header at row {table_header_idx}")
        # Process as a simple table
        header_row = df.iloc[table_header_idx]
        df_table = df.iloc[table_header_idx+1:].copy()
        df_table.columns = header_row
        
        # Identify month columns
        for _, row in df_table.iterrows():
            outlet = str(row.get('Outlet', row.get('outlet')))
            model = str(row.get('Model', row.get('model')))
            if not outlet or not model or outlet.lower() in ['total', 'nan'] or model.lower() in ['total', 'nan']:
                continue
                
            for idx, m_name in enumerate(months):
                val = row.get(m_name)
                if pd.notna(val) and str(val).replace('.','').replace('-','').isdigit():
                    year = 2025 if idx < 9 else 2026
                    records.append({
                        "year": year, "month": m_name, "model": model.strip().upper(),
                        "outlet_name": outlet.strip().title(), "outlet_id": None,
                        "dealer_name": None, "dealer_code": None,
                        "pg_target": int(float(val)), "is_active": True
                    })
        
        if records:
            logger.info(f"PG Target Transformation (Table Mode): Extracted {len(records)} records")
            return records

    # Falling back to the "Outlet Block" format
    # Iterate through the dataframe to find outlet blocks
    for i, row in df.iterrows():
        row_str = " ".join(str(val) for val in row.values if pd.notna(val))
        
        # Check if this row indicates a new outlet
        # User format: "pg_target data: for Hosur Road:"
        if 'pg' in row_str.lower() and 'target' in row_str.lower() and 'for' in row_str.lower():
            # Extract outlet name
            parts = row_str.lower().split('for')
            if len(parts) > 1:
                current_outlet = parts[1].strip(':').strip().title()
            continue
            
        # Identify data rows
        model_name = str(row.iloc[0])
        if current_outlet and model_name and model_name.lower() not in ['total', 'sales vol (nos)', '2025', '2026', '2025-26', 'nan', 'model', 'april']:
            # Check if this row has numerical values in month columns
            for idx, month_name in enumerate(months):
                col_idx = idx + 1 # month columns
                if col_idx < len(row):
                    target_val = row.iloc[col_idx]
                    if pd.notna(target_val) and str(target_val).replace('.','').replace('-','').isdigit():
                        year = 2025 if idx < 9 else 2026 # April-Dec 2025, Jan-Mar 2026 base on user data
                        records.append({
                            "year": year,
                            "month": month_name,
                            "model": model_name,
                            "outlet_name": current_outlet,
                            "outlet_id": None,
                            "dealer_name": None,
                            "dealer_code": None,
                            "pg_target": int(float(target_val)),
                            "is_active": True
                        })
                            
    logger.info(f"PG Target Transformation: Extracted {len(records)} records")
    return records


def transform_tkm_target_data(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Transforms TKM Target data which is a MODEL by OUTLET grid.
    """
    records = []
    # Log the columns to help debug extraction
    logger.info(f"TKM Target Input Columns: {df.columns.tolist()}")
    
    # Support for flat columnar format
    flat_cols = [str(c).lower() for c in df.columns]
    if 'tkm_target' in flat_cols and 'month' in flat_cols and 'model' in flat_cols:
        logger.info("TKM Target: Detected flat columnar format. Processing directly.")
        df_flat = df.copy()
        df_flat.columns = [str(c).lower() for c in df_flat.columns]
        
        for _, row in df_flat.iterrows():
            m_name = str(row.get('month', ''))
            model = str(row.get('model', ''))
            target = row.get('tkm_target')
            outlet = str(row.get('outlet_name', row.get('outlet', '')))
            
            if m_name and model and pd.notna(target):
                try:
                    year = int(row.get('year', 2025))
                    records.append({
                        "year": year, "month": m_name.strip().title(), "model": model.strip().upper(),
                        "outlet_name": outlet.strip().title() if outlet else "Unknown",
                        "outlet_id": str(row.get('outlet_id')) if pd.notna(row.get('outlet_id')) else None,
                        "dealer_name": None, "dealer_code": str(row.get('dealer_code')) if pd.notna(row.get('dealer_code')) else None,
                        "tkm_target": int(float(target)), "is_active": True
                    })
                except: continue
        if records:
            logger.info(f"TKM Target: Extracted {len(records)} records from flat format")
            return records

    if not df.empty:
        logger.info(f"TKM Target Input First Row: {df.iloc[0].values}")

    # Find the header row (contains outlet names)
    header_idx = -1
    for i, row in df.iterrows():
        row_vals = [str(val).upper() for val in row.values if pd.notna(val)]
        if 'MODEL' in row_vals or 'MODELS' in row_vals:
            header_idx = i
            break
            
    if header_idx == -1:
        logger.warning("Could not find header row containing 'MODEL' in TKM Target file")
        return []
    
    logger.info(f"Found TKM header at row {header_idx}")
    header_row = df.iloc[header_idx]
    df_data = df.iloc[header_idx+1:].copy()
    df_data.columns = header_row
    
    # Outlets are columns after 'MODEL'
    cols = [str(c) for c in df_data.columns]
    model_col_idx = -1
    for idx, c in enumerate(cols):
        if 'MODEL' in c.upper():
            model_col_idx = idx
            break
    
    if model_col_idx == -1:
        return []
    
    outlet_cols = [c for c in cols[model_col_idx+1:] if c and 'TOTAL' not in c.upper() and 'UNNAMED' not in c.upper().replace(' ','')]
    logger.info(f"Identified TKM Outlet columns: {outlet_cols}")
    
    current_date = datetime.now()
    default_month = current_date.strftime('%B')
    default_year = current_date.year

    for _, row in df_data.iterrows():
        model_name = str(row.iloc[model_col_idx])
        if not model_name or model_name.upper() in ['TOTAL', 'GRAND TOTAL', 'NAN', '']:
            continue
            
        for outlet in outlet_cols:
            val = row.get(outlet)
            if pd.notna(val) and str(val).replace('.','').replace('-','').isdigit():
                records.append({
                    "year": default_year,
                    "month": default_month,
                    "model": model_name.strip().upper(),
                    "outlet_name": str(outlet).strip().title(),
                    "outlet_id": None,
                    "dealer_name": None,
                    "dealer_code": None,
                    "tkm_target": int(float(val)),
                    "is_active": True
                })
                
    logger.info(f"TKM Target Transformation: Extracted {len(records)} records")
    return records
