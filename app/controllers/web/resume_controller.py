"""
简历优化页面控制器。
"""

from flask import Blueprint, g, render_template, request

from app.utils.auth import login_required


resume_page_blueprint = Blueprint("resume_pages", __name__)


@resume_page_blueprint.get("/")
@login_required
def index():
    """
    简历优化页面。
    """

    return render_template(
        "resume/index.html",
        user=g.current_user,
        prefill_target_role=(request.args.get("target_role", default="", type=str) or "").strip(),
        prefill_jd_text=(request.args.get("jd_text", default="", type=str) or "").strip(),
    )
