"""
工作台页面控制器。
"""

from flask import Blueprint, g, render_template

from app.services.user_service import UserService
from app.utils.auth import login_required


dashboard_blueprint = Blueprint("dashboard", __name__)


@dashboard_blueprint.get("/")
@login_required
def index():
    """
    当前阶段的最小工作台页面。
    """

    dashboard_payload = UserService.get_dashboard_payload(g.current_user.id)
    return render_template(
        "dashboard/index.html",
        user=dashboard_payload["user"],
        usage_summary=dashboard_payload["usage_summary"],
    )
