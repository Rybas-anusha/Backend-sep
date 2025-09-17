from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.features.auth import schemas, services
from app.core.database import get_db

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register", response_model=schemas.UserOut)
def register(user_in: schemas.UserCreate, db: Session = Depends(get_db)):
    return services.register_user(db, user_in)

@router.post("/login", response_model=schemas.Token)
def login(user_in: schemas.UserLogin, db: Session = Depends(get_db)):
    return services.login_user(db, user_in)

@router.get("/organizations", response_model=list[schemas.OrganizationOut])
def list_organizations(db: Session = Depends(get_db)):
    return services.get_all_organizations(db)
