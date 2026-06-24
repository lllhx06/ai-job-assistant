"""
后台管理页面控制器。
"""

from flask import Blueprint, render_template

from app.services.admin_service import AdminService
from app.utils.auth import admin_required


admin_page_blueprint = Blueprint("admin_pages", __name__)


@admin_page_blueprint.get("/")
@admin_required
def index():
    """
    渲染后台管理 Lite 页面。
    """

    payload = AdminService.build_dashboard_payload()
    return render_template("admin/index.html", admin_payload=payload)

