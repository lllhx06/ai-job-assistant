"""
Flask 应用工厂入口。

应用工厂模式的好处：
1. 便于区分开发、测试、生产环境配置。
2. 方便后续引入数据库、缓存、异步任务等组件。
3. 单元测试时可以按需创建隔离应用实例。
"""

from flask import Flask
from werkzeug.exceptions import RequestEntityTooLarge

from app.config import get_config
from app.controllers import register_blueprints
from app.extensions import db
from app.models import mock_interview_session, report_record, usage_record, user  # noqa: F401
from app.utils.auth import inject_current_user
from app.utils.response import error_response


def create_app(config_name: str | None = None) -> Flask:
    """
    创建并初始化 Flask 应用。

    参数：
        config_name: 可选配置名称，未传时自动从环境变量读取。
    """

    app = Flask(
        __name__,
        static_folder="static",
        template_folder="templates",
    )

    # 加载项目配置。
    app.config.from_object(get_config(config_name))

    # 初始化数据库等扩展组件。
    db.init_app(app)

    # 为每个请求注入当前用户。
    app.before_request(inject_current_user)

    # 注册所有蓝图。
    register_blueprints(app)

    @app.errorhandler(RequestEntityTooLarge)
    def handle_file_too_large(_error):
        """
        上传文件过大时，返回统一且用户可理解的错误提示。
        """

        max_mb = int(app.config["MAX_CONTENT_LENGTH"] / (1024 * 1024))
        return error_response(f"上传文件过大，请控制在 {max_mb}MB 以内", status_code=413)

    # 当前阶段先自动建表，保证新同学拉下项目即可运行。
    with app.app_context():
        db.create_all()

    return app
