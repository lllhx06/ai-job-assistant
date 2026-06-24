"""
控制器模块统一出口。

通过集中注册蓝图，后续新增模块时只需要在这里挂载即可。
"""

from flask import Flask

from app.controllers.api.auth_controller import auth_api_blueprint
from app.controllers.api.admin_controller import admin_api_blueprint
from app.controllers.api.intro_controller import intro_api_blueprint
from app.controllers.api.interview_controller import interview_api_blueprint
from app.controllers.api.jd_controller import jd_api_blueprint
from app.controllers.api.mock_interview_controller import mock_interview_api_blueprint
from app.controllers.api.report_controller import report_api_blueprint
from app.controllers.api.resume_controller import resume_api_blueprint
from app.controllers.api.system_controller import system_blueprint
from app.controllers.api.user_controller import user_api_blueprint
from app.controllers.web.auth_controller import auth_page_blueprint
from app.controllers.web.admin_controller import admin_page_blueprint
from app.controllers.web.dashboard_controller import dashboard_blueprint
from app.controllers.web.home_controller import home_blueprint
from app.controllers.web.intro_controller import intro_page_blueprint
from app.controllers.web.interview_controller import interview_page_blueprint
from app.controllers.web.jd_controller import jd_page_blueprint
from app.controllers.web.mock_interview_controller import mock_interview_page_blueprint
from app.controllers.web.report_controller import report_page_blueprint
from app.controllers.web.resume_controller import resume_page_blueprint


def register_blueprints(app: Flask) -> None:
    """
    将项目中的所有蓝图注册到应用实例。
    """

    app.register_blueprint(home_blueprint)
    app.register_blueprint(admin_page_blueprint, url_prefix="/admin")
    app.register_blueprint(auth_page_blueprint, url_prefix="/auth")
    app.register_blueprint(dashboard_blueprint, url_prefix="/dashboard")
    app.register_blueprint(intro_page_blueprint, url_prefix="/intro")
    app.register_blueprint(interview_page_blueprint, url_prefix="/interview")
    app.register_blueprint(jd_page_blueprint, url_prefix="/jd")
    app.register_blueprint(mock_interview_page_blueprint, url_prefix="/mock-interview")
    app.register_blueprint(report_page_blueprint, url_prefix="/reports")
    app.register_blueprint(resume_page_blueprint, url_prefix="/resume")
    app.register_blueprint(admin_api_blueprint, url_prefix="/api/v1/admin")
    app.register_blueprint(auth_api_blueprint, url_prefix="/api/v1/auth")
    app.register_blueprint(intro_api_blueprint, url_prefix="/api/v1/intro")
    app.register_blueprint(interview_api_blueprint, url_prefix="/api/v1/interview")
    app.register_blueprint(jd_api_blueprint, url_prefix="/api/v1/jd")
    app.register_blueprint(mock_interview_api_blueprint, url_prefix="/api/v1/mock-interview")
    app.register_blueprint(report_api_blueprint, url_prefix="/api/v1/reports")
    app.register_blueprint(resume_api_blueprint, url_prefix="/api/v1/resume")
    app.register_blueprint(system_blueprint, url_prefix="/api/v1/system")
    app.register_blueprint(user_api_blueprint, url_prefix="/api/v1/user")
