"""Repository for project database operations."""
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.domain import Project, ProjectData


class ProjectRepository:
    """Repository for managing project data."""

    def __init__(self, db: Session):
        """Initialize repository with database session."""
        self.db = db

    def create(
        self,
        name: str,
        description: str,
        embedding: List[float],
        expected_duration_months: Optional[int] = None,
    ) -> Project:
        """Create a new project with embedding."""
        project = Project(
            name=name,
            description=description,
            expected_duration_months=expected_duration_months,
            embedding=embedding,
        )
        self.db.add(project)
        self.db.commit()
        self.db.refresh(project)
        return project

    def get_by_id(self, project_id: int) -> Optional[Project]:
        """Get project by ID."""
        return self.db.query(Project).filter(Project.id == project_id).first()

    def update(
        self,
        project_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
        expected_duration_months: Optional[int] = None,
        embedding: Optional[List[float]] = None,
    ) -> Optional[Project]:
        """Update an existing project."""
        project = self.get_by_id(project_id)
        if not project:
            return None

        if name is not None:
            project.name = name
        if description is not None:
            project.description = description
        if expected_duration_months is not None:
            project.expected_duration_months = expected_duration_months
        if embedding is not None:
            project.embedding = embedding

        self.db.commit()
        self.db.refresh(project)
        return project

    def delete(self, project_id: int) -> bool:
        """Delete a project."""
        project = self.get_by_id(project_id)
        if not project:
            return False

        self.db.delete(project)
        self.db.commit()
        return True

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Project]:
        """Get all projects with pagination."""
        return (
            self.db.query(Project)
            .order_by(desc(Project.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count(self) -> int:
        """Get total count of projects."""
        return self.db.query(Project).count()
