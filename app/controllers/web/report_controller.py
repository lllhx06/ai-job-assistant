"""
历史报告页面控制器。
"""

from flask import Blueprint, abort, g, render_template, request

from app.services.report_service import ReportService
from app.utils.auth import login_required


report_page_blueprint = Blueprint("report_pages", __name__)


@report_page_blueprint.get("/")
@login_required
def index():
    """
    历史报告列表页。
    """

    feature_key = (request.args.get("feature_key", default="", type=str) or "").strip()
    keyword = (request.args.get("keyword", default="", type=str) or "").strip()
    sort_by = (request.args.get("sort_by", default="created_desc", type=str) or "created_desc").strip()
    start_date = (request.args.get("start_date", default="", type=str) or "").strip()
    end_date = (request.args.get("end_date", default="", type=str) or "").strip()
    page = request.args.get("page", default=1, type=int) or 1
    report_listing = ReportService.list_reports(
        g.current_user.id,
        limit=8,
        feature_key=feature_key or None,
        keyword=keyword or None,
        page=max(1, page),
        sort_by=sort_by,
        start_date=start_date or None,
        end_date=end_date or None,
    )
    return render_template(
        "reports/index.html",
        user=g.current_user,
        reports=report_listing["items"],
        pagination=report_listing["pagination"],
        selected_feature_key=feature_key,
        selected_keyword=keyword,
        selected_sort_by=report_listing["filters"]["sort_by"],
        selected_start_date=report_listing["filters"]["start_date"],
        selected_end_date=report_listing["filters"]["end_date"],
        feature_options=ReportService.FEATURE_NAMES,
        sort_options=report_listing["sort_options"],
    )


@report_page_blueprint.get("/<int:report_id>")
@login_required
def detail(report_id: int):
    """
    历史报告详情页。
    """

    detail_payload = ReportService.get_report_detail(g.current_user.id, report_id)
    if not detail_payload:
        abort(404)

    report_view = ReportService.build_report_view_model(detail_payload)
    return render_template(
        "reports/detail.html",
        user=g.current_user,
        report=detail_payload,
        report_view=report_view,
    )
