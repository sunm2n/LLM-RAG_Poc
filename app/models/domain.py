"""Domain models for database entities."""
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from sqlalchemy import Column, Integer, String, DateTime, func, Text
from sqlalchemy.dialects.postgresql import JSONB
from pgvector.sqlalchemy import Vector

from app.config.database import Base


# Pydantic models for JSON structure validation

class ProjectInfo(BaseModel):
    """Project information structure."""
    name: str
    summary: str
    role: str
    duration_months: int


class TechStack(BaseModel):
    """Technology stack structure."""
    languages: List[str] = Field(default_factory=list)
    frameworks: List[str] = Field(default_factory=list)
    databases: List[str] = Field(default_factory=list)
    tools: List[str] = Field(default_factory=list)


class KeyImplementation(BaseModel):
    """Key implementation detail."""
    title: str
    description: str
    technologies: List[str] = Field(default_factory=list)


class AIEvaluation(BaseModel):
    """AI evaluation and recommendations."""
    recommendations: List[str] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list)
    growth_areas: List[str] = Field(default_factory=list)


class DeveloperReportData(BaseModel):
    """Complete developer report data structure."""
    project_info: ProjectInfo
    tech_stack: TechStack
    key_implementations: List[KeyImplementation] = Field(default_factory=list)
    ai_evaluation: Optional[AIEvaluation] = None
    additional_notes: Optional[str] = None

    class Config:
        """Pydantic configuration."""
        from_attributes = True


class ProjectData(BaseModel):
    """Project data structure for validation."""
    name: str
    description: str
    expected_duration_months: Optional[int] = None

    class Config:
        """Pydantic configuration."""
        from_attributes = True


# SQLAlchemy model for database table

class DeveloperReport(Base):
    """Developer report database model with vector embedding."""

    __tablename__ = "developer_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(100), unique=True, nullable=False, index=True)
    raw_data = Column(JSONB, nullable=False)
    embedding = Column(Vector(1536), nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "raw_data": self.raw_data,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Project(Base):
    """Project database model with vector embedding."""

    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    expected_duration_months = Column(Integer, nullable=True)
    embedding = Column(Vector(1536), nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "expected_duration_months": self.expected_duration_months,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
