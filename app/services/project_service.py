"""Service for project business logic."""
from typing import Optional, List
import logging

from app.repositories.project_repository import ProjectRepository
from app.services.embedding_service import embedding_service
from app.services.prompt_builder import PromptBuilder
from app.models.domain import Project, ProjectData


logger = logging.getLogger(__name__)


class ProjectService:
    """Service for managing project operations with automatic embedding generation."""

    def __init__(self, repository: ProjectRepository):
        """Initialize service with repository."""
        self.repository = repository
        self.prompt_builder = PromptBuilder()

    def create_project(
        self,
        name: str,
        description: str,
        expected_duration_months: Optional[int] = None,
    ) -> Project:
        """
        Create a new project with automatic embedding generation.

        Args:
            name: Project name
            description: Project description
            expected_duration_months: Expected project duration in months

        Returns:
            Created project

        Raises:
            Exception: If embedding generation fails
        """
        logger.info(f"Creating project: {name}")

        # Build text for embedding (will use build_project_text in Phase 2)
        # For now, use description directly
        project_text = self._build_project_text(
            name=name,
            description=description,
            expected_duration_months=expected_duration_months,
        )

        # Generate embedding
        embedding = embedding_service.generate_embedding(project_text)

        # Create project
        project = self.repository.create(
            name=name,
            description=description,
            expected_duration_months=expected_duration_months,
            embedding=embedding,
        )

        logger.info(f"Project created successfully: {project.id}")
        return project

    def get_project(self, project_id: int) -> Optional[Project]:
        """Get project by ID."""
        return self.repository.get_by_id(project_id)

    def update_project(
        self,
        project_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
        expected_duration_months: Optional[int] = None,
    ) -> Optional[Project]:
        """
        Update project with automatic embedding regeneration.

        Args:
            project_id: Project ID
            name: New project name
            description: New project description
            expected_duration_months: New expected duration

        Returns:
            Updated project or None if not found
        """
        logger.info(f"Updating project: {project_id}")

        # Get existing project
        existing = self.repository.get_by_id(project_id)
        if not existing:
            return None

        # Determine final values (use new if provided, else keep existing)
        final_name = name if name is not None else existing.name
        final_description = description if description is not None else existing.description
        final_duration = (
            expected_duration_months
            if expected_duration_months is not None
            else existing.expected_duration_months
        )

        # Regenerate embedding if description changed
        embedding = None
        if description is not None or name is not None or expected_duration_months is not None:
            project_text = self._build_project_text(
                name=final_name,
                description=final_description,
                expected_duration_months=final_duration,
            )
            embedding = embedding_service.generate_embedding(project_text)

        # Update project
        project = self.repository.update(
            project_id=project_id,
            name=name,
            description=description,
            expected_duration_months=expected_duration_months,
            embedding=embedding,
        )

        logger.info(f"Project updated successfully: {project_id}")
        return project

    def delete_project(self, project_id: int) -> bool:
        """Delete project."""
        logger.info(f"Deleting project: {project_id}")
        result = self.repository.delete(project_id)
        if result:
            logger.info(f"Project deleted successfully: {project_id}")
        else:
            logger.warning(f"Project not found: {project_id}")
        return result

    def list_projects(self, skip: int = 0, limit: int = 100) -> List[Project]:
        """List projects with pagination."""
        return self.repository.get_all(skip=skip, limit=limit)

    def count_projects(self) -> int:
        """Get total count of projects."""
        return self.repository.count()

    def _build_project_text(
        self,
        name: str,
        description: str,
        expected_duration_months: Optional[int] = None,
    ) -> str:
        """
        Build text for embedding generation using PromptBuilder.

        Args:
            name: Project name
            description: Project description
            expected_duration_months: Expected duration in months

        Returns:
            Text for embedding
        """
        return self.prompt_builder.build_project_text(
            name=name,
            description=description,
            expected_duration_months=expected_duration_months,
        )
