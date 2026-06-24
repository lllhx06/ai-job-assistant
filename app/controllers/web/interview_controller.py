"""
面试题生成页面控制器。
"""

from flask import Blueprint, g, render_template, request

from app.utils.auth import login_required


interview_page_blueprint = Blueprint("interview_pages", __name__)


@interview_page_blueprint.get("/")
@login_required
def index():
    """
    面试题生成页面。
    """

    return render_template(
        "interview/index.html",
        user=g.current_user,
        prefill_role_name=(request.args.get("role_name", default="", type=str) or "").strip(),
        prefill_jd_text=(request.args.get("jd_text", default="", type=str) or "").strip(),
    )
