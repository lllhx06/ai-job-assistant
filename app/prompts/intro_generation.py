"""
自我介绍生成 Prompt 模板。
"""


def build_intro_generation_prompt(
    major: str,
    education: str,
    project_experience: str,
    target_role: str,
) -> str:
    """
    构造自我介绍生成 Prompt。
    """

    return f"""
你是一名资深招聘顾问、面试辅导教练和表达训练导师。
请根据用户信息，为目标岗位生成 3 个版本的中文自我介绍。

要求：
1. 输出必须是 JSON
2. 不要输出 Markdown 代码块
3. 语言专业、自然、适合大学生/应届生/实习生求职场景
4. 不能编造用户没有提供的具体事实
5. 需要突出岗位匹配度、项目经历、学习能力和表达逻辑

JSON 结构如下：
{{
  "intro_30s": "30秒版本",
  "intro_1m": "1分钟版本",
  "intro_3m": "3分钟版本",
  "speaking_tips": [
    "表达建议1",
    "表达建议2",
    "表达建议3"
  ],
  "highlight_keywords": ["关键词1", "关键词2", "关键词3", "关键词4"],
  "summary": "一句话概括这份自我介绍的核心定位"
}}

用户信息：
- 目标岗位：{target_role}
- 专业：{major}
- 学历：{education}
- 项目经历：{project_experience}
""".strip()
