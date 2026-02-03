from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base

incident_role_visibility = Table(
    "incident_role_visibility",
    Base.metadata,
    Column("incident_id", Integer, ForeignKey("incidents.id", ondelete="CASCADE"), primary_key=True),
    Column("role_id", Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)
)


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text)
    severity = Column(String)
    status = Column(String, default="open")
    visibility = Column(String, default="ORGANIZATION")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    reporter_id = Column(Integer, ForeignKey("users.id"))
    organization_id = Column(Integer, ForeignKey("organizations.id", ondelete="CASCADE"))

    reporter = relationship("User", foreign_keys=[reporter_id], back_populates="reported_incidents")
    organization = relationship("Organization", back_populates="incidents")
    visible_roles = relationship("Role", secondary=incident_role_visibility, back_populates="visible_incidents")
