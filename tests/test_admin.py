"""
后台管理 Lite 测试。
"""

from app import create_app


def create_test_client(admin_emails: list[str] | None = None):
    """
    创建测试客户端。
    """

    app = create_app("testing")
    app.config["TESTING"] = True
    app.config["ADMIN_EMAILS"] = admin_emails or []
    return app.test_client()


def register_and_login(client, email: str, nickname: str):
    """
    注册并登录测试用户。
    """

    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "nickname": nickname,
            "password": "123456",
        },
    )


def test_admin_page_should_require_login():
    """
    未登录访问后台页面应跳转到登录页。
    """

    client = create_test_client(admin_emails=["admin@example.com"])
    response = client.get("/admin/")

    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_admin_page_should_redirect_normal_user():
    """
    非管理员访问后台页面应跳回工作台。
    """

    client = create_test_client(admin_emails=["admin@example.com"])
    register_and_login(client, email="normal@example.com", nickname="普通用户")

    response = client.get("/admin/")

    assert response.status_code == 302
    assert "/dashboard/" in response.headers["Location"]


def test_admin_dashboard_api_should_reject_non_admin_user():
    """
    非管理员访问后台接口应返回 403。
    """

    client = create_test_client(admin_emails=["admin@example.com"])
    register_and_login(client, email="normal@example.com", nickname="普通用户")

    response = client.get("/api/v1/admin/dashboard")
    payload = response.get_json()

    assert response.status_code == 403
    assert payload["message"] == "你没有后台访问权限"


def test_admin_dashboard_should_return_summary_for_admin():
    """
    管理员应能访问后台页面和后台接口。
    """

    client = create_test_client(admin_emails=["admin@example.com"])
    register_and_login(client, email="admin@example.com", nickname="管理员")

    client.post(
        "/api/v1/jd/analyze",
        json={
            "jd_text": """
            岗位职责：参与 Python Web 后端开发，熟悉 Flask、MySQL、Redis，
            具备良好的项目经验与沟通能力，能够参与接口开发和问题排查。
            """,
        },
    )

    page_response = client.get("/admin/")
    assert page_response.status_code == 200
    assert "后台管理看板".encode("utf-8") in page_response.data

    api_response = client.get("/api/v1/admin/dashboard")
    payload = api_response.get_json()

    assert api_response.status_code == 200
    assert payload["code"] == 0
    assert payload["data"]["summary"]["total_users"] >= 1
    assert "users" in payload["data"]
    assert "recent_records" in payload["data"]
