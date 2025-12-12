from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from app.core.config import settings
from app.models.schemas import AdminLogin, Token
from app.core.database import db
from app.core.security import verify_password, create_access_token
from app.models.domain import OrganizationInDB

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="admin/login")

async def get_current_admin(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        org_name: str = payload.get("sub")
        if org_name is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    # Fetch org to ensure it still exists
    org = await db.get_db()["organizations"].find_one({"organization_name": org_name})
    if org is None:
        raise credentials_exception
    return OrganizationInDB(**org)

@router.post("/admin/login", response_model=Token)
async def login(login_data: AdminLogin):
    collection = db.get_db()["organizations"]
    org = await collection.find_one({"admin_email": login_data.email})
    
    if not org or not verify_password(login_data.password, org["admin_password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(
        data={"sub": org["organization_name"], "org_id": str(org["_id"])}
    )
    return {"access_token": access_token, "token_type": "bearer", "organization_id": str(org["_id"])}
