from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    slug = Column(String, unique=True, index=True)
    created_at = Column(DateTime, server_default=func.now())

    users = relationship("User", back_populates="organization")
    roles = relationship("Role", back_populates="organization", cascade="all, delete-orphan")
    incidents = relationship("Incident", back_populates="organization")
