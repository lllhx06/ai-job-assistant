"""
简历优化请求校验。
"""

from app.utils.response import error_response


def validate_resume_form(target_role: str, filename: str):
    """
    校验简历优化表单参数。
    """

    role = (target_role or "").strip()
    if not role:
        return error_response("请输入目标岗位")

    if not filename:
        return error_response("请上传 PDF 简历")

    return None
