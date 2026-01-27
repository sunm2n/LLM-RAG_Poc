"""API endpoints for project management."""
from typing import Optional
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.repositories.project_repository import ProjectRepository
from app.services.project_service import ProjectService
from app.models.schemas import (
    CreateProjectRequest,
    UpdateProjectRequest,
    ProjectResponse,
    ProjectListResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/projects",
    tags=["projects"],
)


def get_project_service(db: Session = Depends(get_db)) -> ProjectService:
    """Dependency injection for project service."""
    repository = ProjectRepository(db)
    return ProjectService(repository)


@router.post(
    "/",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new project",
    description="Create a new project with automatic embedding generation",
)
async def create_project(
    request: CreateProjectRequest,
    service: ProjectService = Depends(get_project_service),
):
    """Create a new project."""
    try:
        project = service.create_project(
            name=request.name,
            description=request.description,
            expected_duration_months=request.expected_duration_months,
        )
        return ProjectResponse.model_validate(project)

    except Exception as e:
        logger.error(f"Error creating project: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create project: {str(e)}",
        )


@router.get(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Get a project by ID",
    description="Retrieve a specific project by its ID",
)
async def get_project(
    project_id: int,
    service: ProjectService = Depends(get_project_service),
):
    """Get project by ID."""
    project = service.get_project(project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project not found: {project_id}",
        )
    return ProjectResponse.model_validate(project)


@router.put(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Update a project",
    description="Update an existing project with automatic embedding regeneration",
)
async def update_project(
    project_id: int,
    request: UpdateProjectRequest,
    service: ProjectService = Depends(get_project_service),
):
    """Update an existing project."""
    try:
        project = service.update_project(
            project_id=project_id,
            name=request.name,
            description=request.description,
            expected_duration_months=request.expected_duration_months,
        )
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project not found: {project_id}",
            )
        return ProjectResponse.model_validate(project)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating project: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update project: {str(e)}",
        )


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a project",
    description="Delete an existing project",
)
async def delete_project(
    project_id: int,
    service: ProjectService = Depends(get_project_service),
):
    """Delete a project."""
    result = service.delete_project(project_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project not found: {project_id}",
        )


@router.get(
    "/",
    response_model=ProjectListResponse,
    summary="List all projects",
    description="Get a paginated list of all projects",
)
async def list_projects(
    skip: int = 0,
    limit: int = 100,
    service: ProjectService = Depends(get_project_service),
):
    """List all projects with pagination."""
    projects = service.list_projects(skip=skip, limit=limit)
    total = service.count_projects()

    return ProjectListResponse(
        total=total,
        projects=[ProjectResponse.model_validate(p) for p in projects],
        skip=skip,
        limit=limit,
    )
