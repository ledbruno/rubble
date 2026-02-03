from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.user import User
from app.models.incident import Incident
from app.utils.logger import logger


def verify_organization_access(
    incident: Incident,
    current_user: User = Depends(lambda: None)
):
    """
    Verify that the user belongs to the same organization as the incident.
    Raises HTTP 404 with a specific error message for cross-organization access attempts.
    """
    if incident.organization_id != current_user.organization_id:
        error_msg = f"cross organization block: user_id={current_user.id} attempted to access incident_id={incident.id} from different organization"
        logger.error(error_msg)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found"
        )
    return incident
