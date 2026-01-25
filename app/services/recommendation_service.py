"""Service for developer recommendation and search."""
import logging
from typing import List, Optional, Dict, Any

from app.repositories.developer_repository import DeveloperRepository
from app.services.prompt_builder import PromptBuilder
from app.services.embedding_service import embedding_service
from app.models.schemas import SearchResultItem, QueryInfo
from app.config.settings import settings

logger = logging.getLogger(__name__)


class RecommendationService:
    """Business logic for developer recommendation and search."""

    def __init__(self, repository: DeveloperRepository):
        """Initialize service with repository."""
        self.repository = repository
        self.prompt_builder = PromptBuilder()

    def search_developers(
        self,
        project_description: str,
        required_languages: Optional[List[str]] = None,
        required_frameworks: Optional[List[str]] = None,
        required_databases: Optional[List[str]] = None,
        min_duration_months: Optional[int] = None,
        top_k: int = None,
        similarity_threshold: float = None,
    ) -> Dict[str, Any]:
        """
        Search for developers matching project requirements.

        Process:
        1. Build search query text from requirements
        2. Generate query embedding
        3. Perform hybrid search (SQL filter + vector ranking)
        4. Extract matched skills
        5. Return results

        Args:
            project_description: Natural language project description
            required_languages: Required programming languages
            required_frameworks: Required frameworks
            required_databases: Required databases
            min_duration_months: Minimum project duration
            top_k: Number of top results (default from settings)
            similarity_threshold: Minimum similarity score (default from settings)

        Returns:
            Dict with keys: total_results, results, query_info
        """
        # Use defaults from settings if not provided
        if top_k is None:
            top_k = settings.default_top_k
        if similarity_threshold is None:
            similarity_threshold = settings.default_similarity_threshold

        # Build search query text
        query_text = self.prompt_builder.build_search_query_text(
            project_description=project_description,
            required_languages=required_languages,
            required_frameworks=required_frameworks,
            required_databases=required_databases,
            min_duration_months=min_duration_months,
        )
        logger.info(f"Search query text: {query_text}")

        # Generate query embedding
        try:
            query_embedding = embedding_service.generate_embedding(query_text)
        except Exception as e:
            raise Exception(f"Failed to generate query embedding: {str(e)}")

        # Perform hybrid search
        search_results = self.repository.hybrid_search(
            query_embedding=query_embedding,
            required_languages=required_languages,
            required_frameworks=required_frameworks,
            required_databases=required_databases,
            min_duration_months=min_duration_months,
            top_k=top_k,
            similarity_threshold=similarity_threshold,
        )

        # Process results and extract matched skills
        results = []
        for result in search_results:
            matched_skills = self._extract_matched_skills(
                raw_data=result["raw_data"],
                required_languages=required_languages,
                required_frameworks=required_frameworks,
                required_databases=required_databases,
            )

            results.append(
                SearchResultItem(
                    user_id=result["user_id"],
                    similarity_score=result["similarity_score"],
                    raw_data=result["raw_data"],
                    matched_skills=matched_skills,
                )
            )

        # Build query info
        query_info = QueryInfo(
            query_text=query_text,
            required_languages=required_languages,
            required_frameworks=required_frameworks,
            required_databases=required_databases,
            min_duration_months=min_duration_months,
            top_k=top_k,
            similarity_threshold=similarity_threshold,
        )

        return {
            "total_results": len(results),
            "results": results,
            "query_info": query_info,
        }

    def _extract_matched_skills(
        self,
        raw_data: Dict[str, Any],
        required_languages: Optional[List[str]] = None,
        required_frameworks: Optional[List[str]] = None,
        required_databases: Optional[List[str]] = None,
    ) -> List[str]:
        """
        Extract skills that matched the requirements.

        Args:
            raw_data: Developer report raw data
            required_languages: Required programming languages
            required_frameworks: Required frameworks
            required_databases: Required databases

        Returns:
            List of matched skill strings
        """
        matched = []

        tech_stack = raw_data.get("tech_stack", {})

        # Match languages
        if required_languages:
            dev_languages = tech_stack.get("languages", [])
            for lang in required_languages:
                if lang in dev_languages:
                    matched.append(f"Language: {lang}")

        # Match frameworks
        if required_frameworks:
            dev_frameworks = tech_stack.get("frameworks", [])
            for fw in required_frameworks:
                if fw in dev_frameworks:
                    matched.append(f"Framework: {fw}")

        # Match databases
        if required_databases:
            dev_databases = tech_stack.get("databases", [])
            for db in required_databases:
                if db in dev_databases:
                    matched.append(f"Database: {db}")

        return matched
