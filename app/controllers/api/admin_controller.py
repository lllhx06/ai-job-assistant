"""
后台管理接口控制器。
"""

from flask import Blueprint

from app.services.admin_service import AdminService
from app.utils.auth import get_current_user, is_admin_user
from app.utils.response import error_response, success_response


admin_api_blueprint = Blueprint("admin_api", __name__)


@admin_api_blueprint.get("/dashboard")
def dashboard():
    """
    获取后台管理看板数据。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    if not is_admin_user(current_user):
        return error_response("你没有后台访问权限", status_code=403)

    payload = AdminService.build_dashboard_payload()
    return success_response(message="获取后台看板成功", data=payload)
