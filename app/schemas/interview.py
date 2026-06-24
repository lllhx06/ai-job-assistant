"""
面试题生成请求校验。
"""

from app.utils.response import error_response


def validate_interview_payload(payload: dict):
    """
    校验面试题生成参数。
    """

    role_name = (payload.get("role_name") or "").strip()
    jd_text = (payload.get("jd_text") or "").strip()

    if not role_name:
        return None, error_response("请输入岗位名称")

    return {
        "role_name": role_name,
        "jd_text": jd_text,
    }, None
