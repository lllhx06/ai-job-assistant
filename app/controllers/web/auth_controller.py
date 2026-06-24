"""
账号页面控制器。
"""

from flask import Blueprint, g, redirect, render_template, url_for


auth_page_blueprint = Blueprint("auth_pages", __name__)


@auth_page_blueprint.get("/login")
def login_page():
    """
    登录页面。
    """

    if getattr(g, "current_user", None):
        return redirect(url_for("dashboard.index"))

    return render_template("auth/login.html")


@auth_page_blueprint.get("/register")
def register_page():
    """
    注册页面。
    """

    if getattr(g, "current_user", None):
        return redirect(url_for("dashboard.index"))

    return render_template("auth/register.html")
