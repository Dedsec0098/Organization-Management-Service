from pydantic import BaseModel, EmailStr, Field, BeforeValidator
from typing import Optional, Annotated
from bson import ObjectId

# Helper for Pydantic v2 to handle ObjectId
PyObjectId = Annotated[str, BeforeValidator(str)]

class OrganizationInDB(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    organization_name: str
    collection_name: str
    admin_email: str
    admin_password_hash: str

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
