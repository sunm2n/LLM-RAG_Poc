"""Prompt builder service for converting JSON to semantic text."""
from typing import List, Optional
from app.models.domain import DeveloperReportData


class PromptBuilder:
    """Builds semantic text prompts from developer report data."""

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

        # 2. Key Implementations (Most Important)
        if report.key_implementations:
            impl_texts = []
            for impl in report.key_implementations:
                tech_str = ""
                if impl.technologies:
                    tech_str = f" ({', '.join(impl.technologies)}를 활용)"
                impl_texts.append(f"{impl.title}: {impl.description}{tech_str}")

            sections.append(
                "주요 구현 사항으로 " + ". ".join(impl_texts) + "."
            )

        # 3. Tech Stack
        tech = report.tech_stack
        tech_parts = []

        if tech.languages:
            tech_parts.append(f"프로그래밍 언어로 {', '.join(tech.languages)}를 사용했습니다")

        if tech.frameworks:
            tech_parts.append(f"프레임워크는 {', '.join(tech.frameworks)}를 활용했습니다")

        if tech.databases:
            tech_parts.append(f"데이터베이스는 {', '.join(tech.databases)}를 사용했습니다")

        if tech.tools:
            tech_parts.append(f"개발 도구로 {', '.join(tech.tools)}를 사용했습니다")

        if tech_parts:
            sections.append(". ".join(tech_parts) + ".")

        # 4. AI Recommendations
        if report.ai_evaluation and report.ai_evaluation.recommendations:
            sections.append(
                f"{', '.join(report.ai_evaluation.recommendations)} 분야에 "
                f"적합한 역량을 갖추게 되었습니다."
            )

        # 5. Strengths
        if report.ai_evaluation and report.ai_evaluation.strengths:
            sections.append(
                f"강점으로는 {', '.join(report.ai_evaluation.strengths)}가 있습니다."
            )

        # 6. Additional Notes
        if report.additional_notes:
            sections.append(report.additional_notes)

        return " ".join(sections)

    @staticmethod
    def build_search_query_text(
        project_description: str,
        required_languages: Optional[List[str]] = None,
        required_frameworks: Optional[List[str]] = None,
        required_databases: Optional[List[str]] = None,
        min_duration_months: Optional[int] = None,
    ) -> str:
        """
        Build search query text from project requirements.

        Args:
            project_description: Natural language project description
            required_languages: Required programming languages
            required_frameworks: Required frameworks
            required_databases: Required databases
            min_duration_months: Minimum project duration

        Returns:
            Search query text optimized for semantic matching
        """
        query_parts = [project_description]

        if required_languages:
            query_parts.append(
                f"{', '.join(required_languages)} 개발 경험이 필요합니다."
            )

        if required_frameworks:
            query_parts.append(
                f"{', '.join(required_frameworks)} 프레임워크 경험이 필요합니다."
            )

        if required_databases:
            query_parts.append(
                f"{', '.join(required_databases)} 데이터베이스 경험이 필요합니다."
            )

        if min_duration_months:
            query_parts.append(
                f"최소 {min_duration_months}개월 이상의 프로젝트 경험이 필요합니다."
            )

        return " ".join(query_parts)
