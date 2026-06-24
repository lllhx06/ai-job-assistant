"""
历史报告接口控制器。
"""

from flask import Blueprint, Response, request

from app.services.report_service import ReportService
from app.utils.auth import get_current_user
from app.utils.response import error_response, success_response


report_api_blueprint = Blueprint("report_api", __name__)


@report_api_blueprint.get("/")
def list_reports():
    """
    获取当前用户的历史报告列表。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    limit = request.args.get("limit", default=30, type=int) or 30
    page = request.args.get("page", default=1, type=int) or 1
    feature_key = (request.args.get("feature_key", default="", type=str) or "").strip()
    keyword = (request.args.get("keyword", default="", type=str) or "").strip()
    sort_by = (request.args.get("sort_by", default="created_desc", type=str) or "created_desc").strip()
    start_date = (request.args.get("start_date", default="", type=str) or "").strip()
    end_date = (request.args.get("end_date", default="", type=str) or "").strip()
    limit = max(1, min(limit, 100))
    reports = ReportService.list_reports(
        current_user.id,
        limit=limit,
        feature_key=feature_key or None,
        keyword=keyword or None,
        page=max(1, page),
        sort_by=sort_by,
        start_date=start_date or None,
        end_date=end_date or None,
    )
    return success_response(message="获取历史报告成功", data=reports)


@report_api_blueprint.get("/<int:report_id>")
def report_detail(report_id: int):
    """
    获取某一份报告详情。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    detail = ReportService.get_report_detail(current_user.id, report_id)
    if not detail:
        return error_response("未找到对应的历史报告", status_code=404)

    return success_response(message="获取报告详情成功", data=detail)


@report_api_blueprint.get("/<int:report_id>/export")
def export_report(report_id: int):
    """
    导出纯文本报告。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    exported_text = ReportService.export_report_text(current_user.id, report_id)
    if not exported_text:
        return error_response("未找到对应的历史报告", status_code=404)

    return Response(
        exported_text,
        mimetype="text/plain; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="report-{report_id}.txt"',
        },
    )


@report_api_blueprint.get("/<int:report_id>/export/pdf")
def export_report_pdf(report_id: int):
    """
    导出正式 PDF 报告。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    pdf_content = ReportService.export_report_pdf(current_user.id, report_id)
    if not pdf_content:
        return error_response("未找到对应的历史报告", status_code=404)

    return Response(
        pdf_content,
        mimetype="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="report-{report_id}.pdf"',
        },
    )


@report_api_blueprint.delete("/<int:report_id>")
def delete_report(report_id: int):
    """
    删除某一份历史报告。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    deleted = ReportService.delete_report(current_user.id, report_id)
    if not deleted:
        return error_response("未找到对应的历史报告", status_code=404)

    return success_response(message="历史报告删除成功")
