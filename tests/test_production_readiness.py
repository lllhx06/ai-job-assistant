"""
上线稳定性相关测试。

覆盖目标：
1. DATABASE_URL 兼容 postgres:// 前缀
2. 超大文件上传返回友好错误
3. AI Provider 失败时能够自动回退
"""

import json
from io import BytesIO
from urllib import error

from app import create_app
from app.services.ai_service import AIService
from app.config.settings import normalize_database_url


MINIMAL_PDF_BYTES = (
    b"%PDF-1.4\n"
    b"1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
    b"2 0 obj<</Type/Pages/Count 1/Kids[3 0 R]>>endobj\n"
    b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>endobj\n"
    b"4 0 obj<</Length 96>>stream\n"
    b"BT /F1 12 Tf 72 720 Td (Python intern resume project experience responsibility result communication) Tj ET\n"
    b"endstream endobj\n"
    b"5 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj\n"
    b"xref\n0 6\n0000000000 65535 f \n0000000010 00000 n \n0000000053 00000 n \n0000000110 00000 n \n0000000236 00000 n \n0000000381 00000 n \n"
    b"trailer<</Root 1 0 R/Size 6>>\nstartxref\n451\n%%EOF"
)


def create_test_client():
    """
    创建测试客户端。
    """

    app = create_app("testing")
    app.config["TESTING"] = True
    return app.test_client()


def register_and_login(client, email: str = "release@example.com"):
    """
    注册并登录测试用户。
    """

    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "nickname": "上线测试用户",
            "password": "123456",
        },
    )


def test_normalize_database_url_should_support_postgres_scheme():
    """
    平台提供 postgres:// 时，应自动转成 postgresql://。
    """

    normalized = normalize_database_url("postgres://user:password@localhost:5432/ai_job")

    assert normalized == "postgresql://user:password@localhost:5432/ai_job"


def test_resume_upload_should_return_json_when_file_too_large():
    """
    上传超出限制时，应返回统一 JSON 错误，而不是 HTML 错页。
    """

    client = create_test_client()
    register_and_login(client, email="toolarge@example.com")

    app = client.application
    app.config["MAX_CONTENT_LENGTH"] = 100

    response = client.post(
        "/api/v1/resume/upload",
        data={
            "target_role": "Python 后端开发实习生",
            "resume_file": (BytesIO(MINIMAL_PDF_BYTES), "resume.pdf"),
        },
        content_type="multipart/form-data",
    )
    payload = response.get_json()

    assert response.status_code == 413
    assert payload["code"] != 0
    assert "上传文件过大" in payload["message"]


def test_ai_service_should_fallback_to_openai_compatible_when_deepseek_fails(monkeypatch):
    """
    DeepSeek 调用失败时，应继续尝试 OpenAI 兼容通道。
    """

    app = create_app("testing")
    app.config["AI_PROVIDER"] = "deepseek"
    app.config["DEEPSEEK_API_KEY"] = "deepseek-key"
    app.config["DEEPSEEK_BASE_URL"] = "https://api.deepseek.com"
    app.config["DEEPSEEK_MODEL"] = "deepseek-v4-flash"
    app.config["OPENAI_API_KEY"] = "openai-key"
    app.config["OPENAI_BASE_URL"] = "https://api.openai.com/v1"

    call_order: list[str] = []

    def fake_call_chat_completion(base_url, api_key, model, prompt):
        call_order.append(base_url)
        if "deepseek.com" in base_url:
            raise error.HTTPError(base_url, 429, "Too Many Requests", hdrs=None, fp=None)
        return {
            "choices": [
                {
                    "message": {
                        "content": json.dumps(
                            {
                                "summary": "这是来自回退通道的结果",
                            }
                        )
                    }
                }
            ]
        }

    monkeypatch.setattr(AIService, "_call_chat_completion", staticmethod(fake_call_chat_completion))

    with app.app_context():
        result = AIService.generate_structured_json("请输出结构化 JSON")

    assert result["content"]["summary"] == "这是来自回退通道的结果"
    assert result["meta"]["source"] == "openai-compatible"
    assert len(call_order) == 2
    assert "deepseek.com" in call_order[0]
    assert "api.openai.com" in call_order[1]


def test_ai_service_should_return_empty_dict_when_all_providers_fail(monkeypatch):
    """
    所有 Provider 都失败时，应返回空字典，让上层走兜底逻辑。
    """

    app = create_app("testing")
    app.config["AI_PROVIDER"] = "deepseek"
    app.config["DEEPSEEK_API_KEY"] = "deepseek-key"
    app.config["OPENAI_API_KEY"] = "openai-key"

    def always_fail(*_args, **_kwargs):
        raise error.URLError("network down")

    monkeypatch.setattr(AIService, "_call_chat_completion", staticmethod(always_fail))

    with app.app_context():
        result = AIService.generate_structured_json("请输出结构化 JSON")

    assert result == {}
