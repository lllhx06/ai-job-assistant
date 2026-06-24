"""
岗位 JD 分析请求校验。
"""

from app.utils.response import error_response


def validate_jd_payload(payload: dict):
    """
    校验 JD 分析请求参数。
    """

    jd_text = (payload.get("jd_text") or "").strip()

    if not jd_text:
        return None, error_response("请输入岗位 JD 内容")

    if len(jd_text) < 20:
        return None, error_response("岗位 JD 内容过短，请至少输入 20 个字符")

    return {"jd_text": jd_text}, None
