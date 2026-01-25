"""API router for developer report endpoints."""
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.repositories.developer_repository import DeveloperRepository
from app.services.developer_report_service import DeveloperReportService
from app.models.schemas import (
    IngestRequest,
    IngestResponse,
    DeveloperReportResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/reports", tags=["reports"])


def get_report_service(db: Session = Depends(get_db)) -> DeveloperReportService:
    """Dependency to get developer report service."""
    repository = DeveloperRepository(db)
    return DeveloperReportService(repository)


@router.post("/ingest", response_model=IngestResponse)
async def ingest_reports(
    request: IngestRequest,
    service: DeveloperReportService = Depends(get_report_service)
):
    """
    Ingest developer reports from JSON files in a folder.

    Process:
    1. Read all .json files from the specified folder
    2. For each file: validate JSON, generate embedding, store in DB
    3. Return success/failure counts

    Args:
        request: Ingest request with folder path
        service: Developer report service (injected)

    Returns:
        Ingest response with counts and errors
    """
    try:
        result = service.ingest_from_folder(request.folder_path)
        return IngestResponse(**result)

    except Exception as e:
        logger.error(f"Error ingesting reports: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to ingest reports: {str(e)}"
        )


@router.get("/{user_id}", response_model=DeveloperReportResponse)
async def get_report(
    user_id: str,
    service: DeveloperReportService = Depends(get_report_service)
):
    """
    Get a specific developer report by user_id.

    Args:
        user_id: Unique user identifier
        service: Developer report service (injected)

    Returns:
        Developer report if found

    Raises:
        404: If report not found
    """
    report = service.get_by_user_id(user_id)

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Developer report not found for user_id: {user_id}"
        )

    return DeveloperReportResponse(
        user_id=report.user_id,
        raw_data=report.raw_data,
        created_at=report.created_at,
        updated_at=report.updated_at,
    )


@router.delete("/{user_id}")
async def delete_report(
    user_id: str,
    service: DeveloperReportService = Depends(get_report_service)
):
    """
    Delete a developer report by user_id.

    Args:
        user_id: Unique user identifier
        service: Developer report service (injected)

    Returns:
        Success message

    Raises:
        404: If report not found
    """
    deleted = service.delete(user_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Developer report not found for user_id: {user_id}"
        )

    return {"message": f"Successfully deleted report for user_id: {user_id}"}


@router.get("/")
async def list_reports(
    limit: int = 100,
    offset: int = 0,
    service: DeveloperReportService = Depends(get_report_service)
):
    """
    List all developer reports with pagination.

    Args:
        limit: Maximum number of results (default: 100)
        offset: Number of results to skip (default: 0)
        service: Developer report service (injected)

    Returns:
        List of developer reports
    """
    reports = service.get_all(limit=limit, offset=offset)
    total_count = service.count()

    return {
        "total_count": total_count,
        "limit": limit,
        "offset": offset,
        "reports": [
            DeveloperReportResponse(
                user_id=report.user_id,
                raw_data=report.raw_data,
                created_at=report.created_at,
                updated_at=report.updated_at,
            )
            for report in reports
        ]
    }
