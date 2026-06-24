"""
模拟面试接口控制器。
"""

from flask import Blueprint, request

from app.schemas.mock_interview import (
    validate_mock_interview_reply_payload,
    validate_mock_interview_start_payload,
)
from app.services.mock_interview_service import MockInterviewService
from app.services.report_service import ReportService
from app.services.usage_service import UsageService
from app.utils.auth import get_current_user
from app.utils.response import error_response, success_response


mock_interview_api_blueprint = Blueprint("mock_interview_api", __name__)


@mock_interview_api_blueprint.post("/start")
def start_mock_interview():
    """
    开始一场新的模拟面试。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    payload, error = validate_mock_interview_start_payload(request.get_json(silent=True) or {})
    if error:
        return error

    allowed, quota_summary = UsageService.check_quota(current_user.id, "mock_interview", current_user=current_user)
    if not allowed:
        return error_response(
            "今日免费额度已用完，请明天再试或升级套餐",
            status_code=403,
            data=quota_summary,
        )

    result = MockInterviewService.start_session(
        user_id=current_user.id,
        role_name=payload["role_name"],
        jd_text=payload["jd_text"],
    )
    UsageService.record_usage(
        user_id=current_user.id,
        feature_key="mock_interview",
        request_summary=payload["role_name"],
        result_summary="模拟面试已开始",
    )
    return success_response(message="模拟面试已开始", data=result)


@mock_interview_api_blueprint.post("/reply")
def reply_mock_interview():
    """
    提交回答并继续面试。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    payload, error = validate_mock_interview_reply_payload(request.get_json(silent=True) or {})
    if error:
        return error

    result, error_message, status_code = MockInterviewService.reply(
        user_id=current_user.id,
        session_id=payload["session_id"],
        answer_text=payload["answer_text"],
    )
    if error_message:
        return error_response(error_message, status_code=status_code)

    success_message = "本轮回答已提交，面试继续进行中"
    if result["status"] == "completed":
        success_message = "本场模拟面试已完成"
        report_payload, _, _ = MockInterviewService.get_report(
            user_id=current_user.id,
            session_id=payload["session_id"],
        )
        if report_payload:
            report = ReportService.create_report(
                user_id=current_user.id,
                feature_key="mock_interview",
                title=f"{report_payload.get('role_name', '模拟面试')} 面试复盘报告",
                input_summary=report_payload.get("role_name", "模拟面试"),
                result_payload=report_payload,
            )
            result["report_id"] = report.id

    return success_response(message=success_message, data=result)


@mock_interview_api_blueprint.get("/report/<int:session_id>")
def get_mock_interview_report(session_id: int):
    """
    获取模拟面试最终报告。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    result, error_message, status_code = MockInterviewService.get_report(
        user_id=current_user.id,
        session_id=session_id,
    )
    if error_message:
        return error_response(error_message, status_code=status_code)

    return success_response(message="模拟面试报告获取成功", data=result)
