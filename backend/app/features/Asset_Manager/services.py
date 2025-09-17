from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.features.Asset_Manager import models, schemas
from typing import List, Tuple
import uuid
from datetime import datetime
from fastapi import HTTPException, status

class AssetManagerService:
    
    @staticmethod
    def create_region(db: Session, region_data: schemas.RegionCreate, tenant_id: str) -> schemas.RegionOut:
        if not tenant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "status": "error",
                    "code": "missing_tenant",
                    "message": "Tenant ID is required"
                }
            )

        # Check for duplicate
        existing_region = db.query(models.RegionSite).filter(
            and_(
                models.RegionSite.tenant_id == tenant_id,
                models.RegionSite.region_name == region_data.region_name,
                models.RegionSite.is_active == True,
                models.RegionSite.site_id.is_(None)
            )
        ).first()

        if existing_region:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "status": "error",
                    "code": "region_exists",
                    "message": f"Region '{region_data.region_name}' already exists"
                }
            )

        # Create new region
        region_id = uuid.uuid4()
        db_region = models.RegionSite(
            tenant_id=tenant_id,
            region_id=region_id,
            region_name=region_data.region_name,
            site_id=None,
            site_name=None,
            is_active=True,
            created_at=datetime.utcnow()
        )

        try:
            db.add(db_region)
            db.commit()          # ✅ commit once
            db.refresh(db_region) # ✅ refresh to get persisted values
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={
                    "status": "error",
                    "code": "region_creation_failed",
                    "message": str(e)
                }
            )

        return schemas.RegionOut(
            region_id=db_region.region_id,
            region_name=db_region.region_name,
            tenant_id=db_region.tenant_id
        )

    
    @staticmethod
    def create_site(db: Session, site_data: schemas.SiteCreate, tenant_id: str) -> schemas.SiteOut:
        """Create a new site under a region with proper transaction handling"""
        if not tenant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "status": "error",
                    "code": "missing_tenant",
                    "message": "Tenant ID is required"
                }
            )
        
        try:
            with db.begin():
                # Validate region exists and belongs to tenant
                region = db.query(models.RegionSite).filter(
                    and_(
                        models.RegionSite.tenant_id == tenant_id,
                        models.RegionSite.region_id == site_data.region_id,
                        models.RegionSite.is_active == True,
                        models.RegionSite.site_id.is_(None)
                    )
                ).first()
                
                if not region:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail={
                            "status": "error",
                            "code": "region_not_found",
                            "message": "Region not found or no longer exists"
                        }
                    )
                
                # Check for duplicate site name within region
                existing_site = db.query(models.RegionSite).filter(
                    and_(
                        models.RegionSite.tenant_id == tenant_id,
                        models.RegionSite.region_id == site_data.region_id,
                        models.RegionSite.site_name == site_data.site_name,
                        models.RegionSite.is_active == True,
                        models.RegionSite.site_id.isnot(None)
                    )
                ).first()
                
                if existing_site:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail={
                            "status": "error",
                            "code": "site_exists",
                            "message": f"Site '{site_data.site_name}' already exists in this region"
                        }
                    )
                
                site_id = uuid.uuid4()
                db_site = models.RegionSite(
                    tenant_id=tenant_id,
                    region_id=site_data.region_id,
                    region_name=region.region_name,
                    site_id=site_id,
                    site_name=site_data.site_name,
                    is_active=True,
                    created_at=datetime.utcnow()
                )
                
                db.add(db_site)
                db.flush()
                
                return schemas.SiteOut(
                    site_id=db_site.site_id,
                    site_name=db_site.site_name,
                    region_id=db_site.region_id,
                    region_name=db_site.region_name
                )
                
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={
                    "status": "error",
                    "code": "site_creation_failed",
                    "message": str(e)
                }
            )
    
    @staticmethod
    def get_sites(db: Session, tenant_id: str) -> List[schemas.SiteOut]:
        """Get all active sites for a tenant"""
        if not tenant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "status": "error",
                    "code": "missing_tenant",
                    "message": "Tenant ID is required"
                }
            )
        
        sites = db.query(models.RegionSite).filter(
            and_(
                models.RegionSite.tenant_id == tenant_id,
                models.RegionSite.is_active == True,
                models.RegionSite.site_id.isnot(None)
            )
        ).all()
        
        return [
            schemas.SiteOut(
                site_id=site.site_id,
                site_name=site.site_name,
                region_id=site.region_id,
                region_name=site.region_name
            )
            for site in sites
        ]
    
    @staticmethod
    def get_available_assets(db: Session, tenant_id: str) -> List[schemas.AssetOut]:
        """Get all unassigned assets for a tenant"""
        if not tenant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "status": "error",
                    "code": "missing_tenant",
                    "message": "Tenant ID is required"
                }
            )
        
        assets = db.query(models.MetaAsset).filter(
            and_(
                models.MetaAsset.tenant_id == tenant_id,
                models.MetaAsset.site_id.is_(None),
                models.MetaAsset.is_active == True
            )
        ).all()
        
        return [
            schemas.AssetOut(
                asset_id=asset.asset_id,
                asset_name=asset.asset_name,
                asset_type=asset.asset_type,
                vendor=asset.vendor,
                model=asset.model,
                selected_flag=asset.selected_flag,
                site_id=asset.site_id
            )
            for asset in assets
        ]
    
    @staticmethod
    def get_site_assets(db: Session, site_id: uuid.UUID, tenant_id: str) -> List[schemas.AssetOut]:
        """Get all assets assigned to a specific site"""
        if not tenant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "status": "error",
                    "code": "missing_tenant",
                    "message": "Tenant ID is required"
                }
            )
        
        # Validate site belongs to tenant
        site = db.query(models.RegionSite).filter(
            and_(
                models.RegionSite.tenant_id == tenant_id,
                models.RegionSite.site_id == site_id,
                models.RegionSite.is_active == True
            )
        ).first()
        
        if not site:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "status": "error",
                    "code": "site_not_found",
                    "message": "Site not found"
                }
            )
        
        assets = db.query(models.MetaAsset).filter(
            and_(
                models.MetaAsset.tenant_id == tenant_id,
                models.MetaAsset.site_id == site_id,
                models.MetaAsset.is_active == True
            )
        ).all()
        
        return [
            schemas.AssetOut(
                asset_id=asset.asset_id,
                asset_name=asset.asset_name,
                asset_type=asset.asset_type,
                vendor=asset.vendor,
                model=asset.model,
                selected_flag=asset.selected_flag,
                site_id=asset.site_id
            )
            for asset in assets
        ]
    
    @staticmethod
    def assign_assets(db: Session, assign_data: schemas.AssetAssignRequest, tenant_id: str) -> Tuple[List[uuid.UUID], List[uuid.UUID]]:
        """Assign assets to a site with conflict handling and proper transaction management"""
        if not tenant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "status": "error",
                    "code": "missing_tenant",
                    "message": "Tenant ID is required"
                }
            )
        
        try:
            with db.begin():
                # Validate site exists and belongs to tenant
                site = db.query(models.RegionSite).filter(
                    and_(
                        models.RegionSite.tenant_id == tenant_id,
                        models.RegionSite.site_id == assign_data.site_id,
                        models.RegionSite.is_active == True
                    )
                ).first()
                
                if not site:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail={
                            "status": "error",
                            "code": "site_not_found",
                            "message": "Site not found"
                        }
                    )
                
                assigned_assets = []
                failed_assets = []
                
                for asset_id in assign_data.asset_ids:
                    # Atomic update with conflict detection
                    result = db.query(models.MetaAsset).filter(
                        and_(
                            models.MetaAsset.tenant_id == tenant_id,
                            models.MetaAsset.asset_id == asset_id,
                            models.MetaAsset.site_id.is_(None),
                            models.MetaAsset.is_active == True
                        )
                    ).update({
                        'site_id': assign_data.site_id,
                        'selected_flag': True,
                        'updated_at': datetime.utcnow()
                    })
                    
                    if result == 1:
                        assigned_assets.append(asset_id)
                        
                        # Record allocation history
                        history = models.AssetAllocationHistory(
                            tenant_id=tenant_id,
                            asset_id=asset_id,
                            old_site_id=None,
                            new_site_id=assign_data.site_id,
                            action='assigned',
                            created_at=datetime.utcnow()
                        )
                        db.add(history)
                    else:
                        failed_assets.append(asset_id)
                
                db.flush()
                return assigned_assets, failed_assets
                
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={
                    "status": "error",
                    "code": "asset_assignment_failed",
                    "message": str(e)
                }
            )
    
    @staticmethod
    def unassign_assets(db: Session, unassign_data: schemas.AssetUnassignRequest, tenant_id: str) -> List[uuid.UUID]:
        """Unassign assets from a site with proper transaction handling"""
        if not tenant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "status": "error",
                    "code": "missing_tenant",
                    "message": "Tenant ID is required"
                }
            )
        
        try:
            with db.begin():
                # Validate site exists and belongs to tenant
                site = db.query(models.RegionSite).filter(
                    and_(
                        models.RegionSite.tenant_id == tenant_id,
                        models.RegionSite.site_id == unassign_data.site_id,
                        models.RegionSite.is_active == True
                    )
                ).first()
                
                if not site:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail={
                            "status": "error",
                            "code": "site_not_found",
                            "message": "Site not found"
                        }
                    )
                
                unassigned_assets = []
                
                for asset_id in unassign_data.asset_ids:
                    result = db.query(models.MetaAsset).filter(
                        and_(
                            models.MetaAsset.tenant_id == tenant_id,
                            models.MetaAsset.asset_id == asset_id,
                            models.MetaAsset.site_id == unassign_data.site_id,
                            models.MetaAsset.is_active == True
                        )
                    ).update({
                        'site_id': None,
                        'selected_flag': False,
                        'updated_at': datetime.utcnow(),
                        'unassigned_at': datetime.utcnow()
                    })
                    
                    if result == 1:
                        unassigned_assets.append(asset_id)
                        
                        # Record allocation history
                        history = models.AssetAllocationHistory(
                            tenant_id=tenant_id,
                            asset_id=asset_id,
                            old_site_id=unassign_data.site_id,
                            new_site_id=None,
                            action='unassigned',
                            created_at=datetime.utcnow()
                        )
                        db.add(history)
                
                db.flush()
                return unassigned_assets
                
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={
                    "status": "error",
                    "code": "asset_unassignment_failed",
                    "message": str(e)
                }
            )
    
    @staticmethod
    def delete_site(db: Session, site_id: uuid.UUID, tenant_id: str, force: bool = False) -> schemas.SiteDeleteConflictResponse | schemas.SiteForceDeleteResponse:
        """Delete a site with optional force mode and proper transaction handling"""
        if not tenant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "status": "error",
                    "code": "missing_tenant",
                    "message": "Tenant ID is required"
                }
            )
        
        # Check if site exists and belongs to tenant
        site = db.query(models.RegionSite).filter(
            and_(
                models.RegionSite.tenant_id == tenant_id,
                models.RegionSite.site_id == site_id,
                models.RegionSite.is_active == True
            )
        ).first()
        
        if not site:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "status": "error",
                    "code": "site_not_found",
                    "message": "Site not found"
                }
            )
        
        # Check for assigned assets
        assigned_assets = db.query(models.MetaAsset).filter(
            and_(
                models.MetaAsset.tenant_id == tenant_id,
                models.MetaAsset.site_id == site_id,
                models.MetaAsset.selected_flag == True,
                models.MetaAsset.is_active == True
            )
        ).all()
        
        if assigned_assets and not force:
            # Return conflict response
            asset_ids = [str(asset.asset_id) for asset in assigned_assets]
            return schemas.SiteDeleteConflictResponse(
                status="conflict",
                code="site_in_use",
                message=f"Site has {len(assigned_assets)} assigned assets. Unassign them or use force delete to proceed.",
                dependencies={
                    "meta_asset_count": len(assigned_assets),
                    "asset_ids": asset_ids
                }
            )
        
        try:
            with db.begin():
                unassigned_asset_ids = []
                
                if force and assigned_assets:
                    # Unassign all assets
                    for asset in assigned_assets:
                        db.query(models.MetaAsset).filter(
                            and_(
                                models.MetaAsset.tenant_id == tenant_id,
                                models.MetaAsset.id == asset.id
                            )
                        ).update({
                            'site_id': None,
                            'selected_flag': False,
                            'updated_at': datetime.utcnow(),
                            'unassigned_at': datetime.utcnow()
                        })
                        
                        unassigned_asset_ids.append(asset.asset_id)
                        
                        # Record allocation history
                        history = models.AssetAllocationHistory(
                            tenant_id=tenant_id,
                            asset_id=asset.asset_id,
                            old_site_id=site_id,
                            new_site_id=None,
                            action='unassigned',
                            created_at=datetime.utcnow()
                        )
                        db.add(history)
                
                # Deactivate site
                db.query(models.RegionSite).filter(
                    and_(
                        models.RegionSite.tenant_id == tenant_id,
                        models.RegionSite.site_id == site_id
                    )
                ).update({
                    'is_active': False,
                    'deleted_at': datetime.utcnow(),
                    'updated_at': datetime.utcnow()
                })
                
                db.flush()
                
                if force:
                    return schemas.SiteForceDeleteResponse(
                        status="force_deleted",
                        site_id=site_id,
                        unassigned_assets=unassigned_asset_ids,
                        message="Site deleted and assets unassigned."
                    )
                else:
                    return schemas.SiteForceDeleteResponse(
                        status="deleted",
                        site_id=site_id,
                        unassigned_assets=[],
                        message="Site deleted successfully."
                    )
                    
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={
                    "status": "error",
                    "code": "site_deletion_failed",
                    "message": str(e)
                }
            )