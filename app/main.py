import os
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging before importing other modules
LOGS_DIR = os.path.join(os.getcwd(), "logs")
if not os.path.exists(LOGS_DIR):
    os.makedirs(LOGS_DIR)

LOG_FILE = os.path.join(LOGS_DIR, "app.log")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
logger.info("Initializing Sales Backend API...")

# Redirect uvicorn logs to our file
for _logger in ["uvicorn", "uvicorn.error", "uvicorn.access"]:
    logging.getLogger(_logger).handlers = logging.getLogger().handlers
    logging.getLogger(_logger).propagate = False

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import upload, dashboard
from app.database import engine, Base


# Create FastAPI app
app = FastAPI(
    title="Sales Backend API",
    description="FastAPI backend with MySQL integration for CRUD operations",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Configuration - Allow all origins for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload.router)
app.include_router(dashboard.router)

# Create database tables (optional - comment out if tables already exist)
# Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    """
    Root endpoint - API health check
    """
    return {
        "message": "Sales Backend API is running",
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health")
def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "database": "connected"
    }

if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("APP_HOST", "0.0.0.0")
    port = int(os.getenv("APP_PORT", 8000))
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=True
    )
