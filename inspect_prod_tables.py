from sqlalchemy import create_engine, inspect
from app.database import SQLALCHEMY_DATABASE_URL
import sys

# Ensure UTF-8 encoding for output
sys.stdout.reconfigure(encoding='utf-8')

try:
    engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={'ssl': {'rejectUnauthorized': False}})
    inspector = inspect(engine)
    
    # Tables to inspect
    target_tables = ['prod_enquiry', 'prod_order', 'prod_retail']
    
    available_tables = inspector.get_table_names()
    
    for table in target_tables:
        print(f"\n--- {table} ---")
        if table in available_tables:
            columns = inspector.get_columns(table)
            # Print column name and type for defining models
            for col in columns:
                print(f"{col['name']}: {col['type']}")
        else:
            print(f"Table '{table}' NOT FOUND in database.")

except Exception as e:
    print(f"Error: {e}")
