"""
模拟面试页面控制器。
"""

from flask import Blueprint, g, render_template, request

from app.utils.auth import login_required


mock_interview_page_blueprint = Blueprint("mock_interview_pages", __name__)


@mock_interview_page_blueprint.get("/")
@login_required
def index():
    """
    模拟面试页面。
    """

    return render_template(
        "mock_interview/index.html",
        user=g.current_user,
        prefill_role_name=(request.args.get("role_name", default="", type=str) or "").strip(),
        prefill_jd_text=(request.args.get("jd_text", default="", type=str) or "").strip(),
    )
