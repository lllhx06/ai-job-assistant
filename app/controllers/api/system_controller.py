"""
系统级接口控制器。

这一层只负责接收请求和组织响应，不承载复杂业务逻辑。
"""

from flask import Blueprint, current_app

from app.utils.response import success_response


system_blueprint = Blueprint("system", __name__)


@system_blueprint.get("/health")
def health_check():
    """
    健康检查接口。

    用途：
    1. 本地开发时快速确认服务是否存活。
    2. 未来部署到服务器时，可供负载均衡和监控系统探活。
    """

    return success_response(
        message="服务运行正常",
        data={
            "status": "ok",
            "app_name": current_app.config["APP_NAME"],
            # 直接读取配置环境名，避免 testing 环境被误判为 production。
            "environment": current_app.config["APP_ENV"],
        },
    )
