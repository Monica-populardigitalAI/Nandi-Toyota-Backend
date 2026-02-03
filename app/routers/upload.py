from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional, Dict, Any, List
import pandas as pd
import io
import logging
from app.database import get_db
from app.models import (
    RawEnquiry, RawOrder, RawRetail, RawInvoice,
    ProdEnquiry, ProdOrder, ProdRetail, ProdInvoice,
    SuboutletMapping, Outlets, TargetsPG, TargetsTKM
)
from app.utils import (
    transform_enquiry_data, transform_order_data, 
    transform_retail_data, transform_invoice_data,
    transform_pg_target_data, transform_tkm_target_data
)

router = APIRouter(prefix="/api", tags=["upload"])
logger = logging.getLogger(__name__)

from sqlalchemy.exc import IntegrityError

def upsert_records(db: Session, model, records: list, primary_key_fields: List[str]):
    """Generic upsert logic for SQLAlchemy models with composite PK support and failure resilience"""
    if not records:
        return 0, 0
    
    inserted = 0
    updated = 0
    skipped = 0
    
    # Get valid columns for the model to filter incoming data
    valid_cols = {c.name for c in model.__table__.columns}
    
    for record_dict in records:
        # Filter record_dict to only include valid columns and handle NaN
        filtered_dict = {}
        for k, v in record_dict.items():
            if k in valid_cols:
                # Handle pandas NaN/NaT and string 'nan'/'none'
                if pd.isna(v) or str(v).lower() in ['nan', 'none', 'nat', '<na>']:
                    filtered_dict[k] = None
                else:
                    filtered_dict[k] = v
        
        # Check if all primary key fields are present and valid
        is_valid_pk = True
        for pk in primary_key_fields:
            pk_val = filtered_dict.get(pk)
            if pk_val is None or str(pk_val).strip() == "" or str(pk_val).lower() in ['nan', 'none', 'nat']:
                is_valid_pk = False
                break
        
        if not is_valid_pk:
            continue
            
        # Use a savepoint to handle individual record failures
        savepoint = db.begin_nested()
        try:
            # Build filter for all PK fields
            query = db.query(model)
            for pk in primary_key_fields:
                query = query.filter(getattr(model, pk) == filtered_dict.get(pk))
                
            existing = query.first()
            
            if existing:
                for key, value in filtered_dict.items():
                    setattr(existing, key, value)
                updated += 1
            else:
                db_obj = model(**filtered_dict)
                db.add(db_obj)
                inserted += 1
            
            db.flush() # Validate constraints immediately for this record
            savepoint.commit()
        except IntegrityError:
            savepoint.rollback()
            skipped += 1
            logger.warning(f"Skipping duplicate record in {model.__tablename__}: {filtered_dict.get(primary_key_fields[0])}")
        except Exception as e:
            savepoint.rollback()
            logger.error(f"Unexpected error for record in {model.__tablename__}: {str(e)}")
            continue
            
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Error during final commit for {model.__tablename__}: {str(e)}")
        raise
        
    return inserted, updated


def read_file_to_dataframe(file_content: bytes, filename: str) -> pd.DataFrame:
    """Read Excel or CSV file into pandas DataFrame"""
    try:
        if filename.endswith('.xlsx') or filename.endswith('.xls'):
            return pd.read_excel(io.BytesIO(file_content))
        elif filename.endswith('.csv'):
            try:
                # Try UTF-8 first
                return pd.read_csv(io.BytesIO(file_content))
            except UnicodeDecodeError:
                # Fallback to latin-1
                return pd.read_csv(io.BytesIO(file_content), encoding='latin-1')
        elif filename.endswith('.txt') or filename.endswith('.tsv'):
            return pd.read_csv(io.BytesIO(file_content), sep='\t')
        else:
            raise ValueError(f"Unsupported file format: {filename}")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading file {filename}: {str(e)}")


async def process_enquiry_upload(df: pd.DataFrame, db: Session) -> str:
    df_transformed = transform_enquiry_data(df)
    records = df_transformed.to_dict(orient='records')
    r_ins, r_upd = upsert_records(db, RawEnquiry, records, ['enquiry_no', 'dealer_code'])
    p_ins, p_upd = upsert_records(db, ProdEnquiry, records, ['enquiry_no', 'dealer_code'])
    return f"Raw: {r_ins+r_upd} processed. Prod: {p_ins+p_upd} processed."

async def process_order_upload(df: pd.DataFrame, db: Session) -> str:
    df_transformed = transform_order_data(df)
    records = df_transformed.to_dict(orient='records')
    r_ins, r_upd = upsert_records(db, RawOrder, records, ['order_no', 'dealer_code'])
    p_ins, p_upd = upsert_records(db, ProdOrder, records, ['order_no', 'dealer_code'])
    return f"Raw: {r_ins+r_upd} processed. Prod: {p_ins+p_upd} processed."

async def process_retail_upload(df: pd.DataFrame, db: Session) -> str:
    df_transformed = transform_retail_data(df)
    records = df_transformed.to_dict(orient='records')
    r_ins, r_upd = upsert_records(db, RawRetail, records, ['delivery_note_no', 'dealer_code'])
    p_ins, p_upd = upsert_records(db, ProdRetail, records, ['delivery_note_no', 'dealer_code'])
    return f"Raw: {r_ins+r_upd} processed. Prod: {p_ins+p_upd} processed."

async def process_pg_target_upload(df: pd.DataFrame, db: Session) -> str:
    records = transform_pg_target_data(df)
    count = 0
    for record in records:
        existing = db.query(TargetsPG).filter(
            TargetsPG.year == record['year'],
            TargetsPG.month == record['month'],
            TargetsPG.model == record['model'],
            TargetsPG.outlet == record['outlet']
        ).first()
        
        if existing:
            existing.pg_target = record['pg_target']
        else:
            db.add(TargetsPG(**record))
        count += 1
    db.commit()
    return f"{count} target records processed."

async def process_tkm_target_upload(df: pd.DataFrame, db: Session) -> str:
    records = transform_tkm_target_data(df)
    count = 0
    for record in records:
        existing = db.query(TargetsTKM).filter(
            TargetsTKM.year == record['year'],
            TargetsTKM.month == record['month'],
            TargetsTKM.model == record['model'],
            TargetsTKM.outlet == record['outlet']
        ).first()
        
        if existing:
            existing.tkm_target = record['tkm_target']
        else:
            db.add(TargetsTKM(**record))
        count += 1
    db.commit()
    return f"{count} target records processed."

async def process_outlet_mapping_upload(df: pd.DataFrame, db: Session) -> str:
    records = df.to_dict(orient='records')
    standardized = []
    for r in records:
        standardized.append({
            'suboutlet_id': r.get('Suboutlet ID', r.get('suboutlet_id')),
            'suboutlet_name': r.get('Suboutlet Name', r.get('suboutlet_name')),
            'main_outlet_id': r.get('Main Outlet ID', r.get('main_outlet_id'))
        })
    ins, upd = upsert_records(db, SuboutletMapping, standardized, ['suboutlet_id'])
    return f"{ins+upd} mapping records processed."

async def process_so_mapping_upload(df: pd.DataFrame, db: Session) -> str:
    records = df.to_dict(orient='records')
    ins, upd = upsert_records(db, Outlets, records, ['emp_id'])
    return f"{ins+upd} SO records processed."


@router.post("/upload")
async def upload_data(
    enquiry: UploadFile = File(None),
    order: UploadFile = File(None),
    delivery: UploadFile = File(None),
    pgTarget: UploadFile = File(None),
    tkmTarget: UploadFile = File(None),
    outletMapping: UploadFile = File(None),
    soMapping: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    result = {"status": "success", "details": {}}
    
    try:
        # Disable foreign key checks for the upload transaction
        db.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
        
        if enquiry and enquiry.filename:
            df = read_file_to_dataframe(await enquiry.read(), enquiry.filename)
            result["details"]["enquiry"] = await process_enquiry_upload(df, db)
            
        if order and order.filename:
            df = read_file_to_dataframe(await order.read(), order.filename)
            result["details"]["order"] = await process_order_upload(df, db)
            
        if delivery and delivery.filename:
            df = read_file_to_dataframe(await delivery.read(), delivery.filename)
            result["details"]["delivery"] = await process_retail_upload(df, db)

        if pgTarget and pgTarget.filename:
            df = read_file_to_dataframe(await pgTarget.read(), pgTarget.filename)
            result["details"]["pgTarget"] = await process_pg_target_upload(df, db)

        if tkmTarget and tkmTarget.filename:
            df = read_file_to_dataframe(await tkmTarget.read(), tkmTarget.filename)
            result["details"]["tkmTarget"] = await process_tkm_target_upload(df, db)
            
        if outletMapping and outletMapping.filename:
            df = read_file_to_dataframe(await outletMapping.read(), outletMapping.filename)
            result["details"]["outletMapping"] = await process_outlet_mapping_upload(df, db)
            
        if soMapping and soMapping.filename:
            df = read_file_to_dataframe(await soMapping.read(), soMapping.filename)
            result["details"]["soMapping"] = await process_so_mapping_upload(df, db)
            
        # Re-enable foreign key checks
        db.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))
        
        if not result["details"]:
            raise HTTPException(status_code=400, detail="No files uploaded")
            
        return result
    except Exception as e:
        # Ensure FK checks are re-enabled even on error
        db.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
