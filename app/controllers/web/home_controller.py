"""
首页控制器。

首页先承担两个目标：
1. 证明模板与静态资源链路是正常的。
2. 提前建立产品品牌感和 SaaS 风格基调。
"""

from flask import Blueprint, current_app, g, render_template


home_blueprint = Blueprint("home", __name__)


@home_blueprint.get("/")
def index():
    """
    渲染首页。
    """

    return render_template(
        "home/index.html",
        app_name=current_app.config["APP_NAME"],
        current_user=getattr(g, "current_user", None),
    )
