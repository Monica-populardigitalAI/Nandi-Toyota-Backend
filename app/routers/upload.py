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
        logger.info(f"No records to process for {model.__tablename__}")
        return 0, 0, 0
    
    total = len(records)
    inserted = 0
    updated = 0
    skipped = 0
    
    logger.info(f"Starting upsert for {model.__tablename__} with {total} records")
    
    # Get valid columns for the model to filter incoming data
    valid_cols = {c.name for c in model.__table__.columns}
    
    # Batch optimization: Fetch existing records based on PKs
    # We'll process in chunks of 500 to avoid too large IN clauses
    chunk_size = 500
    for i in range(0, total, chunk_size):
        batch = records[i:i+chunk_size]
        
        # Prepare filtered records for this batch
        batch_to_process = []
        for j, record_dict in enumerate(batch):
            global_idx = i + j
            filtered_dict = {}
            for k, v in record_dict.items():
                if k in valid_cols:
                    if pd.isna(v) or str(v).lower() in ['nan', 'none', 'nat', '<na>']:
                        filtered_dict[k] = None
                    else:
                        filtered_dict[k] = v
            
            is_valid_pk = True
            missing_pks = []
            for pk in primary_key_fields:
                pk_val = filtered_dict.get(pk)
                if pk_val is None or str(pk_val).strip() == "" or str(pk_val).lower() in ['nan', 'none', 'nat']:
                    is_valid_pk = False
                    missing_pks.append(pk)
            
            if not is_valid_pk:
                if global_idx < 5:
                    logger.warning(f"Skipping record {global_idx} in {model.__tablename__}: missing PK fields {missing_pks}")
                skipped += 1
                continue
            
            batch_to_process.append((global_idx, filtered_dict))
            if global_idx < 3:
                logger.info(f"Sample record to process for {model.__tablename__}: {filtered_dict}")

        if not batch_to_process:
            continue

        # Use savepoint for the whole batch
        savepoint = db.begin_nested()
        try:
            batch_inserted = 0
            batch_updated = 0
            for global_idx, filtered_dict in batch_to_process:
                query = db.query(model)
                for pk in primary_key_fields:
                    query = query.filter(getattr(model, pk) == filtered_dict.get(pk))
                    
                existing = query.first()
                if existing:
                    for key, value in filtered_dict.items():
                        setattr(existing, key, value)
                    batch_updated += 1
                else:
                    db_obj = model(**filtered_dict)
                    db.add(db_obj)
                    batch_inserted += 1
            
            db.flush()
            savepoint.commit()
            inserted += batch_inserted
            updated += batch_updated
        except Exception as e:
            savepoint.rollback()
            # If batch fails, try one-by-one to save valid ones (resilience)
            logger.warning(f"Batch failed for {model.__tablename__}: {str(e)[:200]}. Falling back to individual processing")
            for global_idx, filtered_dict in batch_to_process:
                inner_savepoint = db.begin_nested()
                try:
                    query = db.query(model)
                    for pk in primary_key_fields:
                        query = query.filter(getattr(model, pk) == filtered_dict.get(pk))
                    existing = query.first()
                    
                    if existing:
                        for key, value in filtered_dict.items():
                            setattr(existing, key, value)
                        db.flush()
                        updated += 1
                    else:
                        db.add(model(**filtered_dict))
                        db.flush()
                        inserted += 1
                    inner_savepoint.commit()
                except Exception as inner_e:
                    inner_savepoint.rollback()
                    if skipped < 5:
                        logger.error(f"Row {global_idx} perm-failed in {model.__tablename__}: {str(inner_e)[:150]}")
                    skipped += 1
            
    # Just flush to ensure data is written to DB, but don't commit yet
    db.flush()
    logger.info(f"Finished upsert for {model.__tablename__}: {inserted} inserted, {updated} updated, {skipped} skipped (due to missing PKs or errors) out of {total}")
    return inserted, updated, skipped


def read_file_to_dataframe(file_content: bytes, filename: str) -> pd.DataFrame:
    """Read Excel or CSV file into pandas DataFrame"""
    logger.info(f"Reading file: {filename}")
    try:
        if filename.endswith('.xlsx') or filename.endswith('.xls'):
            # Load the workbook to see sheet names if needed
            xl = pd.ExcelFile(io.BytesIO(file_content))
            logger.info(f"Sheets found in {filename}: {xl.sheet_names}")
            
            # Find the first sheet that is not empty
            df = None
            for sheet_name in xl.sheet_names:
                temp_df = xl.parse(sheet_name)
                if not temp_df.empty and len(temp_df.columns) > 1:
                    df = temp_df
                    logger.info(f"Read {len(df)} rows from sheet: {sheet_name}")
                    break
            
            if df is None:
                logger.warning(f"No valid data found in any sheet of {filename}")
                return pd.DataFrame()
            return df
        elif filename.endswith('.csv'):
            try:
                # Try UTF-8 first
                df = pd.read_csv(io.BytesIO(file_content))
                logger.info(f"Read {len(df)} rows from CSV (UTF-8)")
                return df
            except UnicodeDecodeError:
                # Fallback to latin-1
                df = pd.read_csv(io.BytesIO(file_content), encoding='latin-1')
                logger.info(f"Read {len(df)} rows from CSV (latin-1)")
                return df
        elif filename.endswith('.txt') or filename.endswith('.tsv'):
            df = pd.read_csv(io.BytesIO(file_content), sep='\t')
            logger.info(f"Read {len(df)} rows from Text/TSV")
            return df
        else:
            raise ValueError(f"Unsupported file format: {filename}")
    except Exception as e:
        logger.error(f"Error reading file {filename}: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Error reading file {filename}: {str(e)}")


async def process_enquiry_upload(df: pd.DataFrame, db: Session) -> dict:
    df_transformed = transform_enquiry_data(df)
    records = df_transformed.to_dict(orient='records')
    r_ins, r_upd, r_skp = upsert_records(db, RawEnquiry, records, ['enquiry_no', 'dealer_code'])
    p_ins, p_upd, p_skp = upsert_records(db, ProdEnquiry, records, ['enquiry_no', 'dealer_code'])
    return f"Raw: Inserted {r_ins}, Updated {r_upd}, Skipped {r_skp}. Prod: Inserted {p_ins}, Updated {p_upd}, Skipped {p_skp}"

async def process_order_upload(df: pd.DataFrame, db: Session) -> dict:
    df_transformed = transform_order_data(df)
    records = df_transformed.to_dict(orient='records')
    r_ins, r_upd, r_skp = upsert_records(db, RawOrder, records, ['order_no', 'dealer_code'])
    p_ins, p_upd, p_skp = upsert_records(db, ProdOrder, records, ['order_no', 'dealer_code'])
    return f"Raw: Inserted {r_ins}, Updated {r_upd}, Skipped {r_skp}. Prod: Inserted {p_ins}, Updated {p_upd}, Skipped {p_skp}"

async def process_retail_upload(df: pd.DataFrame, db: Session) -> dict:
    df_transformed = transform_retail_data(df)
    records = df_transformed.to_dict(orient='records')
    r_ins, r_upd, r_skp = upsert_records(db, RawRetail, records, ['delivery_note_no', 'dealer_code'])
    p_ins, p_upd, p_skp = upsert_records(db, ProdRetail, records, ['composite_dealer_code_delivery_note_no'])
    return f"Raw: Inserted {r_ins}, Updated {r_upd}, Skipped {r_skp}. Prod: Inserted {p_ins}, Updated {p_upd}, Skipped {p_skp}"

async def process_pg_target_upload(df: pd.DataFrame, db: Session) -> dict:
    records = transform_pg_target_data(df)
    # Use business keys to identify unique records
    unique_keys = ['year', 'month', 'model', 'outlet_name']
    ins, upd, skp = upsert_records(db, TargetsPG, records, unique_keys)
    # Return string to match frontend expectation and prevent crash
    return f"Inserted: {ins}, Updated: {upd}, Skipped: {skp}"

async def process_tkm_target_upload(df: pd.DataFrame, db: Session) -> dict:
    records = transform_tkm_target_data(df)
    unique_keys = ['year', 'month', 'model', 'outlet_name']
    ins, upd, skp = upsert_records(db, TargetsTKM, records, unique_keys)
    return f"Inserted: {ins}, Updated: {upd}, Skipped: {skp}"

async def process_outlet_mapping_upload(df: pd.DataFrame, db: Session) -> dict:
    records = df.to_dict(orient='records')
    standardized = []
    for r in records:
        standardized.append({
            'suboutlet_id': r.get('Suboutlet ID', r.get('suboutlet_id')),
            'suboutlet_name': r.get('Suboutlet Name', r.get('suboutlet_name')),
            'main_outlet_id': r.get('Main Outlet ID', r.get('main_outlet_id'))
        })
    ins, upd, skp = upsert_records(db, SuboutletMapping, standardized, ['suboutlet_id'])
    return f"Inserted: {ins}, Updated: {upd}, Skipped: {skp}"

async def process_so_mapping_upload(df: pd.DataFrame, db: Session) -> dict:
    records = df.to_dict(orient='records')
    ins, upd, skp = upsert_records(db, Outlets, records, ['emp_id'])
    return f"Inserted: {ins}, Updated: {upd}, Skipped: {skp}"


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
    
    # Aggressive logging for debugging
    files_received = []
    if enquiry: files_received.append(f"enquiry:{enquiry.filename}")
    if order: files_received.append(f"order:{order.filename}")
    if delivery: files_received.append(f"delivery:{delivery.filename}")
    if pgTarget: files_received.append(f"pgTarget:{pgTarget.filename}")
    if tkmTarget: files_received.append(f"tkmTarget:{tkmTarget.filename}")
    
    logger.info(f"UPLOAD REQUEST RECEIVED. Files: {', '.join(files_received) if files_received else 'NONE'}")
    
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
            logger.info(f"Processing delivery file: {delivery.filename}")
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
        db.commit()
        logger.info(f"Committed transaction for upload. Details: {result['details']}")
        
        if not result["details"]:
            raise HTTPException(status_code=400, detail="No files uploaded")
            
        logger.info(f"Upload completed successfully: {result['details']}")
        return result
    except Exception as e:
        # Ensure FK checks are re-enabled even on error
        try:
            db.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))
            db.commit()
        except:
            pass
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
