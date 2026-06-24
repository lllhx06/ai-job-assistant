"""
简历优化 Prompt 模板。
"""


def build_resume_optimization_prompt(resume_text: str, target_role: str, jd_text: str = "") -> str:
    """
    构造简历优化 Prompt。
    """

    return f"""
你是一名资深招聘经理、简历顾问和技术面试官。
请基于用户简历内容和目标岗位，输出结构化的简历优化结果。

要求：
1. 输出必须是 JSON
2. 不要输出 Markdown 代码块
3. 评分范围 0-100
4. 问题分析要具体
5. 优化建议要可执行
6. 重写后的项目描述要更适合求职表达，但不能编造不存在的事实

JSON 结构如下：
{{
  "score": 82,
  "issues": [
    {{"title": "问题1", "detail": "详细说明"}},
    {{"title": "问题2", "detail": "详细说明"}}
  ],
  "suggestions": [
    "建议1",
    "建议2",
    "建议3"
  ],
  "optimized_project_descriptions": [
    {{
      "original_hint": "原项目概述",
      "optimized_version": "优化后的项目描述"
    }}
  ],
  "summary": "一句话总结当前简历最需要提升的地方"
}}

目标岗位：{target_role}
岗位 JD（可选）：
{jd_text or "未提供 JD"}

简历内容：
{resume_text}
""".strip()
