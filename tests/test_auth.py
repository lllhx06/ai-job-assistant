"""
账号系统测试。

当前目标：
1. 验证注册接口可用
2. 验证登录接口可用
3. 验证未登录无法访问用户资料
4. 验证登录后可以获取当前用户资料
"""

from app import create_app


def create_test_client():
    """
    创建测试客户端。
    """

    app = create_app("testing")
    app.config["TESTING"] = True
    return app.test_client()


def test_register_should_create_user_and_login_session():
    """
    注册后应成功返回用户资料。
    """

    client = create_test_client()
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "student@example.com",
            "nickname": "测试同学",
            "password": "123456",
        },
    )
    payload = response.get_json()

    assert response.status_code == 200
    assert payload["code"] == 0
    assert payload["data"]["user"]["email"] == "student@example.com"


def test_login_should_work_for_existing_user():
    """
    已注册用户应可成功登录。
    """

    client = create_test_client()
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "graduate@example.com",
            "nickname": "应届生",
            "password": "abcdef",
        },
    )
    client.post("/api/v1/auth/logout")

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "graduate@example.com",
            "password": "abcdef",
        },
    )
    payload = response.get_json()

    assert response.status_code == 200
    assert payload["message"] == "登录成功"


def test_profile_should_require_login():
    """
    未登录访问用户资料应被拦截。
    """

    client = create_test_client()
    response = client.get("/api/v1/user/profile")
    payload = response.get_json()

    assert response.status_code == 401
    assert payload["message"] == "请先登录"


def test_profile_should_return_current_user_after_login():
    """
    登录后应可获取当前用户资料。
    """

    client = create_test_client()
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "intern@example.com",
            "nickname": "实习生",
            "password": "654321",
        },
    )

    response = client.get("/api/v1/user/profile")
    payload = response.get_json()

    assert response.status_code == 200
    assert payload["data"]["user"]["nickname"] == "实习生"
