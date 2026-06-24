"""
自我介绍生成请求校验。
"""

from app.utils.response import error_response


def validate_intro_payload(payload: dict):
    """
    校验自我介绍生成参数。
    """

    major = (payload.get("major") or "").strip()
    education = (payload.get("education") or "").strip()
    project_experience = (payload.get("project_experience") or "").strip()
    target_role = (payload.get("target_role") or "").strip()

    if not major:
        return None, error_response("请输入专业信息")
    if not education:
        return None, error_response("请输入学历信息")
    if not project_experience or len(project_experience) < 20:
        return None, error_response("请至少输入 20 个字符的项目经历")
    if not target_role:
        return None, error_response("请输入目标岗位")

    return {
        "major": major,
        "education": education,
        "project_experience": project_experience,
        "target_role": target_role,
    }, None
