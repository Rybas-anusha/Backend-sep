from pydantic import BaseModel, Field, validator
from uuid import UUID
# Input
class UserCreate(BaseModel):
    username: str
    password: str = Field(..., min_length=6)
    confirm_password: str = Field(..., min_length=6)
    org_name: str

    @validator("confirm_password")
    def passwords_match(cls, v, values):
        if "password" in values and v != values["password"]:
            raise ValueError("Passwords do not match")
        return v

class UserLogin(BaseModel):
    username: str
    password: str

# Output
class UserOut(BaseModel):
    username: str
    tenant_id: str
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str




class OrganizationOut(BaseModel):
    org_id: UUID
    org_name: str
    tenant_id: str

    class Config:
        from_attributes = True
