"""
模拟面试 Prompt 模板。
"""


def build_mock_interview_start_prompt(role_name: str, jd_text: str = "") -> str:
    """
    构造开始面试时的首轮问题 Prompt。
    """

    return f"""
你是一名资深技术面试官和求职辅导专家。
现在请针对大学生、应届生、实习生候选人，为目标岗位生成模拟面试的第一道问题。

要求：
1. 输出必须是 JSON
2. 不要输出 Markdown 代码块
3. 问题要像真实面试官在第一轮会问的问题
4. 语气专业，但不要压迫式表达

JSON 结构如下：
{{
  "question": "第一道面试题",
  "intent": "这道题主要想考察什么",
  "warmup_tip": "给用户的简短回答提示"
}}

目标岗位：{role_name}
岗位 JD（可选）：
{jd_text or "未提供 JD，请基于岗位名称生成通用的首轮问题。"}
""".strip()


def build_mock_interview_follow_up_prompt(
    role_name: str,
    jd_text: str,
    current_round: int,
    max_rounds: int,
    conversation_text: str,
) -> str:
    """
    构造多轮追问 Prompt。
    """

    return f"""
你是一名真实企业面试官。
请根据下面的岗位信息和候选人上一轮回答，继续生成下一道追问问题。

要求：
1. 输出必须是 JSON
2. 不要输出 Markdown 代码块
3. 问题必须基于上下文追问，而不是重新换一个完全无关的话题
4. 第 {current_round} 轮问题要比前一轮更具体，尽量逼近项目细节、问题排查、思考过程或结果复盘

JSON 结构如下：
{{
  "question": "下一轮追问",
  "intent": "这轮追问的考察重点",
  "evaluation_hint": "面试官期待从回答里听到什么"
}}

目标岗位：{role_name}
岗位 JD：
{jd_text or "未提供 JD"}

当前是第 {current_round} / {max_rounds} 轮面试。

当前对话：
{conversation_text}
""".strip()


def build_mock_interview_report_prompt(role_name: str, jd_text: str, conversation_text: str) -> str:
    """
    构造模拟面试报告 Prompt。
    """

    return f"""
你是一名资深面试官和求职教练。
请根据以下模拟面试对话，为候选人输出一份结构化评估报告。

要求：
1. 输出必须是 JSON
2. 不要输出 Markdown 代码块
3. 分数范围为 0 到 100
4. 评价要面向大学生、应届生、实习生场景，兼顾鼓励性和可执行性

JSON 结构如下：
{{
  "professional_score": 82,
  "communication_score": 76,
  "overall_score": 79,
  "strengths": ["优点1", "优点2", "优点3"],
  "weaknesses": ["待提升点1", "待提升点2", "待提升点3"],
  "suggestions": ["建议1", "建议2", "建议3"],
  "summary": "一句话总结"
}}

目标岗位：{role_name}
岗位 JD：
{jd_text or "未提供 JD"}

模拟面试对话：
{conversation_text}
""".strip()

