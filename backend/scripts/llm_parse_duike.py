"""
使用LLM解析对客转义题目文件
"""
import json
from openai import OpenAI
from config import Config

def parse_questions_with_llm():
    """使用LLM解析题目"""

    # 读取题目文件
    with open('data/questions/对客转义题目.txt', 'r', encoding='utf-8') as f:
        content = f.read()

    # 创建OpenAI客户端
    client = OpenAI(
        api_key=Config.OPENAI_API_KEY,
        base_url=Config.OPENAI_BASE_URL
    )

    print("正在使用LLM解析对客转义题目...")

    # 使用LLM提取单选题
    prompt = f"""请从以下题目文件中提取所有单选题，并转换为JSON格式。

题目文件内容：
{content}

 要求：
1. 只提取单选题，忽略所有判断题
2. 每道题必须包含：题目、选项（2-4个有效选项）、正确答案
3. 不要添加"无此选项"、"以上都不对"、"不确定"等无效选项，只保留实际的有效选项
4. 正确答案返回选项字母（A/B/C/D）
5. 答案解析如果有，请提取到explanation字段
6. 输出格式必须是纯JSON数组，不要有任何其他文字

JSON格式示例：
[
  {{
    "id": "q1",
    "question": "题目内容",
    "options": ["选项A", "选项B", "选项C", "选项D"],
    "correct_answer": 0,
    "explanation": "解析说明"
  }}
]

注意：
- correct_answer: 0=A, 1=B, 2=C, 3=D
- 题目序号保持原样
- 只返回JSON数组，不要有任何解释文字或markdown代码块标记
"""

    try:
        print("正在调用LLM，请稍候...")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "你是专业的数据解析助手。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )

        result = response.choices[0].message.content.strip()

        print("\nLLM返回结果预览（前500字符）:")
        print(result[:500])

        # 清理可能的markdown代码块标记
        if result.startswith('```'):
            result = result.split('\n', 1)[1]
        if result.endswith('```'):
            result = result.rsplit('\n', 1)[0]
        result = result.strip()

        # 解析JSON
        questions = json.loads(result)

        print(f"\n成功解析 {len(questions)} 道单选题")

        # 保存题目JSON
        questions_json = {"questions": questions}
        questions_path = 'data/questions/duike_escapes.json'
        with open(questions_path, 'w', encoding='utf-8') as f:
            json.dump(questions_json, f, ensure_ascii=False, indent=2)
        print(f"题目已保存到: {questions_path}")

        # 生成课程JSON（如果不存在）
        course_json = {
            "id": "duike_escapes",
            "name": "对客转义：智能体项目沉淀总结",
            "description": "通过实例演示统筹智能体的拆分演化过程与应用场景迁移，包含初级、进阶、高级三个阶段的题目训练。",
            "tags": ["AI", "智能体", "Prompt工程", "统筹拆分"],
            "type": "pdf",
            "content": "",
            "source_file": "刘旭冉-对客转义智能体项目沉淀总结 2.0(1).pdf",
            "file_size": 0,
            "upload_date": "2025-02-05",
            "indexed": False
        }

        # 保存课程JSON
        course_path = 'data/lectures/duike_escapes.json'
        with open(course_path, 'w', encoding='utf-8') as f:
            json.dump(course_json, f, ensure_ascii=False, indent=2)
        print(f"课程元数据已保存到: {course_path}")

        # 显示前3道题预览
        print("\n前3道题目预览:")
        for i, q in enumerate(questions[:3]):
            print(f"\n{q['id']}. {q['question'][:50]}...")
            print(f"   选项数: {len([o for o in q['options'] if o])}")
            print(f"   正确答案: {['A','B','C','D'][q['correct_answer']]}")

        return len(questions)

    except json.JSONDecodeError as e:
        print(f"\n✗ JSON解析失败: {e}")
        print(f"LLM返回结果: {result[:1000]}")
        return 0
    except Exception as e:
        print(f"\n✗ 解析失败: {e}")
        import traceback
        traceback.print_exc()
        return 0

if __name__ == '__main__':
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    count = parse_questions_with_llm()
    print(f"\n{'='*60}")
    if count > 0:
        print(f"✓ 完成！成功导入 {count} 道题目")
        print(f"\n下一步:")
        print(f"  1. 检查生成的JSON文件: data/questions/duike_escapes.json")
        print(f"  2. 重启后端服务即可使用新课程")
    else:
        print(f"✗ 导入失败，请检查错误信息")
    print(f"{'='*60}")
