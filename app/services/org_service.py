from app.core.database import db
from app.models.schemas import OrganizationCreate, OrganizationUpdate
from app.models.domain import OrganizationInDB
from app.core.security import get_password_hash
from fastapi import HTTPException, status

class OrganizationService:
    @property
    def db(self):
        return db.get_db()

    @property
    def collection(self):
        return self.db["organizations"]

    async def create_organization(self, org_data: OrganizationCreate):
        existing_org = await self.collection.find_one({"organization_name": org_data.organization_name})
        if existing_org:
            raise HTTPException(status_code=400, detail="Organization already exists")

        collection_name = f"org_{org_data.organization_name}"
        
        # Create the dynamic collection
        try:
            await self.db.create_collection(collection_name)
        except Exception:
            pass

        hashed_password = get_password_hash(org_data.password)
        
        new_org = OrganizationInDB(
            organization_name=org_data.organization_name,
            collection_name=collection_name,
            admin_email=org_data.email,
            admin_password_hash=hashed_password
        )
        
        await self.collection.insert_one(new_org.model_dump(by_alias=True, exclude={"id"}))
        
        return new_org

    async def get_organization(self, organization_name: str):
        org = await self.collection.find_one({"organization_name": organization_name})
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
        return OrganizationInDB(**org)

    async def update_organization(self, current_org_name: str, org_data: OrganizationUpdate):
        # Check if we are renaming
        if org_data.organization_name != current_org_name:
            # Check if new name exists
            existing_org = await self.collection.find_one({"organization_name": org_data.organization_name})
            if existing_org:
                raise HTTPException(status_code=400, detail="Organization name already exists")
            
            # Handle collection migration
            old_collection_name = f"org_{current_org_name}"
            new_collection_name = f"org_{org_data.organization_name}"
            
            old_coll = self.db[old_collection_name]
            new_coll = self.db[new_collection_name]
            
            # Create new collection
            try:
                await self.db.create_collection(new_collection_name)
            except Exception:
                pass # Might exist
            
            # Move data
            # Note: This might be slow for large collections, but for assignment it's fine.
            # In production, we might use aggregation $out or renameCollection command (if on same DB)
            # renameCollection is atomic and faster.
            # await self.db.rename_collection(old_collection_name, new_collection_name)
            # But let's stick to manual copy if we want to be safe or if rename isn't supported by driver easily.
            # Actually, rename is supported.
            try:
                await self.db[old_collection_name].rename(new_collection_name)
            except Exception as e:
                # If old collection doesn't exist (empty), just ensure new one exists
                pass

            collection_name = new_collection_name
        else:
            collection_name = f"org_{current_org_name}"

        hashed_password = get_password_hash(org_data.password)
        
        update_data = {
            "organization_name": org_data.organization_name,
            "collection_name": collection_name,
            "admin_email": org_data.email,
            "admin_password_hash": hashed_password
        }
        
        await self.collection.update_one(
            {"organization_name": current_org_name},
            {"$set": update_data}
        )
        
        return await self.get_organization(org_data.organization_name)

    async def delete_organization(self, organization_name: str):
        org = await self.collection.find_one({"organization_name": organization_name})
        if not org:
            raise HTTPException(status_code=404, detail="Organization not found")
            
        collection_name = org["collection_name"]
        
        # Delete the dynamic collection
        await self.db.drop_collection(collection_name)
        
        # Delete metadata
        await self.collection.delete_one({"organization_name": organization_name})
        
        return {"detail": "Organization deleted successfully"}
