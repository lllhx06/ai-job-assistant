"""
面试题生成 Prompt 模板。
"""


def build_interview_questions_prompt(role_name: str, jd_text: str = "") -> str:
    """
    构造面试题生成 Prompt。
    """

    return f"""
你是一名资深技术面试官和求职辅导专家。
请根据目标岗位，生成适合大学生、应届生、实习生准备的高频面试题。

要求：
1. 输出必须是 JSON
2. 不要输出 Markdown 代码块
3. 题目要贴近岗位真实面试
4. 每道题都要给出简洁但专业的标准答案方向
5. 每道题都要给出一个面试官可能继续追问的问题

JSON 结构如下：
{{
  "role_name": "岗位名称",
  "question_groups": [
    {{
      "category": "基础能力",
      "questions": [
        {{
          "question": "问题内容",
          "answer": "标准答案思路",
          "follow_up": "追问内容"
        }}
      ]
    }},
    {{
      "category": "项目实战",
      "questions": [
        {{
          "question": "问题内容",
          "answer": "标准答案思路",
          "follow_up": "追问内容"
        }}
      ]
    }},
    {{
      "category": "综合表达",
      "questions": [
        {{
          "question": "问题内容",
          "answer": "标准答案思路",
          "follow_up": "追问内容"
        }}
      ]
    }}
  ],
  "prep_tips": [
    "准备建议1",
    "准备建议2",
    "准备建议3"
  ],
  "summary": "一句话总结这个岗位的面试准备重点"
}}

目标岗位：{role_name}
岗位 JD（可选）：
{jd_text or "未提供 JD，请基于岗位名称生成通用高频题。"}
""".strip()
