from pydantic import BaseModel, Field
from typing import Optional, List
import uuid
from datetime import datetime

# ---------------------------
# Region Schemas
# ---------------------------
class RegionCreate(BaseModel):
    region_name: str = Field(..., min_length=1, max_length=255)

class RegionOut(BaseModel):
    region_id: uuid.UUID
    region_name: str
    tenant_id: str

    class Config:
        from_attributes = True

class RegionResponse(BaseModel):
    status: str
    region: RegionOut

# ---------------------------
# Site Schemas
# ---------------------------
class SiteCreate(BaseModel):
    region_id: uuid.UUID
    site_name: str = Field(..., min_length=1, max_length=255)

class SiteOut(BaseModel):
    site_id: uuid.UUID
    site_name: str
    region_id: uuid.UUID
    region_name: Optional[str] = None

    class Config:
        from_attributes = True

class SiteResponse(BaseModel):
    status: str
    site: SiteOut

class SiteListResponse(BaseModel):
    sites: List[SiteOut]

# ---------------------------
# Asset Schemas
# ---------------------------
class AssetOut(BaseModel):
    asset_id: uuid.UUID
    asset_name: str
    asset_type: str
    vendor: str
    model: str
    selected_flag: bool = False
    site_id: Optional[uuid.UUID] = None

    class Config:
        from_attributes = True

class AvailableAssetsResponse(BaseModel):
    available: List[AssetOut]

class AssignedAssetsResponse(BaseModel):
    site_id: uuid.UUID
    assets: List[AssetOut]

class AssetAssignRequest(BaseModel):
    site_id: uuid.UUID
    asset_ids: List[uuid.UUID] = Field(..., min_items=1)

class AssetUnassignRequest(BaseModel):
    site_id: uuid.UUID
    asset_ids: List[uuid.UUID] = Field(..., min_items=1)

class AssetAssignResponse(BaseModel):
    status: str
    assigned: List[uuid.UUID]

class AssetAssignConflictResponse(BaseModel):
    status: str
    message: str
    assigned: List[uuid.UUID]
    failed: List[uuid.UUID]

class AssetUnassignResponse(BaseModel):
    status: str
    unassigned: List[uuid.UUID]

# ---------------------------
# Site Delete Schemas
# ---------------------------
class SiteDeleteConflictResponse(BaseModel):
    status: str
    code: str
    message: str
    dependencies: dict

class SiteForceDeleteResponse(BaseModel):
    status: str
    site_id: uuid.UUID
    unassigned_assets: List[uuid.UUID]
    message: str

# ---------------------------
# Error Schemas
# ---------------------------
class ErrorResponse(BaseModel):
    status: str
    code: str
    message: str

class ValidationErrorResponse(BaseModel):
    status: str = "error"
    code: str = "validation_error"
    message: str
    details: Optional[dict] = None