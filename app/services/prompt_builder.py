"""Prompt builder service for converting JSON to semantic text."""
from typing import List, Optional
from app.models.domain import DeveloperReportData


class PromptBuilder:
    """Builds semantic text prompts from developer report data."""

    @staticmethod
    def build_project_text(
        name: str,
        description: str,
        expected_duration_months: Optional[int] = None
    ) -> str:
        """
        Convert project information to text for embedding (excludes tech stack).

        Args:
            name: Project name
            description: Project description
            expected_duration_months: Expected duration in months

        Returns:
            Semantic text representation optimized for domain matching
        """
        sections = [description]

        if expected_duration_months:
            sections.append(f"예상 기간은 {expected_duration_months}개월입니다.")

        return " ".join(sections)

    @staticmethod
    def build_developer_profile_text(report: DeveloperReportData) -> str:
        """
        Convert developer report JSON to 1st-person narrative text for embedding.

        Priority:
        1. Project overview (name, role, duration)
        2. Key implementations (actual work done)
        3. Tech stack (context)
        4. AI recommendations (suitable domains)

        Args:
            report: Developer report data

        Returns:
            Semantic text representation optimized for search
        """
        sections = []

        # 1. Project Overview
        project = report.project_info
        sections.append(
            f"저는 {project.name} 프로젝트에서 {project.role}로 "
            f"{project.duration_months}개월간 참여했습니다. "
            f"{project.summary}"
        )

        # 2. Key Implementations (Most Important) - tech stack removed
        if report.key_implementations:
            impl_texts = []
            for impl in report.key_implementations:
                impl_texts.append(f"{impl.title}: {impl.description}")

            sections.append(
                "주요 구현 사항으로 " + ". ".join(impl_texts) + "."
            )

        # 3. AI Recommendations (Tech Stack section removed)
        if report.ai_evaluation and report.ai_evaluation.recommendations:
            sections.append(
                f"{', '.join(report.ai_evaluation.recommendations)} 분야에 "
                f"적합한 역량을 갖추게 되었습니다."
            )

        # 4. Strengths
        if report.ai_evaluation and report.ai_evaluation.strengths:
            sections.append(
                f"강점으로는 {', '.join(report.ai_evaluation.strengths)}가 있습니다."
            )

        # 5. Additional Notes
        if report.additional_notes:
            sections.append(report.additional_notes)

        return " ".join(sections)
