"""
账号模块请求校验。

当前先用轻量方式手动校验，后续若字段增多，可再引入专门的 schema 库。
"""

from app.utils.response import error_response


def validate_register_payload(payload: dict):
    """
    校验注册请求数据。
    """

    email = (payload.get("email") or "").strip().lower()
    nickname = (payload.get("nickname") or "").strip()
    password = (payload.get("password") or "").strip()

    if not email:
        return None, error_response("请输入邮箱")
    if "@" not in email:
        return None, error_response("邮箱格式不正确")
    if not nickname:
        return None, error_response("请输入昵称")
    if len(nickname) > 50:
        return None, error_response("昵称长度不能超过50个字符")
    if len(password) < 6:
        return None, error_response("密码长度不能少于6位")

    return {
        "email": email,
        "nickname": nickname,
        "password": password,
    }, None


def validate_login_payload(payload: dict):
    """
    校验登录请求数据。
    """

    email = (payload.get("email") or "").strip().lower()
    password = (payload.get("password") or "").strip()

    if not email:
        return None, error_response("请输入邮箱")
    if not password:
        return None, error_response("请输入密码")

    return {
        "email": email,
        "password": password,
    }, None
