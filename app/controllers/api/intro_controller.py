"""
自我介绍生成接口控制器。
"""

from flask import Blueprint, request

from app.schemas.intro import validate_intro_payload
from app.services.intro_service import IntroGenerationService
from app.services.report_service import ReportService
from app.services.usage_service import UsageService
from app.utils.auth import get_current_user
from app.utils.response import error_response, success_response


intro_api_blueprint = Blueprint("intro_api", __name__)


@intro_api_blueprint.post("/generate")
def generate_intro():
    """
    生成自我介绍。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    payload, error = validate_intro_payload(request.get_json(silent=True) or {})
    if error:
        return error

    allowed, quota_summary = UsageService.check_quota(current_user.id, "intro_generation", current_user=current_user)
    if not allowed:
        return error_response(
            "今日免费额度已用完，请明天再试或升级套餐",
            status_code=403,
            data=quota_summary,
        )

    result = IntroGenerationService.generate(**payload)
    report = ReportService.create_report(
        user_id=current_user.id,
        feature_key="intro_generation",
        title=f"{payload['target_role']} 自我介绍报告",
        input_summary=f"专业：{payload['major']}｜学历：{payload['education']}",
        result_payload=result,
    )
    UsageService.record_usage(
        user_id=current_user.id,
        feature_key="intro_generation",
        request_summary=f"{payload['target_role']}｜{payload['major']}",
        result_summary=result.get("summary", "自我介绍生成完成"),
    )
    result["report_id"] = report.id
    return success_response(message="自我介绍生成完成", data=result)
