from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import products, customers, upload, dashboard
from app.database import engine, Base
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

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
app.include_router(products.router, prefix="/api")
app.include_router(customers.router, prefix="/api")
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
