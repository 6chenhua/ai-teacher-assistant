"""
基于对客转义的讲义内容，使用LLM生成正确的题目
"""
import json
from openai import OpenAI
from config import Config

def generate_questions_from_lecture(lecture_content, num_questions=10):
    """根据讲义内容生成题目"""

    client = OpenAI(
        api_key=Config.OPENAI_API_KEY,
        base_url=Config.OPENAI_BASE_URL
    )

    print("=" * 60)
    print("基于讲义内容生成题目")
    print("=" * 60)

    prompt = f"""你是一个专业的AI智能体课程出题老师。请根据以下讲义内容，生成{num_questions}道单选题。

【讲义内容】
{lecture_content}

【要求】
1. 每道题包含：题目、4个选项（A/B/C/D）、正确答案、详细解析
2. 题目要覆盖讲义中的核心知识点和概念
3. 选项设计要有一定迷惑性
4. 特别关注以下主题：
   - 对客转义的输入定义（message1, message2）
   - 设计原则（模型封装、JSON转换、模型选择、模型字段）
   - 项目初始版本回顾（初始提示词、初始代码）
   - 拆分尝试（第一轮、第二轮）
   - 优化方案（模型字段定义、代码辅助提示）

5. 题目必须与"对客转义"相关，不能出现"博主"、"统筹"等对博统筹相关的词汇

【输出格式】
请直接以JSON格式输出，不要有任何其他文字：

{{
  "questions": [
    {{
      "id": "q1",
      "question": "题目内容",
      "options": ["选项A", "选项B", "选项C", "选项D"],
      "correct_answer": 0,
      "explanation": "详细的解析说明"
    }}
  ]
}}

注意：
- correct_answer: 0=A, 1=B, 2=C, 3=D
- 只返回JSON，不要任何解释
"""

    print(f"\n正在生成 {num_questions} 道题目...")
    print("这可能需要1-2分钟...\n")

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "你是专业的AI课程出题老师，擅长基于技术文档出题。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=4096
        )

        result = response.choices[0].message.content.strip()

        # 清理可能的markdown代码块
        if result.startswith('```'):
            result = result.split('\n', 1)[1]
        if result.endswith('```'):
            result = result.rsplit('\n', 1)[0]
        result = result.strip()

        # 解析JSON
        questions_data = json.loads(result)
        questions = questions_data.get('questions', [])

        print(f"\n成功生成 {len(questions)} 道题目")

        # 检查题目质量
        if len(questions) > 0:
            print("\n题目预览（前2道）:")
            for i, q in enumerate(questions[:2], 1):
                print(f"\n题目 {i}:")
                print(f"  {q.get('question', '')[:80]}...")
                print(f"  选项数: {len(q.get('options', []))}")
                print(f"  正确答案: {['A','B','C','D'][q.get('correct_answer', 0)]}")

                # 检查是否包含正确关键词
                q_text = str(q.get('question', ''))
                has_duike = '对客' in q_text or '转义' in q_text or 'message' in q_text
                has_duibo = '对博' in q_text or '博主' in q_text or '统筹' in q_text

                print(f"  包含对客/转义/message: {has_duike}")
                print(f"  包含对博/博主/统筹: {has_duibo}")

            # 统计所有题目
            duike_count = sum(1 for q in questions if any(kw in str(q.get('question', '')) for kw in ['对客', '转义', 'message', 'JSON转换']))
            print(f"\n总题目中包含对客转义相关内容: {duike_count}道")

        return questions

    except json.JSONDecodeError as e:
        print(f"\nJSON解析失败: {e}")
        print(f"LLM返回结果（前500字符）:")
        print(result[:500])
        return None
    except Exception as e:
        print(f"\n生成失败: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == '__main__':
    # 读取已提取的讲义内容
    with open('data/lectures/duike_escapes_extracted.txt', 'r', encoding='utf-8') as f:
        lecture_content = f.read()

    print(f"讲义内容长度: {len(lecture_content)} 字符")

    # 生成10道题目（可以根据需要增加）
    questions = generate_questions_from_lecture(lecture_content, num_questions=15)

    if questions and len(questions) > 5:
        # 保存题目JSON
        questions_json = {"questions": questions}
        output_path = 'data/questions/duike_escapes.json'

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(questions_json, f, ensure_ascii=False, indent=2)

        print(f"\n{'='*60}")
        print(f"[OK] 题目已保存到: {output_path}")
        print(f"[OK] 题目数量: {len(questions)}")
        print(f"[OK] 请刷新前端页面查看更新后的题目")
        print(f"{'='*60}")
    else:
        print(f"\n{'='*60}")
        print(f"[ERROR] 题目生成失败或数量不足")
        print(f"建议：")
        print(f"1. 检查讲义内容是否完整")
        print(f"2. 检查API密钥是否正常")
        print(f"3. 或手动添加题目")
        print(f"{'='*60}")
