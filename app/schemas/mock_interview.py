"""
模拟面试参数校验。
"""

from app.utils.response import error_response


def validate_mock_interview_start_payload(payload: dict):
    """
    校验开始面试的参数。
    """

    role_name = (payload.get("role_name") or "").strip()
    jd_text = (payload.get("jd_text") or "").strip()

    if not role_name:
        return None, error_response("请输入岗位名称")

    return {
        "role_name": role_name,
        "jd_text": jd_text,
    }, None


def validate_mock_interview_reply_payload(payload: dict):
    """
    校验回答面试的参数。
    """

    session_id = payload.get("session_id")
    answer_text = (payload.get("answer_text") or "").strip()

    if not session_id:
        return None, error_response("缺少面试会话编号")

    try:
        session_id = int(session_id)
    except (TypeError, ValueError):
        return None, error_response("面试会话编号格式错误")

    if not answer_text:
        return None, error_response("请输入你的回答内容")

    if len(answer_text) < 8:
        return None, error_response("回答内容过短，请尽量展开到至少 8 个字符")

    return {
        "session_id": session_id,
        "answer_text": answer_text,
    }, None

