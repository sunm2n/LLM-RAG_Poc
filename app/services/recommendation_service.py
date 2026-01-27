"""Service for developer recommendation and search."""
import logging
from typing import List, Optional, Dict, Any

from app.repositories.developer_repository import DeveloperRepository
from app.repositories.project_repository import ProjectRepository
from app.services.prompt_builder import PromptBuilder
from app.services.embedding_service import embedding_service
from app.models.schemas import SearchResultItem
from app.config.settings import settings

logger = logging.getLogger(__name__)


class RecommendationService:
    """Business logic for developer recommendation and search."""

    def __init__(
        self,
        repository: DeveloperRepository,
        project_repository: Optional[ProjectRepository] = None,
    ):
        """
        Initialize service with repositories.

        Args:
            repository: Developer repository
            project_repository: Project repository (optional, for project-based search)
        """
        self.repository = repository
        self.project_repository = project_repository
        self.prompt_builder = PromptBuilder()

    def search_developers_by_project(
        self,
        project_id: int,
        top_k: int = None,
        similarity_threshold: float = None,
    ) -> Dict[str, Any]:
        """
        Search for developers matching a project using pure vector similarity.

        Process:
        1. Retrieve project by ID (with pre-computed embedding)
        2. Perform pure vector search (no SQL filtering)
        3. Return results without matched_skills

        Args:
            project_id: Project ID
            top_k: Number of top results (default from settings)
            similarity_threshold: Minimum similarity score (default from settings)

        Returns:
            Dict with keys: total_results, results, project_info

        Raises:
            ValueError: If project not found or project_repository not initialized
        """
        # Check if project repository is available
        if not self.project_repository:
            raise ValueError(
                "ProjectRepository not initialized. "
                "Pass project_repository when creating RecommendationService."
            )

        # Use defaults from settings if not provided
        if top_k is None:
            top_k = settings.default_top_k
        if similarity_threshold is None:
            similarity_threshold = settings.default_similarity_threshold

        # Get project
        project = self.project_repository.get_by_id(project_id)
        if not project:
            raise ValueError(f"Project not found: {project_id}")

        logger.info(f"Searching developers for project: {project.name} (ID: {project_id})")

        # Perform pure vector search (no SQL filters)
        # Convert numpy array to list if needed
        embedding_list = project.embedding.tolist() if hasattr(project.embedding, 'tolist') else list(project.embedding)
        search_results = self.repository.vector_search(
            query_embedding=embedding_list,
            top_k=top_k,
            similarity_threshold=similarity_threshold,
        )

        # Process results (no matched_skills)
        results = []
        for result in search_results:
            results.append(
                SearchResultItem(
                    user_id=result["user_id"],
                    similarity_score=result["similarity_score"],
                    raw_data=result["raw_data"],
                )
            )

        # Build project info
        project_info = {
            "id": project.id,
            "name": project.name,
            "description": project.description,
            "expected_duration_months": project.expected_duration_months,
        }

        return {
            "total_results": len(results),
            "results": results,
            "project_info": project_info,
        }
