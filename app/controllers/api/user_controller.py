"""
用户接口控制器。
"""

from flask import Blueprint, request

from app.services.user_service import UserService
from app.services.usage_service import UsageService
from app.utils.auth import get_current_user
from app.utils.response import error_response, success_response


user_api_blueprint = Blueprint("user_api", __name__)


@user_api_blueprint.get("/profile")
def profile():
    """
    获取当前用户资料。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    user = UserService.get_profile(current_user.id)
    return success_response(
        message="获取用户资料成功",
        data={
            "user": user.to_dict(),
        },
    )


@user_api_blueprint.get("/usage-summary")
def usage_summary():
    """
    获取当前用户的额度摘要。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    summary = UsageService.build_dashboard_summary(current_user.id)
    return success_response(message="获取额度摘要成功", data=summary)


@user_api_blueprint.get("/history")
def history():
    """
    获取当前用户的最近使用记录。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    limit = request.args.get("limit", default=20, type=int) or 20
    limit = max(1, min(limit, 50))
    history_records = UsageService.list_history(current_user.id, limit=limit)
    return success_response(
        message="获取历史记录成功",
        data={
            "records": history_records,
        },
    )
