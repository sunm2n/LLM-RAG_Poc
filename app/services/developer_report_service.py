"""Service for developer report CRUD operations."""
import logging
import json
from pathlib import Path
from typing import List, Dict, Any, Optional

from app.models.domain import DeveloperReportData, DeveloperReport
from app.repositories.developer_repository import DeveloperRepository
from app.services.prompt_builder import PromptBuilder
from app.services.embedding_service import embedding_service

logger = logging.getLogger(__name__)


class DeveloperReportService:
    """Business logic for developer report operations."""

    def __init__(self, repository: DeveloperRepository):
        """Initialize service with repository."""
        self.repository = repository
        self.prompt_builder = PromptBuilder()

    def create_from_json(
        self,
        user_id: str,
        json_data: Dict[str, Any]
    ) -> DeveloperReport:
        """
        Create developer report from JSON data.

        Process:
        1. Validate JSON against schema
        2. Generate semantic text
        3. Generate embedding
        4. Store in database

        Args:
            user_id: Unique user identifier
            json_data: Raw JSON data

        Returns:
            Created DeveloperReport instance

        Raises:
            ValueError: If JSON validation fails
            Exception: If embedding generation or database operation fails
        """
        # Validate JSON data
        try:
            report_data = DeveloperReportData(**json_data)
        except Exception as e:
            raise ValueError(f"Invalid JSON structure: {str(e)}")

        # Generate semantic text
        semantic_text = self.prompt_builder.build_developer_profile_text(report_data)
        logger.info(f"Generated semantic text for {user_id}: {semantic_text[:100]}...")

        # Generate embedding
        try:
            embedding = embedding_service.generate_embedding(semantic_text)
        except Exception as e:
            raise Exception(f"Failed to generate embedding: {str(e)}")

        # Check if report already exists
        existing_report = self.repository.get_by_user_id(user_id)
        if existing_report:
            # Update existing report
            logger.info(f"Updating existing report for {user_id}")
            return self.repository.update(user_id, json_data, embedding)
        else:
            # Create new report
            logger.info(f"Creating new report for {user_id}")
            return self.repository.create(user_id, json_data, embedding)

    def ingest_from_folder(self, folder_path: str) -> Dict[str, Any]:
        """
        Ingest all JSON files from a folder.

        Args:
            folder_path: Path to folder containing JSON files

        Returns:
            Dict with keys: success, ingested_count, failed_count, errors
        """
        folder = Path(folder_path)

        if not folder.exists() or not folder.is_dir():
            return {
                "success": False,
                "ingested_count": 0,
                "failed_count": 0,
                "errors": [f"Folder not found: {folder_path}"]
            }

        # Find all JSON files
        json_files = list(folder.glob("*.json"))

        if not json_files:
            return {
                "success": False,
                "ingested_count": 0,
                "failed_count": 0,
                "errors": [f"No JSON files found in {folder_path}"]
            }

        ingested_count = 0
        failed_count = 0
        errors = []

        for json_file in json_files:
            try:
                # Extract user_id from filename (e.g., user_001.json -> user_001)
                user_id = json_file.stem

                # Read JSON file
                with open(json_file, 'r', encoding='utf-8') as f:
                    json_data = json.load(f)

                # Create report
                self.create_from_json(user_id, json_data)
                ingested_count += 1
                logger.info(f"Successfully ingested {json_file.name}")

            except Exception as e:
                failed_count += 1
                error_msg = f"{json_file.name}: {str(e)}"
                errors.append(error_msg)
                logger.error(f"Failed to ingest {json_file.name}: {str(e)}")

        return {
            "success": failed_count == 0,
            "ingested_count": ingested_count,
            "failed_count": failed_count,
            "errors": errors
        }

    def get_by_user_id(self, user_id: str) -> Optional[DeveloperReport]:
        """
        Get developer report by user_id.

        Args:
            user_id: Unique user identifier

        Returns:
            DeveloperReport if found, None otherwise
        """
        return self.repository.get_by_user_id(user_id)

    def get_all(self, limit: int = 100, offset: int = 0) -> List[DeveloperReport]:
        """
        Get all developer reports with pagination.

        Args:
            limit: Maximum number of results
            offset: Number of results to skip

        Returns:
            List of DeveloperReport instances
        """
        return self.repository.get_all(limit, offset)

    def delete(self, user_id: str) -> bool:
        """
        Delete developer report by user_id.

        Args:
            user_id: Unique user identifier

        Returns:
            True if deleted, False if not found
        """
        return self.repository.delete(user_id)

    def count(self) -> int:
        """
        Count total number of developer reports.

        Returns:
            Total count
        """
        return self.repository.count()
