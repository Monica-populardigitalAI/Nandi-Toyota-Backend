
# Configuration for ETL and Application

# Columns containing Person II (Personally Identifiable Information) to be removed
PII_COLUMNS = [
    'customer_name', 'contact_number', 'email', 'address', 
    'pan_no', 'aadhar_no', 'mobile_no', 'phone_no'
]

# Mapping for Main Outlets (Sub-outlet to Main Outlet)
# This will be populated/updated from suboutlet_mapping table
OUTLET_MAPPING = {
    # Defaults
    'NANDI - HOSUR ROAD': 'NANDI - HOSUR ROAD',
    'NANDI - BANASWADI': 'NANDI - BANASWADI',
    'NANDI - KANAKAPURA': 'NANDI - KANAKAPURA',
    'NANDI - KUBLI': 'NANDI - KUBLI'
}

# Paths for data files (if needed for local processing, though API uses uploads)
DATA_PATHS = {
    'enquiry': 'data/enquiry.xlsx',
    'order': 'data/order.xlsx',
    'retail': 'data/retail.xlsx',
    'invoice': 'data/invoice.csv',
    'outlets': 'data/outlets.xlsx',
    'suboutlet_mapping': 'data/suboutlet_mapping.csv'
}

#commit check