from app.features.auth import schemas, models
from app.core.security import verify_password, get_password_hash, create_access_token
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import timedelta
from app.core.config import settings

def register_user(db: Session, user_in: schemas.UserCreate) -> models.User:
    """Register a new user"""
    try:
        # Get the organization by name
        org = db.query(models.Organization).filter(
            models.Organization.org_name == user_in.org_name
        ).first()
        
        if not org:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "status": "error",
                    "code": "organization_not_found",
                    "message": "Organization not found"
                }
            )

        # Check if username already exists
        existing_user = db.query(models.User).filter(
            models.User.username == user_in.username
        ).first()
        
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "status": "error",
                    "code": "username_exists",
                    "message": "Username already exists"
                }
            )

        password_hash = get_password_hash(user_in.password)
        db_user = models.User(
            username=user_in.username,
            password_hash=password_hash,
            tenant_id=org.tenant_id
        )
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "status": "error",
                "code": "registration_failed",
                "message": str(e)
            }
        )

def login_user(db: Session, user_in: schemas.UserLogin) -> dict:
    """Authenticate user and return JWT token"""
    user = db.query(models.User).filter(
        models.User.username == user_in.username
    ).first()
    
    if not user or not verify_password(user_in.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "status": "error",
                "code": "invalid_credentials",
                "message": "Invalid username or password"
            }
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, 
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

def get_all_organizations(db: Session) -> list[schemas.OrganizationOut]:
    """Get all organizations"""
    orgs = db.query(models.Organization).all()
    return [
        schemas.OrganizationOut(
            org_id=org.org_id,
            org_name=org.org_name,
            tenant_id=org.tenant_id
        )
        for org in orgs
    ]