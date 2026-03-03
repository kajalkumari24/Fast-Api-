"""
FastAPI Application Entry Point
Personality Analyzer API
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import create_tables
from app.routes import user_routes, analysis_routes


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler
    - Runs on startup: create database tables
    - Runs on shutdown: cleanup
    """
    # Startup
    print("Starting up Personality Analyzer API...")
    await create_tables()
    print("Database tables created successfully!")
    
    yield
    
    # Shutdown
    print("Shutting down Personality Analyzer API...")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    ## Personality Analyzer API
    
    A FastAPI-based REST API that analyzes text to determine personality traits using the Big Five personality model.
    
    ### Features:
    - User authentication with JWT
    - Resume PDF upload and text extraction
    - NLP-based personality analysis
    - Big Five personality trait scoring
    - Job role recommendations
    
    ### Authentication:
    Most endpoints require JWT authentication. 
    Register a user and login to get access token.
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(user_routes.router)
app.include_router(analysis_routes.router)


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint - API information
    """
    return {
        "message": "Welcome to Personality Analyzer API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "endpoints": {
            "authentication": "/api/auth",
            "analysis": "/api"
        }
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION
    }
