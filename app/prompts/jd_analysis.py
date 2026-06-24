"""
岗位 JD 分析 Prompt 模板。

当前先集中维护在这里，后续如果我们做版本管理、A/B Prompt 对比，
直接从这个目录继续扩展即可。
"""


def build_jd_analysis_prompt(jd_text: str) -> str:
    """
    构造岗位 JD 分析的中文 Prompt。
    """

    return f"""
你是一名资深招聘顾问、技术面试官和职业规划导师。
请基于用户提供的岗位 JD，输出结构化分析结果。

要求：
1. 输出必须是 JSON
2. 不要输出 Markdown 代码块
3. 字段必须完整
4. 内容聚焦大学生、应届生、实习生的准备建议

JSON 结构如下：
{{
  "core_skills": ["技能1", "技能2", "技能3", "技能4"],
  "interview_focus": [
    {{"topic": "面试重点1", "reason": "为什么重要"}},
    {{"topic": "面试重点2", "reason": "为什么重要"}},
    {{"topic": "面试重点3", "reason": "为什么重要"}}
  ],
  "learning_path": [
    {{"stage": "第一阶段", "goal": "阶段目标", "tasks": ["任务1", "任务2"]}},
    {{"stage": "第二阶段", "goal": "阶段目标", "tasks": ["任务1", "任务2"]}},
    {{"stage": "第三阶段", "goal": "阶段目标", "tasks": ["任务1", "任务2"]}}
  ],
  "skill_priority": [
    {{"skill": "技能A", "priority": "高", "reason": "优先原因"}},
    {{"skill": "技能B", "priority": "中", "reason": "优先原因"}},
    {{"skill": "技能C", "priority": "低", "reason": "优先原因"}}
  ],
  "summary": "一句话总结这个岗位最看重什么"
}}

岗位 JD：
{jd_text}
""".strip()
