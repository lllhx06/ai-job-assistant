"""
统一响应格式工具。

统一响应结构的价值：
1. 前端处理更简单，不需要每个接口单独适配。
2. 后续接入错误码、国际化、埋点时更容易扩展。
"""

from flask import jsonify


def success_response(message: str = "success", data: dict | list | None = None, code: int = 0):
    """
    返回统一的成功响应。
    """

    return (
        jsonify(
            {
                "code": code,
                "message": message,
                "data": data or {},
            }
        ),
        200,
    )


def error_response(message: str = "error", code: int = 1, status_code: int = 400, data: dict | None = None):
    """
    返回统一的错误响应。
    """

    return (
        jsonify(
            {
                "code": code,
                "message": message,
                "data": data or {},
            }
        ),
        status_code,
    )
