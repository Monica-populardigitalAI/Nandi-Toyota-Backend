# Data Upload API - Summary

## ✅ Implementation Complete

I've successfully created the `/api/upload` endpoint for uploading Excel/CSV files to your database.

### 📋 Features

1. **File Upload Support**
   - Excel files (`.xlsx`, `.xls`)
   - CSV files (`.csv`)
   - Tab-separated files (`.txt`, `.tsv`)

2. **Data Types Supported**
   - **enquiry** → `raw_enquiry` table
   - **order** → `raw_order` table
   - **delivery** → `raw_retail` table
   - **outletMapping** → `suboutlet_mapping` table
   - **soMapping** → `outlets` table
   - **outletTargets** → `targets_pg` / `targets_tkm` tables

3. **Smart Duplicate Handling & Validation**
   - **Enquiry**: Updates existing records based on `enquiry_no`
   - **Order**: Updates existing records based on `(dealer_code, dealer_display_name, order_no)`
   - **Delivery**: Updates existing records based on `vin_nbr`
   - **Outlet Mapping**: Updates existing records based on `suboutlet_id`. Skips rows with missing IDs names.
   - **SO Mapping**: Updates existing records based on `emp_id`. Skips rows with missing IDs.
   - **Targets**: Updates existing records based on `(month, year)`. Skips rows with missing date info.

### 🚀 How to Use

#### Via Swagger UI
1. Start your server: `python -m uvicorn app.main:app --reload`
2. Open browser: `http://localhost:8000/docs`
3. Find the `/api/upload` endpoint
4. Click "Try it out"
5. Upload one or more Excel/CSV files
6. Click "Execute"

#### Via Code (JavaScript/TypeScript)
```javascript
const formData = new FormData();
formData.append('enquiry', enquiryFile);
formData.append('order', orderFile);
// ... add other files as needed

const response = await fetch('http://localhost:8000/api/upload', {
  method: 'POST',
  body: formData
});

const result = await response.json();
console.log(result);
```

#### Via cURL
```bash
curl -X POST "http://localhost:8000/api/upload" \
  -F "enquiry=@/path/to/enquiry.xlsx" \
  -F "order=@/path/to/order.xlsx"
```

### 📊 Response Format

```json
{
  "status": "success",
  "message": "Data uploaded successfully",
  "details": {
    "enquiry": "150 records processed (inserted/updated)",
    "order": "200 records inserted",
    "delivery": "180 records inserted"
  }
}
```

### 🔧 Column Mapping

The API expects specific column names in your Excel/CSV files:

#### Enquiry File
- Dealer Group, Dealer Group Code, Dealer Code, Dealer Name
- Enquiry No, CTDMS Enq No, Team, Enquiry Date
- Demand Structure, Purpose, Mode, Source
- Model, Suffix, Ext Color, Int Color, Qty, Fuel Type
- Competitor Model Considered, Enq Age, No of Follow Ups
- Duration Since Not Followed Up, Test Drive Given, Test Drive Date
- Last Follow Up Date, Sales Officer, Status, Reason for Dropped
- Enquiry Age Days, Enquiry Normalized SO

#### Order File
- Dealer Code, Dealer Display Name, Order No, Order Date, Order Status
- Model, Suffix Code, Suffix Description, Ext Color Description
- VIN Number, Customer Code, Customer Name
- Institutional Enquiry Type, Institutional Group Type, Organization Name
- Institutional Group Category, New Organization Name
- Team Leader, Sales Officer, Received Amount
- Interior Color Code, Interior Color Name, Cosmos Interior Color Code
- Enquiry No, Ext Clr Cd, Ext Clr Dsc, Order ID, Outlet, Sales Officer Name

#### Delivery File (Retail)
- All order fields plus:
- RSBU, Dealer Group Code, Dealer Group Name, Party Code
- Dealer State, Dealer City, Customer Type
- VIN Nbr, Invoice No, Invoice Date, Delivery Note No, Delivery Date
- Initial Likely Delivery Date, Last Committed Delivery Date
- Delivery Status, Reason for Deviation
- Insurance Company Name, Financier Name, Delivery Lead Time
- Sub Category 1, Organisation Name, Sub Category 2
- DSA DMA, Billing Description, Order FIFO, Vehicle FIFO
- Occupation, Lease Company Name, Lease Type, Classification
- Rural Urban, ICROP Enquiry Nbr, Exterior Color Desc, Exterior Color Cd
- Delivery Normalized SO

### ⚠️ Important Notes

1. **All files are optional** - Upload only what you need
2. **Duplicate handling** - Enquiry records are updated if they exist, others may throw errors on duplicates
3. **Date formats** - Automatically parsed from common formats
4. **Empty values** - Handled gracefully (set to NULL)
5. **Error handling** - Individual row errors are logged but don't stop the entire upload

### 🔒 Database Connection

Connected to: `popular-inhouse-do-user-15997041-0.c.db.ondigitalocean.com:25060/Nandi-Toyota`
SSL: Enabled

### 📦 Dependencies Added
- `pandas==2.0.3` - Data processing
- `openpyxl==3.1.2` - Excel file support
- `python-multipart==0.0.6` - File upload support
