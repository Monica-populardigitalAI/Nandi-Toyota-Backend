
# Configuration for ETL and Application

# Columns containing Person II (Personally Identifiable Information) to be removed
PII_COLUMNS = [
    'customer_name', 'contact_number', 'email', 'address', 
    'pan_no', 'aadhar_no', 'mobile_no', 'phone_no'
]

# Mapping for Main Outlets (Sub-outlet to Main Outlet)
# This will be populated/updated from suboutlet_mapping table
OUTLET_MAPPING = {
    'NANDI - HOSUR ROAD': 'Hosur Road',
    'NANDI-HOSUR ROAD': 'Hosur Road',
    'NANDI BANASWADI': 'Banaswadi',
    'NANDI - BANASWADI': 'Banaswadi',
    'NANDI-BANASWADI': 'Banaswadi',
    'NANDI - KANAKPURA': 'KP Road',
    'NANDI - KANAKAPURA': 'KP Road',
    'NANDI-KANAKPURA': 'KP Road',
    'NANDI-KANAKAPURA': 'KP Road',
    'NANDI QUEENS ROAD': 'Queens Road',
    'NANDI-QUEENS ROAD': 'Queens Road',
    'NANDI - WHITEFIELD': 'Whitefield',
    'NANDI-WHITEFIELD': 'Whitefield',
    'NANDI - BG ROAD': 'BG Road',
    'NANDI-BG ROAD': 'BG Road',
    'NANDI - ANEKAL': 'Anekal',
    'NANDI-ANEKAL': 'Anekal',
    'NANDI - SARJAPURA': 'Sarjapura',
    'NANDI-SARJAPURA': 'Sarjapura',
    'NANDI - RAMANAGARA': 'Ramanagara',
    'NANDI-RAMANAGARA': 'Ramanagara',
    'NANDI - CHINTAMANI': 'Chintamani',
    'NANDI-CHINTAMANI': 'Chintamani',
    'NANDI - ATTIBELE': 'Attibele',
    'NANDI-ATTIBELE': 'Attibele',
    'NANDI - KUBLI': 'Hubli',
    'NANDI-KUBLI': 'Hubli'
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

# Mapping of Outlet names to Outlet IDs
OUTLET_ID_MAPPING = {
    'Hosur Road': 'HR01',
    'BG Road': 'BG02',
    'Whitefield': 'WF03',
    'KP Road': 'KP04',
    'KP Road Rural': 'KPR05',
    'Queens Road': 'QR06',
    'Anekal': 'AN07',
    'Sarjapura': 'SRJ08',
    'RM09': 'RM09', # Wait, RM09 is Ramanagara
    'Ramanagara': 'RM09',
    'Chintamani': 'CH10',
    'Banaswadi': 'BWD11',
    'Attibele': 'AT12'
}

#commit check