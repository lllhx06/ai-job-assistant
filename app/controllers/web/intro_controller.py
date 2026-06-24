"""
自我介绍生成页面控制器。
"""

from flask import Blueprint, g, render_template, request

from app.utils.auth import login_required


intro_page_blueprint = Blueprint("intro_pages", __name__)


@intro_page_blueprint.get("/")
@login_required
def index():
    """
    自我介绍生成页面。
    """

    return render_template(
        "intro/index.html",
        user=g.current_user,
        prefill_target_role=(request.args.get("target_role", default="", type=str) or "").strip(),
        prefill_major=(request.args.get("major", default="", type=str) or "").strip(),
        prefill_education=(request.args.get("education", default="", type=str) or "").strip(),
        prefill_project_experience=(request.args.get("project_experience", default="", type=str) or "").strip(),
    )
