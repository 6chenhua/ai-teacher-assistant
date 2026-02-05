"""
为对客转义课程生成讲义内容摘要
"""
import json
from openai import OpenAI
from config import Config

def generate_course_summary():
    """根据题目生成课程讲义摘要"""

    # 读取题目文件
    with open('data/questions/对客转义题目.txt', 'r', encoding='utf-8') as f:
        content = f.read()

    # 创建OpenAI客户端
    client = OpenAI(
        api_key=Config.OPENAI_API_KEY,
        base_url=Config.OPENAI_BASE_URL
    )

    print("正在根据题目生成讲义摘要...")

    prompt = f"""请根据以下题目材料，生成一份完整的课程讲义内容。

题目材料（包含初级、进阶、高级三个阶段的相关知识点）：
{content}

要求：
1. 生成一份结构化的课程讲义，内容要覆盖题目中涉及的所有知识点
2. 讲义要包含以下章节：
   - 统筹智能体的设计原理与拆分演化
   - 提示词拆分三大原则（单一职责、代码优先、优先级分层）
   - 识别"假选择"技巧与确定性规则剥离
   - RAG优先策略与检索拦截机制
   - 业务特性利用与dispatch_map设计
   - 场景迁移应用（以酒店智能管家为例）
   - 拆分尺度与适度性判断（边际收益递减）

3. 每个章节要详细解释概念、核心思想、应用场景和注意事项
4. 提供具体的代码示例和设计方案
5. 使用Markdown格式，包含标题、列表、代码块等
6. 内容要详实、易懂，适合初学者理解

请直接输出Markdown格式的讲义内容，不要有任何其他说明文字。
"""

    try:
        print("正在调用LLM生成讲义，这可能需要1-2分钟...")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "你是一位专业的AI智能体架构师，擅长撰写技术文档和教程。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )

        lecture_content = response.choices[0].message.content.strip()

        print(f"\n生成讲义长度: {len(lecture_content)} 字符")
        print(f"讲义预览（前500字符）:\n{lecture_content[:500]}")

        # 读取现有课程JSON
        with open('data/lectures/duike_escapes.json', 'r', encoding='utf-8') as f:
            course_json = json.load(f)

        # 更新content字段
        course_json['content'] = lecture_content
        course_json['file_size'] = len(lecture_content)

        # 保存回JSON文件
        with open('data/lectures/duike_escapes.json', 'w', encoding='utf-8') as f:
            json.dump(course_json, f, ensure_ascii=False, indent=2)

        print(f"\n成功更新课程讲义内容到: data/lectures/duike_escapes.json")
        print(f"讲义长度: {len(lecture_content)} 字符")

        return True

    except Exception as e:
        print(f"\n生成讲义失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    success = generate_course_summary()
    print(f"\n{'='*60}")
    if success:
        print("✓ 讲义生成完成！")
        print("\n下一步:")
        print("  1. 重启后端服务: python -m app.main")
        print("  2. 访问前端并测试AI问答功能")
    else:
        print("✗ 讲义生成失败")
    print(f"{'='*60}")
