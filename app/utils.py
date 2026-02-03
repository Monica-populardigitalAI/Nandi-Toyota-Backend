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
    if pd.isna(val) or val == '' or str(val).strip() == '':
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
        'dealer name': 'dealer_name',
        'enquiry no': 'enquiry_no',
        'ctdms enq. no': 'ctdms_enq_no',
        'ctdms enq no': 'ctdms_enq_no',
        'team': 'team',
        'enquiry date': 'enquiry_date',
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
        'order date': 'order_date',
        'order status': 'order_status',
        'suffix code': 'suffix_code',
        'suffix description': 'suffix_description',
        'ext. color description': 'exterior_color_desc',
        'exterior color description': 'exterior_color_desc',
        'vin number': 'vin_nbr',
        'vin no': 'vin_nbr',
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
        'invoice date': 'invoice_date',
        'delivery date': 'delivery_date',
        'delivery  date': 'delivery_date',  # Handle extra space in Excel
        'delivery note no': 'delivery_note_no',
        
        # Common columns
        'rsbu': 'rsbu',
        'party code': 'party_code',
        'dealer state': 'dealer_state',
        'dealer city': 'dealer_city',
        'customer type': 'customer_type',
    }
    
    # First, clean column names: strip, lowercase, normalize multiple spaces
    df.columns = (df.columns.str.strip()
                            .str.lower()
                            .str.replace(r'\s+', ' ', regex=True))  # Normalize multiple spaces to single space
    
    # Apply mapping
    df = df.rename(columns=column_mapping)
    
    # Final cleanup: replace spaces with underscores for any unmapped columns
    df.columns = df.columns.str.replace(' ', '_').str.replace('.', '')
    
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


def clean_text_columns(df, columns):
    """Clean text columns: strip and uppercase"""
    for col in columns:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.upper()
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
    text_cols = ['model', 'dealer_name', 'source', 'enquiry_no']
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
        
    logger.info(f"Transformed enquiry data: {len(df)} rows")
    logger.info(f"Final columns: {df.columns.tolist()}")
    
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
            
    logger.info(f"Transformed order data: {len(df)} rows")
    return df


def transform_retail_data(df):
    """Transform retail/delivery data with proper column mapping"""
    logger.info("Transforming retail data...")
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
        logger.info("Cleaning sales officer names in retail data...")
        df = clean_sales_officer_column(df, 'sales_officer_name')
    
    # Clean text columns
    text_cols = ['model', 'dealer_display_name', 'vin_nbr']
    df = clean_text_columns(df, text_cols)
    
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
    
    # Calculate delivery lead time
    if 'delivery_lead_time' not in df.columns:
        if 'delivery_date' in df.columns and 'order_date' in df.columns:
            df['delivery_lead_time'] = (df['delivery_date'] - df['order_date']).dt.days
    
    logger.info(f"Transformed retail data: {len(df)} rows")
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
    
    logger.info(f"Transformed invoice data: {len(df)} rows")
    return df


def transform_pg_target_data(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Transforms PG Target data which consists of multiple tables (one per outlet)
    stacked vertically or in a grid.
    """
    records = []
    current_outlet = None
    
    # Financial year months mapping
    months = ["April", "May", "June", "July", "Aug", "Sept", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar"]
    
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
                            "outlet": current_outlet,
                            "pg_target": int(float(target_val)),
                            "is_active": True
                        })
                            
    return records


def transform_tkm_target_data(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Transforms TKM Target data which is a MODEL by OUTLET grid.
    """
    records = []
    
    # Find the header row (contains outlet names)
    header_idx = -1
    for i, row in df.iterrows():
        if any('MODEL' in str(val).upper() for val in row.values):
            header_idx = i
            break
            
    if header_idx == -1:
        return []
        
    df.columns = df.iloc[header_idx]
    df = df.iloc[header_idx+1:]
    
    # Outlets are columns after 'MODEL' and before 'Grand Total'
    outlet_cols = [col for col in df.columns if col not in ['MODEL', 'Grand Total', None] and not pd.isna(col)]
    
    current_date = datetime.now()
    default_month = current_date.strftime('%B')
    default_year = current_date.year

    for _, row in df.iterrows():
        model_name = str(row.get('MODEL'))
        if not model_name or model_name.upper() in ['TOTAL', 'GRAND TOTAL', 'NAN']:
            continue
            
        for outlet in outlet_cols:
            val = row.get(outlet)
            if pd.notna(val) and str(val).replace('.','').isdigit():
                records.append({
                    "year": default_year,
                    "month": default_month,
                    "model": model_name,
                    "outlet": str(outlet),
                    "tkm_target": int(float(val)),
                    "is_active": True
                })
                
    return records
