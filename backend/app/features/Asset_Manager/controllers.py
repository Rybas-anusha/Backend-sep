from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.features.Asset_Manager import schemas, services
from app.core.database import get_db
from app.core.auth import get_current_tenant_id
from typing import List, Union
import uuid

router = APIRouter(prefix="/api", tags=["Asset Manager"])

# ---------------------------
# Region Endpoints
# ---------------------------

@router.post("/regions", response_model=schemas.RegionResponse, status_code=201)
def create_region(
    region_data: schemas.RegionCreate,
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant_id)
):
    """Create a new region"""
    region = services.AssetManagerService.create_region(db, region_data, tenant_id)
    return schemas.RegionResponse(
        status="created",
        region=region
    )

@router.get("/regions", response_model=List[schemas.RegionOut])
def get_regions(
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant_id)
):
    """Get all regions for the current tenant"""
    return services.AssetManagerService.get_regions(db, tenant_id)

# ---------------------------
# Site Endpoints
# ---------------------------

@router.post("/sites", response_model=schemas.SiteResponse, status_code=201)
def create_site(
    site_data: schemas.SiteCreate,
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant_id)
):
    """Create a new site under a region"""
    site = services.AssetManagerService.create_site(db, site_data, tenant_id)
    return schemas.SiteResponse(
        status="created",
        site=site
    )

@router.get("/sites", response_model=schemas.SiteListResponse)
def get_sites(
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant_id)
):
    """Get all sites for the current tenant"""
    sites = services.AssetManagerService.get_sites(db, tenant_id)
    return schemas.SiteListResponse(sites=sites)

@router.delete("/sites/{site_id}", response_model=Union[schemas.SiteDeleteConflictResponse, schemas.SiteForceDeleteResponse])
def delete_site(
    site_id: uuid.UUID,
    force: bool = Query(False, description="Force delete even if site has assigned assets"),
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant_id)
):
    """Delete a site with optional force mode"""
    result = services.AssetManagerService.delete_site(db, site_id, tenant_id, force)
    
    if isinstance(result, schemas.SiteDeleteConflictResponse):
        raise HTTPException(status_code=409, detail=result.dict())
    
    return result

# ---------------------------
# Asset Endpoints
# ---------------------------

@router.get("/assets/available", response_model=schemas.AvailableAssetsResponse)
def get_available_assets(
    site_id: uuid.UUID = Query(None, description="Site ID for context (optional)"),
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant_id)
):
    """Get all available (unassigned) assets for the current tenant"""
    assets = services.AssetManagerService.get_available_assets(db, tenant_id)
    return schemas.AvailableAssetsResponse(available=assets)

@router.get("/assets", response_model=schemas.AssignedAssetsResponse)
def get_site_assets(
    site_id: uuid.UUID = Query(..., description="Site ID to get assets for"),
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant_id)
):
    """Get all assets assigned to a specific site"""
    assets = services.AssetManagerService.get_site_assets(db, site_id, tenant_id)
    return schemas.AssignedAssetsResponse(site_id=site_id, assets=assets)

@router.post("/assets/select", response_model=Union[schemas.AssetAssignResponse, schemas.AssetAssignConflictResponse])
def assign_assets(
    assign_data: schemas.AssetAssignRequest,
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant_id)
):
    """Assign assets to a site"""
    assigned, failed = services.AssetManagerService.assign_assets(db, assign_data, tenant_id)
    
    if failed:
        return schemas.AssetAssignConflictResponse(
            status="partial_conflict",
            message="Some assets were already assigned",
            assigned=assigned,
            failed=failed
        )
    else:
        return schemas.AssetAssignResponse(
            status="assigned",
            assigned=assigned
        )

@router.post("/assets/unassign", response_model=schemas.AssetUnassignResponse)
def unassign_assets(
    unassign_data: schemas.AssetUnassignRequest,
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant_id)
):
    """Unassign assets from a site"""
    unassigned = services.AssetManagerService.unassign_assets(db, unassign_data, tenant_id)
    return schemas.AssetUnassignResponse(
        status="unassigned",
        unassigned=unassigned
    )