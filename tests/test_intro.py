"""
自我介绍生成功能测试。
"""

from app import create_app


def create_test_client():
    """
    创建测试客户端。
    """

    app = create_app("testing")
    app.config["TESTING"] = True
    return app.test_client()


def register_and_login(client):
    """
    注册并登录测试用户。
    """

    client.post(
        "/api/v1/auth/register",
        json={
            "email": "introtester@example.com",
            "nickname": "介绍测试用户",
            "password": "123456",
        },
    )


def test_intro_page_should_require_login():
    """
    未登录访问自我介绍页面应跳转到登录页。
    """

    client = create_test_client()
    response = client.get("/intro/")

    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_intro_generation_should_require_login():
    """
    未登录调用生成接口应返回 401。
    """

    client = create_test_client()
    response = client.post(
        "/api/v1/intro/generate",
        json={
            "target_role": "Python 后端开发实习生",
            "major": "计算机科学与技术",
            "education": "本科应届毕业生",
            "project_experience": "做过一个基于 Flask 的项目，并负责后端开发和数据库设计。",
        },
    )
    payload = response.get_json()

    assert response.status_code == 401
    assert payload["message"] == "请先登录"


def test_intro_generation_should_return_structured_result_after_login():
    """
    登录后应返回三种长度版本。
    """

    client = create_test_client()
    register_and_login(client)

    response = client.post(
        "/api/v1/intro/generate",
        json={
            "target_role": "Python 后端开发实习生",
            "major": "计算机科学与技术",
            "education": "本科应届毕业生",
            "project_experience": "独立完成一个基于 Flask 的校园二手交易平台，负责后端接口开发、MySQL 数据库设计和登录鉴权模块。",
        },
    )
    payload = response.get_json()

    assert response.status_code == 200
    assert payload["code"] == 0
    assert "intro_30s" in payload["data"]
    assert "intro_1m" in payload["data"]
    assert "intro_3m" in payload["data"]
    assert "speaking_tips" in payload["data"]
    assert "highlight_keywords" in payload["data"]


def test_intro_generation_should_reject_short_project_experience():
    """
    项目经历过短时应返回校验错误。
    """

    client = create_test_client()
    register_and_login(client)

    response = client.post(
        "/api/v1/intro/generate",
        json={
            "target_role": "Python 后端开发实习生",
            "major": "计算机科学与技术",
            "education": "本科应届毕业生",
            "project_experience": "项目太短",
        },
    )
    payload = response.get_json()

    assert response.status_code == 400
    assert payload["message"] == "请至少输入 20 个字符的项目经历"
