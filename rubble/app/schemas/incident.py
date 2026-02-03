from pydantic import BaseModel, ConfigDict, field_validator
from datetime import datetime
from typing import Optional, List


class IncidentBase(BaseModel):
    title: str
    description: str
    severity: str
    visibility: str = "ORGANIZATION"


class IncidentCreate(IncidentBase):
    role_ids: Optional[List[int]] = None

    @field_validator("role_ids")
    @classmethod
    def validate_role_ids(cls, v, values):
        if values.data.get("visibility") == "ROLE" and not v:
            raise ValueError("role_ids must be provided when visibility is ROLE")
        if values.data.get("visibility") == "ORGANIZATION" and v:
            raise ValueError("role_ids should not be provided when visibility is ORGANIZATION")
        return v


class IncidentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    severity: Optional[str] = None
    status: Optional[str] = None
    visibility: Optional[str] = None
    role_ids: Optional[List[int]] = None


class Incident(IncidentBase):
    id: int
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    reporter_id: int
    organization_id: int

    model_config = ConfigDict(from_attributes=True)
