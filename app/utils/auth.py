"""
登录态工具。

当前阶段采用 Session 方案，原因是：
1. 与服务端模板页面搭配最直接
2. 不需要额外处理浏览器端 token 存储
3. 后续切换 JWT 时，控制器边界依然可以复用
"""

from functools import wraps

from flask import current_app, g, redirect, session, url_for

from app.repositories.user_repository import UserRepository


def login_user(user_id: int) -> None:
    """
    将用户 ID 写入会话。
    """

    session["user_id"] = user_id


def logout_user() -> None:
    """
    清理当前登录态。
    """

    session.pop("user_id", None)


def get_current_user():
    """
    获取当前登录用户对象。
    """

    user_id = session.get("user_id")
    if not user_id:
        return None
    return UserRepository.get_by_id(user_id)


def is_admin_user(user) -> bool:
    """
    判断当前用户是否属于后台管理员。
    """

    if not user:
        return False

    admin_emails = current_app.config.get("ADMIN_EMAILS", [])
    return user.email.strip().lower() in admin_emails


def login_required(view_func):
    """
    保护需要登录后才能访问的页面。
    """

    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if not get_current_user():
            return redirect(url_for("auth_pages.login_page"))
        return view_func(*args, **kwargs)

    return wrapped_view


def admin_required(view_func):
    """
    保护需要管理员身份才能访问的页面。
    """

    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        current_user = get_current_user()
        if not current_user:
            return redirect(url_for("auth_pages.login_page"))
        if not is_admin_user(current_user):
            return redirect(url_for("dashboard.index"))
        return view_func(*args, **kwargs)

    return wrapped_view


def inject_current_user():
    """
    在每次请求开始时，将当前用户挂到 g 对象，方便模板直接读取。
    """

    g.current_user = get_current_user()
    g.is_admin = is_admin_user(g.current_user)
