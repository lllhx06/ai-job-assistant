"""
岗位 JD 分析接口控制器。
"""

from flask import Blueprint, request

from app.schemas.jd import validate_jd_payload
from app.services.jd_service import JDAnalysisService
from app.services.report_service import ReportService
from app.services.usage_service import UsageService
from app.utils.auth import get_current_user
from app.utils.response import error_response, success_response


jd_api_blueprint = Blueprint("jd_api", __name__)


@jd_api_blueprint.post("/analyze")
def analyze_jd():
    """
    分析岗位 JD。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    payload, error = validate_jd_payload(request.get_json(silent=True) or {})
    if error:
        return error

    allowed, quota_summary = UsageService.check_quota(current_user.id, "jd_analysis", current_user=current_user)
    if not allowed:
        return error_response(
            "今日免费额度已用完，请明天再试或升级套餐",
            status_code=403,
            data=quota_summary,
        )

    result = JDAnalysisService.analyze(payload["jd_text"])
    report = ReportService.create_report(
        user_id=current_user.id,
        feature_key="jd_analysis",
        title="岗位 JD 分析报告",
        input_summary=payload["jd_text"].strip(),
        result_payload=result,
    )
    UsageService.record_usage(
        user_id=current_user.id,
        feature_key="jd_analysis",
        request_summary=payload["jd_text"][:80],
        result_summary=result.get("summary", "JD 分析完成"),
    )
    result["report_id"] = report.id
    return success_response(message="JD 分析完成", data=result)
