from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import Base, engine
from app.features.auth.controllers import router as auth_router  # import router
from app.features.Asset_Manager.controllers import router as asset_manager_router  # import asset manager router

# Import all models to ensure they are registered with Base
from app.features.auth.models import User, Organization
from app.features.Asset_Manager.models import RegionSite, MetaAsset, AssetAllocationHistory

# Create FastAPI app instance first
app = FastAPI(title="Cost Analytics Platform")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # frontend URL
    allow_credentials=True,
    allow_methods=["*"],   # or ["GET", "POST"]
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(asset_manager_router)

# Create tables
Base.metadata.create_all(bind=engine)
