from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.models.organization import Organization
from app.models.role import Role
from app.schemas.organization import OrganizationCreate, Organization as OrganizationSchema
from app.utils.logger import logger

router = APIRouter()


DEFAULT_ROLES = ["REPORTER", "ADMIN", "PARTICIPANT"]


@router.post("/", response_model=OrganizationSchema)
def create_organization(organization: OrganizationCreate, db: Session = Depends(get_db)):
    """Create a new organization with default roles (REPORTER, ADMIN, PARTICIPANT)."""
    db_org = db.query(Organization).filter(Organization.slug == organization.slug).first()
    if db_org:
        raise HTTPException(status_code=400, detail="Organization with this slug already exists")
    
    slug = organization.slug or organization.name.lower().replace(" ", "-")
    db_org = Organization(name=organization.name, slug=slug)
    db.add(db_org)
    db.commit()
    db.refresh(db_org)
    
    for role_name in DEFAULT_ROLES:
        role = Role(name=role_name, organization_id=db_org.id)
        db.add(role)
    
    db.commit()
    
    logger.info(f"Created organization: id={db_org.id}, name={db_org.name}, slug={db_org.slug}")
    return db_org


@router.get("/", response_model=List[OrganizationSchema])
def list_organizations(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all organizations."""
    organizations = db.query(Organization).offset(skip).limit(limit).all()
    return organizations


@router.get("/{organization_id}", response_model=OrganizationSchema)
def get_organization(organization_id: int, db: Session = Depends(get_db)):
    """Get a specific organization by ID."""
    organization = db.query(Organization).filter(Organization.id == organization_id).first()
    if not organization:
        raise HTTPException(status_code=404, detail="Organization not found")
    return organization
