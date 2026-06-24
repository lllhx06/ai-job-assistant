"""
岗位 JD 分析页面控制器。
"""

from flask import Blueprint, g, render_template, request

from app.utils.auth import login_required


jd_page_blueprint = Blueprint("jd_pages", __name__)


@jd_page_blueprint.get("/")
@login_required
def index():
    """
    岗位 JD 分析页面。
    """

    return render_template(
        "jd/index.html",
        user=g.current_user,
        prefill_jd_text=(request.args.get("jd_text", default="", type=str) or "").strip(),
    )
