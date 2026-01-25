"""API router for developer recommendation endpoints."""
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.repositories.developer_repository import DeveloperRepository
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
    """Dependency to get recommendation service."""
    repository = DeveloperRepository(db)
    return RecommendationService(repository)


@router.post("/search", response_model=RecommendationResponse)
async def search_developers(
    request: RecommendationRequest,
    service: RecommendationService = Depends(get_recommendation_service)
):
    """
    Search for developers matching project requirements.

    Two-stage hybrid search:
    1. SQL filtering: Hard requirements (languages, frameworks, databases, duration)
    2. Vector ranking: Semantic similarity to project description

    Args:
        request: Recommendation request with project requirements
        service: Recommendation service (injected)

    Returns:
        Recommendation response with ranked developers and matched skills

    Example:
        ```json
        {
          "project_description": "금융 결제 시스템 개발. 외부 API 연동 경험 필요.",
          "required_languages": ["Java 17"],
          "required_frameworks": ["Spring Boot 3.2"],
          "required_databases": ["PostgreSQL"],
          "min_duration_months": 3,
          "top_k": 5
        }
        ```
    """
    try:
        result = service.search_developers(
            project_description=request.project_description,
            required_languages=request.required_languages,
            required_frameworks=request.required_frameworks,
            required_databases=request.required_databases,
            min_duration_months=request.min_duration_months,
            top_k=request.top_k,
            similarity_threshold=request.similarity_threshold,
        )

        return RecommendationResponse(**result)

    except Exception as e:
        logger.error(f"Error searching developers: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search developers: {str(e)}"
        )
