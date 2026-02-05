"""
使用LLM解析对博统筹题目文件
"""
import json
import os
from openai import OpenAI
from app.services.chat_service import ChatService
from config import Config

def parse_questions_with_llm():
    """使用LLM解析题目"""

    # 读取题目文件
    with open('data/src/questions/对博统筹题目.md', 'r', encoding='utf-8') as f:
        content = f.read()

    # 创建OpenAI客户端
    client = OpenAI(
        api_key=Config.OPENAI_API_KEY,
        base_url=Config.OPENAI_BASE_URL
    )

    print("正在使用LLM解析题目...")

    # 使用LLM提取单选题
    prompt = f"""请从以下题目文件中提取所有单选题，并转换为JSON格式。

题目文件内容：
{content}

要求：
1. 只提取单选题，忽略判断题
2. 每道题包含：题目、4个选项、正确答案
3. 选项格式：A、B、C、D
4. 正确答案：返回选项字母（A/B/C/D）
5. 输出格式必须是纯JSON数组，不要有任何其他文字

JSON格式示例：
[
  {{
    "id": "q1",
    "question": "题目内容",
    "options": ["选项A", "选项B", "选项C", "选项D"],
    "correct_answer": 0,
    "explanation": ""
  }}
]

注意：
- correct_answer: 0=A, 1=B, 2=C, 3=D
- 只返回JSON数组，不要有任何解释文字
"""

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "你是专业的数据解析助手。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )

        result = response.choices[0].message.content.strip()

        print("提取结果预览（前500字符）:")
        print(result[:500])

        # 清理可能的markdown代码块标记
        if result.startswith('```'):
            result = result.split('\n', 1)[1]
        if result.endswith('```'):
            result = result.rsplit('\n', 1)[0]
        result = result.strip()

        # 解析JSON
        questions = json.loads(result)

        print(f"\n成功解析 {len(questions)} 道题")

        # 生成课程JSON
        course_json = {
            "id": "duibo_coordinated_deployment",
            "name": "对博统筹：智能体拆分与编排",
            "description": "通过实例演示如何拆分AI提示词、设计调度逻辑、构建可落地的智能体系统。",
            "tags": ["AI", "智能体", "Prompt工程", "系统设计"],
            "type": "pdf",
            "content": "",
            "source_file": "刘晨华-对博统筹沉淀.pdf",
            "file_size": 2687000,
            "upload_date": "2025-02-05",
            "indexed": False
        }

        # 保存课程JSON
        course_path = 'data/lectures/duibo_coordinated_deployment.json'
        with open(course_path, 'w', encoding='utf-8') as f:
            json.dump(course_json, f, ensure_ascii=False, indent=2)
        print(f"课程元数据已保存到: {course_path}")

        # 保存题目JSON
        questions_json = {"questions": questions}
        questions_path = 'data/questions/duibo_coordinated_deployment.json'
        with open(questions_path, 'w', encoding='utf-8') as f:
            json.dump(questions_json, f, ensure_ascii=False, indent=2)
        print(f"题目已保存到: {questions_path}")

        return len(questions)

    except json.JSONDecodeError as e:
        print(f"JSON解析失败: {e}")
        print(f"LLM返回结果: {result}")
        return 0
    except Exception as e:
        print(f"解析失败: {e}")
        return 0

if __name__ == '__main__':
    count = parse_questions_with_llm()
    print(f"\nDone! {count} questions imported")
    print("\n下一步: 重启后端服务即可使用新课程")
