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
    """Request for searching developers by project requirements."""
    project_description: str = Field(
        ...,
        description="Natural language description of the project requirements"
    )
    required_languages: Optional[List[str]] = Field(
        default=None,
        description="Required programming languages"
    )
    required_frameworks: Optional[List[str]] = Field(
        default=None,
        description="Required frameworks"
    )
    required_databases: Optional[List[str]] = Field(
        default=None,
        description="Required databases"
    )
    min_duration_months: Optional[int] = Field(
        default=None,
        description="Minimum project duration in months"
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
    """Single search result item."""
    user_id: str
    similarity_score: float = Field(
        description="Cosine similarity score (0-1, higher is better)"
    )
    raw_data: Dict[str, Any]
    matched_skills: List[str] = Field(
        default_factory=list,
        description="Skills that matched the requirements"
    )


class QueryInfo(BaseModel):
    """Information about the search query."""
    query_text: str
    required_languages: Optional[List[str]] = None
    required_frameworks: Optional[List[str]] = None
    required_databases: Optional[List[str]] = None
    min_duration_months: Optional[int] = None
    top_k: int
    similarity_threshold: float


class RecommendationResponse(BaseModel):
    """Response from recommendation search."""
    total_results: int
    results: List[SearchResultItem]
    query_info: QueryInfo


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    app_name: str
    version: str
    timestamp: datetime
