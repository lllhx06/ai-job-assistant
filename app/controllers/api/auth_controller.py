"""
账号 API 控制器。
"""

from flask import Blueprint, request

from app.schemas.auth import validate_login_payload, validate_register_payload
from app.services.auth_service import AuthService
from app.utils.auth import login_user, logout_user
from app.utils.response import error_response, success_response


auth_api_blueprint = Blueprint("auth_api", __name__)


@auth_api_blueprint.post("/register")
def register():
    """
    注册接口。
    """

    payload, error = validate_register_payload(request.get_json(silent=True) or {})
    if error:
        return error

    try:
        user = AuthService.register(**payload)
        login_user(user.id)
        return success_response(
            message="注册成功",
            data={
                "user": user.to_dict(),
            },
        )
    except ValueError as exc:
        return error_response(str(exc))


@auth_api_blueprint.post("/login")
def login():
    """
    登录接口。
    """

    payload, error = validate_login_payload(request.get_json(silent=True) or {})
    if error:
        return error

    try:
        user = AuthService.login(**payload)
        login_user(user.id)
        return success_response(
            message="登录成功",
            data={
                "user": user.to_dict(),
            },
        )
    except ValueError as exc:
        return error_response(str(exc), status_code=401)


@auth_api_blueprint.post("/logout")
def logout():
    """
    退出登录接口。
    """

    logout_user()
    return success_response(message="退出登录成功")
