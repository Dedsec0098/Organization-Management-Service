from fastapi import FastAPI
from app.routers import organization, auth
from app.core.database import db

app = FastAPI(title="Organization Management Service")

@app.on_event("startup")
async def startup_db_client():
    db.connect()

@app.on_event("shutdown")
async def shutdown_db_client():
    db.close()

app.include_router(organization.router)
app.include_router(auth.router)

@app.get("/")
async def root():
    return {"message": "Welcome to Organization Management Service"}
