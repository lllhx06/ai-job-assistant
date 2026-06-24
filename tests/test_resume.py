"""
简历优化功能测试。
"""

from io import BytesIO

from app import create_app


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


def register_and_login(client):
    """
    注册并登录测试用户。
    """

    client.post(
        "/api/v1/auth/register",
        json={
            "email": "resumetester@example.com",
            "nickname": "简历测试用户",
            "password": "123456",
        },
    )


def test_resume_page_should_require_login():
    """
    未登录访问简历优化页面应跳转到登录页。
    """

    client = create_test_client()
    response = client.get("/resume/")

    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_resume_upload_should_require_login():
    """
    未登录上传简历应返回 401。
    """

    client = create_test_client()
    response = client.post("/api/v1/resume/upload")
    payload = response.get_json()

    assert response.status_code == 401
    assert payload["message"] == "请先登录"


def test_resume_upload_should_return_structured_result_after_login():
    """
    登录后上传 PDF 简历应返回结构化结果。
    """

    client = create_test_client()
    register_and_login(client)

    response = client.post(
        "/api/v1/resume/upload",
        data={
            "target_role": "Python 后端开发实习生",
            "jd_text": "熟悉 Python、Flask、MySQL，具备项目经验和沟通能力。",
            "resume_file": (BytesIO(MINIMAL_PDF_BYTES), "resume.pdf"),
        },
        content_type="multipart/form-data",
    )
    payload = response.get_json()

    assert response.status_code == 200
    assert payload["code"] == 0
    assert "score" in payload["data"]
    assert "issues" in payload["data"]
    assert "suggestions" in payload["data"]
    assert "optimized_project_descriptions" in payload["data"]


def test_resume_upload_should_reject_non_pdf_file():
    """
    非 PDF 文件应被拒绝。
    """

    client = create_test_client()
    register_and_login(client)

    response = client.post(
        "/api/v1/resume/upload",
        data={
            "target_role": "Python 后端开发实习生",
            "resume_file": (BytesIO(b"plain text"), "resume.txt"),
        },
        content_type="multipart/form-data",
    )
    payload = response.get_json()

    assert response.status_code == 400
    assert payload["message"] == "当前仅支持上传 PDF 格式简历"


def test_resume_upload_should_save_file_under_configured_upload_root(tmp_path):
    """
    简历上传文件应保存在配置指定的目录下，而不是写死路径。
    """

    app = create_app("testing")
    app.config["TESTING"] = True
    app.config["UPLOAD_ROOT"] = str(tmp_path / "custom-uploads")
    client = app.test_client()
    register_and_login(client)

    response = client.post(
        "/api/v1/resume/upload",
        data={
            "target_role": "Python 后端开发实习生",
            "jd_text": "熟悉 Python、Flask、MySQL，具备项目经验和沟通能力。",
            "resume_file": (BytesIO(MINIMAL_PDF_BYTES), "resume.pdf"),
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 200
    saved_files = list((tmp_path / "custom-uploads" / "resumes").glob("*.pdf"))
    assert saved_files
