"""API router for developer recommendation endpoints."""
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.repositories.developer_repository import DeveloperRepository
from app.repositories.project_repository import ProjectRepository
from app.services.recommendation_service import RecommendationService
from app.models.schemas import (
    RecommendationRequest,
    RecommendationResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/recommendations", tags=["recommendations"])


def get_recommendation_service(
    db: Session = Depends(get_db)
) -> RecommendationService:
    """Dependency to get recommendation service with both repositories."""
    dev_repository = DeveloperRepository(db)
    project_repository = ProjectRepository(db)
    return RecommendationService(dev_repository, project_repository)


@router.post("/search", response_model=RecommendationResponse)
async def search_developers(
    request: RecommendationRequest,
    service: RecommendationService = Depends(get_recommendation_service)
):
    """
    Search for developers matching a project using pure vector similarity.

    Pure vector search strategy:
    - Uses pre-computed project embedding for search
    - No SQL filtering (tech stack matching handled by Spring server)
    - Returns developers ranked by domain/experience similarity only

    Args:
        request: Recommendation request with project_id
        service: Recommendation service (injected)

    Returns:
        Recommendation response with ranked developers (no matched_skills)

    Example:
        ```json
        {
          "project_id": 1,
          "top_k": 5,
          "similarity_threshold": 0.7
        }
        ```
    """
    try:
        result = service.search_developers_by_project(
            project_id=request.project_id,
            top_k=request.top_k,
            similarity_threshold=request.similarity_threshold,
        )

        return RecommendationResponse(**result)

    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error searching developers: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search developers: {str(e)}"
        )
