"""Repository for developer report database operations."""
import logging
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import text, and_

from app.models.domain import DeveloperReport
from app.config.settings import settings

logger = logging.getLogger(__name__)


class DeveloperRepository:
    """Repository for developer report CRUD and search operations."""

    def __init__(self, db: Session):
        """Initialize repository with database session."""
        self.db = db

    def create(
        self,
        user_id: str,
        raw_data: Dict[str, Any],
        embedding: List[float]
    ) -> DeveloperReport:
        """
        Create a new developer report.

        Args:
            user_id: Unique user identifier
            raw_data: Raw JSON data
            embedding: Embedding vector

        Returns:
            Created DeveloperReport instance
        """
        report = DeveloperReport(
            user_id=user_id,
            raw_data=raw_data,
            embedding=embedding
        )
        self.db.add(report)
        self.db.commit()
        self.db.refresh(report)
        return report

    def get_by_user_id(self, user_id: str) -> Optional[DeveloperReport]:
        """
        Get developer report by user_id.

        Args:
            user_id: Unique user identifier

        Returns:
            DeveloperReport if found, None otherwise
        """
        return self.db.query(DeveloperReport).filter(
            DeveloperReport.user_id == user_id
        ).first()

    def get_all(self, limit: int = 100, offset: int = 0) -> List[DeveloperReport]:
        """
        Get all developer reports with pagination.

        Args:
            limit: Maximum number of results
            offset: Number of results to skip

        Returns:
            List of DeveloperReport instances
        """
        return self.db.query(DeveloperReport).limit(limit).offset(offset).all()

    def update(
        self,
        user_id: str,
        raw_data: Dict[str, Any],
        embedding: List[float]
    ) -> Optional[DeveloperReport]:
        """
        Update existing developer report.

        Args:
            user_id: Unique user identifier
            raw_data: Updated raw JSON data
            embedding: Updated embedding vector

        Returns:
            Updated DeveloperReport if found, None otherwise
        """
        report = self.get_by_user_id(user_id)
        if report:
            report.raw_data = raw_data
            report.embedding = embedding
            self.db.commit()
            self.db.refresh(report)
        return report

    def delete(self, user_id: str) -> bool:
        """
        Delete developer report by user_id.

        Args:
            user_id: Unique user identifier

        Returns:
            True if deleted, False if not found
        """
        report = self.get_by_user_id(user_id)
        if report:
            self.db.delete(report)
            self.db.commit()
            return True
        return False

    def hybrid_search(
        self,
        query_embedding: List[float],
        required_languages: Optional[List[str]] = None,
        required_frameworks: Optional[List[str]] = None,
        required_databases: Optional[List[str]] = None,
        min_duration_months: Optional[int] = None,
        top_k: int = 5,
        similarity_threshold: float = 0.7,
    ) -> List[Dict[str, Any]]:
        """
        DEPRECATED: Use vector_search() instead.

        Perform hybrid search: SQL filtering + vector similarity ranking.

        This method is deprecated in favor of pure vector search (vector_search()).
        Tech stack matching should be handled by rule-based logic in the application layer.

        Two-stage strategy:
        1. Stage 1 (SQL Filter): Filter by hard requirements using JSONB operators
        2. Stage 2 (Vector Rank): Rank by cosine similarity

        Args:
            query_embedding: Query embedding vector
            required_languages: Required programming languages (OR condition)
            required_frameworks: Required frameworks (OR condition)
            required_databases: Required databases (OR condition)
            min_duration_months: Minimum project duration
            top_k: Number of top results to return
            similarity_threshold: Minimum similarity score (0-1)

        Returns:
            List of dicts with keys: id, user_id, raw_data, similarity_score
        """
        logger.warning(
            "hybrid_search() is deprecated. Use vector_search() instead. "
            "Tech stack matching should be handled in the application layer."
        )
        # Build WHERE clauses
        where_clauses = []
        params = {
            "query_embedding": query_embedding,
            "top_k": top_k,
            "similarity_threshold": similarity_threshold,
        }

        # Filter by required languages (contains any)
        if required_languages:
            where_clauses.append(
                "raw_data->'tech_stack'->'languages' ?| :required_languages"
            )
            params["required_languages"] = required_languages

        # Filter by required frameworks (contains any)
        if required_frameworks:
            where_clauses.append(
                "raw_data->'tech_stack'->'frameworks' ?| :required_frameworks"
            )
            params["required_frameworks"] = required_frameworks

        # Filter by required databases (contains any)
        if required_databases:
            where_clauses.append(
                "raw_data->'tech_stack'->'databases' ?| :required_databases"
            )
            params["required_databases"] = required_databases

        # Filter by minimum duration
        if min_duration_months is not None:
            where_clauses.append(
                "(raw_data->'project_info'->>'duration_months')::int >= :min_duration_months"
            )
            params["min_duration_months"] = min_duration_months

        # Add similarity threshold filter
        where_clauses.append(
            "(1 - (embedding <=> CAST(:query_embedding AS vector))) >= :similarity_threshold"
        )

        # Combine WHERE clauses
        where_sql = " AND ".join(where_clauses) if where_clauses else "TRUE"

        # Build complete query
        query_sql = f"""
        SELECT
            id,
            user_id,
            raw_data,
            created_at,
            updated_at,
            1 - (embedding <=> CAST(:query_embedding AS vector)) AS similarity_score
        FROM developer_reports
        WHERE {where_sql}
        ORDER BY embedding <=> CAST(:query_embedding AS vector)
        LIMIT :top_k
        """

        # Execute query
        try:
            result = self.db.execute(text(query_sql), params)
            rows = result.fetchall()

            # Convert to list of dicts
            results = []
            for row in rows:
                results.append({
                    "id": row[0],
                    "user_id": row[1],
                    "raw_data": row[2],
                    "created_at": row[3],
                    "updated_at": row[4],
                    "similarity_score": float(row[5]),
                })

            logger.info(
                f"Hybrid search returned {len(results)} results "
                f"(threshold: {similarity_threshold}, top_k: {top_k})"
            )

            return results

        except Exception as e:
            logger.error(f"Error in hybrid_search: {str(e)}")
            raise

    def vector_search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        similarity_threshold: float = 0.7,
    ) -> List[Dict[str, Any]]:
        """
        Perform pure vector similarity search without SQL filtering.

        This method only uses vector similarity for ranking, without any
        tech stack or duration filtering. Tech stack matching is handled
        by rule-based logic in the Spring server.

        Args:
            query_embedding: Query embedding vector
            top_k: Number of top results to return
            similarity_threshold: Minimum similarity score (0-1)

        Returns:
            List of dicts with keys: id, user_id, raw_data, similarity_score
        """
        params = {
            "query_embedding": query_embedding,
            "top_k": top_k,
            "similarity_threshold": similarity_threshold,
        }

        # Pure vector search query (no SQL filters)
        query_sql = """
        SELECT
            id,
            user_id,
            raw_data,
            created_at,
            updated_at,
            1 - (embedding <=> CAST(:query_embedding AS vector)) AS similarity_score
        FROM developer_reports
        WHERE (1 - (embedding <=> CAST(:query_embedding AS vector))) >= :similarity_threshold
        ORDER BY embedding <=> CAST(:query_embedding AS vector)
        LIMIT :top_k
        """

        try:
            result = self.db.execute(text(query_sql), params)
            rows = result.fetchall()

            # Convert to list of dicts
            results = []
            for row in rows:
                results.append({
                    "id": row[0],
                    "user_id": row[1],
                    "raw_data": row[2],
                    "created_at": row[3],
                    "updated_at": row[4],
                    "similarity_score": float(row[5]),
                })

            logger.info(
                f"Vector search returned {len(results)} results "
                f"(threshold: {similarity_threshold}, top_k: {top_k})"
            )

            return results

        except Exception as e:
            logger.error(f"Error in vector_search: {str(e)}")
            raise

    def count(self) -> int:
        """
        Count total number of developer reports.

        Returns:
            Total count
        """
        return self.db.query(DeveloperReport).count()
