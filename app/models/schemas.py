"""API request and response schemas."""
from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


# Request schemas

class IngestRequest(BaseModel):
    """Request for ingesting developer reports from folder."""
    folder_path: Optional[str] = Field(
        default="/Users/sunmin/project/LLM-RAG_test/data/developer_reports",
        description="Path to folder containing JSON files"
    )


class RecommendationRequest(BaseModel):
    """Request for searching developers by project ID (pure vector search)."""
    project_id: int = Field(
        ...,
        description="Project ID to search developers for",
        ge=1
    )
    top_k: int = Field(
        default=5,
        description="Number of top results to return",
        ge=1,
        le=50
    )
    similarity_threshold: float = Field(
        default=0.7,
        description="Minimum similarity score (0-1)",
        ge=0.0,
        le=1.0
    )


# Response schemas

class IngestResponse(BaseModel):
    """Response from ingestion operation."""
    success: bool
    ingested_count: int
    failed_count: int
    errors: List[str] = Field(default_factory=list)


class DeveloperReportResponse(BaseModel):
    """Response containing a single developer report."""
    user_id: str
    raw_data: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SearchResultItem(BaseModel):
    """Single search result item (pure vector search, no matched_skills)."""
    user_id: str
    similarity_score: float = Field(
        description="Cosine similarity score (0-1, higher is better)"
    )
    raw_data: Dict[str, Any]


class RecommendationResponse(BaseModel):
    """Response from recommendation search (pure vector search)."""
    total_results: int
    results: List[SearchResultItem]
    project_info: Dict[str, Any] = Field(
        description="Information about the project used for search"
    )


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    app_name: str
    version: str
    timestamp: datetime


# Project schemas

class CreateProjectRequest(BaseModel):
    """Request for creating a new project."""
    name: str = Field(
        ...,
        description="Project name",
        min_length=1,
        max_length=200
    )
    description: str = Field(
        ...,
        description="Project description",
        min_length=1
    )
    expected_duration_months: Optional[int] = Field(
        default=None,
        description="Expected project duration in months",
        ge=1
    )


class UpdateProjectRequest(BaseModel):
    """Request for updating a project."""
    name: Optional[str] = Field(
        default=None,
        description="New project name",
        min_length=1,
        max_length=200
    )
    description: Optional[str] = Field(
        default=None,
        description="New project description",
        min_length=1
    )
    expected_duration_months: Optional[int] = Field(
        default=None,
        description="New expected duration in months",
        ge=1
    )


class ProjectResponse(BaseModel):
    """Response containing a single project."""
    id: int
    name: str
    description: str
    expected_duration_months: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProjectListResponse(BaseModel):
    """Response containing a list of projects."""
    total: int
    projects: List[ProjectResponse]
    skip: int
    limit: int
