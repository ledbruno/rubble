from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.models.incident import Incident
from app.models.user import User
from app.models.role import Role
from app.schemas.incident import IncidentCreate, IncidentUpdate, Incident as IncidentSchema
from app.core.security import get_current_user
from app.core.dependencies import verify_organization_access
from app.utils.logger import logger

router = APIRouter()


@router.post("/", response_model=IncidentSchema)
def create_incident(
    incident: IncidentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new incident. All authenticated users can create incidents."""
    incident_data = incident.model_dump(exclude={"role_ids"})
    db_incident = Incident(
        **incident_data,
        reporter_id=current_user.id,
        organization_id=current_user.organization_id
    )
    db.add(db_incident)
    db.flush()
    
    if incident.visibility == "ROLE" and incident.role_ids:
        roles = db.query(Role).filter(Role.id.in_(incident.role_ids)).all()
        db_incident.visible_roles.extend(roles)
    
    db.commit()
    db.refresh(db_incident)
    
    logger.info(f"Created incident: id={db_incident.id}, reporter_id={current_user.id}, organization_id={current_user.organization_id}, visibility={db_incident.visibility}")
    return db_incident


@router.get("/", response_model=List[IncidentSchema])
def list_incidents(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all incidents in the user's organization."""
    incidents = db.query(Incident).filter(
        Incident.organization_id == current_user.organization_id
    ).offset(skip).limit(limit).all()
    return incidents


@router.get("/{incident_id}", response_model=IncidentSchema)
def get_incident(
    incident_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific incident by ID (cross-organization access returns 404)."""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    verify_organization_access(incident, current_user)
    return incident


@router.put("/{incident_id}", response_model=IncidentSchema)
def update_incident(
    incident_id: int,
    incident_update: IncidentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update an incident. All users can update incidents in their organization."""
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    verify_organization_access(incident, current_user)
    
    update_data = incident_update.model_dump(exclude_unset=True, exclude={"role_ids"})
    for key, value in update_data.items():
        setattr(incident, key, value)
    
    if incident_update.role_ids is not None:
        incident.visible_roles.clear()
        roles = db.query(Role).filter(Role.id.in_(incident_update.role_ids)).all()
        incident.visible_roles.extend(roles)
    
    db.commit()
    db.refresh(incident)
    
    logger.info(f"Updated incident: id={incident.id}, user_id={current_user.id}")
    return incident
