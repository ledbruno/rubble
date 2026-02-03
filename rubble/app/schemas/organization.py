from pydantic import BaseModel, ConfigDict, field_validator
from datetime import datetime


class OrganizationBase(BaseModel):
    name: str
    slug: str = None

    @field_validator("slug")
    @classmethod
    def generate_slug_if_not_provided(cls, v, values):
        if v is None and "name" in values.data:
            slug = values.data["name"].lower().replace(" ", "-")
            return slug
        return v


class OrganizationCreate(OrganizationBase):
    pass


class Organization(OrganizationBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
