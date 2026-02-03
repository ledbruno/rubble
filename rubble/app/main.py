from fastapi import FastAPI
from app.api.v1 import api_router
from app.db.database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Rubble",
    description="Incident Response Management Backend",
    redirect_slashes=False  # Disable automatic trailing slash redirects
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/")
def root():
    return {"message": "Rubble - Incident Response Management API"}


@app.get("/health")
def health():
    return {"status": "healthy"}
