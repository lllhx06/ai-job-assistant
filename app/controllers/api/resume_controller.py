"""
简历优化接口控制器。
"""

from pathlib import Path
from uuid import uuid4

from flask import Blueprint, current_app, request
from werkzeug.utils import secure_filename

from app.schemas.resume import validate_resume_form
from app.services.report_service import ReportService
from app.services.resume_service import ResumeOptimizationService
from app.services.usage_service import UsageService
from app.utils.auth import get_current_user
from app.utils.pdf import ensure_pdf_extension, extract_text_from_pdf
from app.utils.response import error_response, success_response


resume_api_blueprint = Blueprint("resume_api", __name__)


@resume_api_blueprint.post("/upload")
def upload_resume():
    """
    上传并分析 PDF 简历。
    """

    current_user = get_current_user()
    if not current_user:
        return error_response("请先登录", status_code=401)

    uploaded_file = request.files.get("resume_file")
    target_role = request.form.get("target_role", "")
    jd_text = request.form.get("jd_text", "")

    validation_error = validate_resume_form(
        target_role=target_role,
        filename=uploaded_file.filename if uploaded_file else "",
    )
    if validation_error:
        return validation_error

    allowed, quota_summary = UsageService.check_quota(current_user.id, "resume_optimization", current_user=current_user)
    if not allowed:
        return error_response(
            "今日免费额度已用完，请明天再试或升级套餐",
            status_code=403,
            data=quota_summary,
        )

    if not ensure_pdf_extension(uploaded_file.filename):
        return error_response("当前仅支持上传 PDF 格式简历")

    storage_dir = Path(current_app.config["UPLOAD_ROOT"]) / "resumes"
    storage_dir.mkdir(parents=True, exist_ok=True)

    safe_name = secure_filename(uploaded_file.filename) or "resume.pdf"
    saved_path = storage_dir / f"{uuid4().hex}_{safe_name}"
    uploaded_file.save(saved_path)

    try:
        resume_text = extract_text_from_pdf(str(saved_path))
    except Exception:
        return error_response("PDF 解析失败，请确认简历文件内容正常")

    if len(resume_text.strip()) < 30:
        return error_response("简历内容提取结果过少，请尝试更清晰的 PDF 文件")

    result = ResumeOptimizationService.analyze(
        resume_text=resume_text,
        target_role=target_role.strip(),
        jd_text=jd_text.strip(),
    )
    result["resume_text_preview"] = resume_text[:300]
    report = ReportService.create_report(
        user_id=current_user.id,
        feature_key="resume_optimization",
        title=f"{target_role.strip()} 简历优化报告",
        input_summary=target_role.strip(),
        result_payload=result,
    )
    UsageService.record_usage(
        user_id=current_user.id,
        feature_key="resume_optimization",
        request_summary=target_role.strip(),
        result_summary=result.get("summary", "简历优化完成"),
    )
    result["report_id"] = report.id

    return success_response(message="简历分析完成", data=result)
