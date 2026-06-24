"""
面试题生成接口控制器。
"""

from flask import Blueprint, request

from app.schemas.interview import validate_interview_payload
from app.services.interview_service import InterviewQuestionService
from app.services.report_service import ReportService
from app.services.usage_service import UsageService
from app.utils.auth import get_current_user
from app.utils.response import error_response, success_response


interview_api_blueprint = Blueprint("interview_api", __name__)


@interview_api_blueprint.post("/questions")
def generate_questions():
    """
    生成面试题。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    payload, error = validate_interview_payload(request.get_json(silent=True) or {})
    if error:
        return error

    allowed, quota_summary = UsageService.check_quota(current_user.id, "interview_questions", current_user=current_user)
    if not allowed:
        return error_response(
            "今日免费额度已用完，请明天再试或升级套餐",
            status_code=403,
            data=quota_summary,
        )

    result = InterviewQuestionService.generate(**payload)
    report = ReportService.create_report(
        user_id=current_user.id,
        feature_key="interview_questions",
        title=f"{payload['role_name']} 面试题报告",
        input_summary=payload["role_name"],
        result_payload=result,
    )
    UsageService.record_usage(
        user_id=current_user.id,
        feature_key="interview_questions",
        request_summary=payload["role_name"],
        result_summary=result.get("summary", "面试题生成完成"),
    )
    result["report_id"] = report.id
    return success_response(message="面试题生成完成", data=result)
