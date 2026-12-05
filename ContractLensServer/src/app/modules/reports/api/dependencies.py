from typing import cast

from fastapi import Request

from app.modules.reports.application.use_cases import GenerateAnalysisReport


def get_generate_analysis_report(request: Request) -> GenerateAnalysisReport:
    return cast("GenerateAnalysisReport", request.app.state.generate_analysis_report)
