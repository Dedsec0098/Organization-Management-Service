from fastapi import APIRouter, Depends, HTTPException
from app.models.schemas import OrganizationCreate, OrganizationUpdate, OrganizationResponse
from app.services.org_service import OrganizationService
from app.routers.auth import get_current_admin
from app.models.domain import OrganizationInDB

router = APIRouter(prefix="/org", tags=["Organization"])
service = OrganizationService()

@router.post("/create", response_model=OrganizationResponse)
async def create_org(org_data: OrganizationCreate):
    new_org = await service.create_organization(org_data)
    return OrganizationResponse(
        organization_name=new_org.organization_name,
        collection_name=new_org.collection_name,
        admin_email=new_org.admin_email
    )

@router.get("/get", response_model=OrganizationResponse)
async def get_org(organization_name: str):
    org = await service.get_organization(organization_name)
    return OrganizationResponse(
        organization_name=org.organization_name,
        collection_name=org.collection_name,
        admin_email=org.admin_email
    )

@router.put("/update", response_model=OrganizationResponse)
async def update_org(org_data: OrganizationUpdate, current_admin: OrganizationInDB = Depends(get_current_admin)):
    updated_org = await service.update_organization(current_admin.organization_name, org_data)
    return OrganizationResponse(
        organization_name=updated_org.organization_name,
        collection_name=updated_org.collection_name,
        admin_email=updated_org.admin_email
    )

@router.delete("/delete")
async def delete_org(organization_name: str, current_admin: OrganizationInDB = Depends(get_current_admin)):
    if organization_name != current_admin.organization_name:
        raise HTTPException(status_code=403, detail="Not authorized to delete this organization")
        
    return await service.delete_organization(organization_name)
