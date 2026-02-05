"""
使用LLM生成课程描述和标签
"""
from openai import OpenAI
from config import Config

def generate_course_info(course_name, lecture_content, num_tags=3):
    """使用LLM生成课程描述和标签"""

    client = OpenAI(
        api_key=Config.OPENAI_API_KEY,
        base_url=Config.OPENAI_BASE_URL
    )

    prompt = f"""你是一位专业的AI教学助理。请根据以下课程名称和讲义内容，生成课程描述（50-100字）和标签。

课程名称: {course_name}

讲义内容（前2000字）:
{lecture_content[:2000]}

要求：
1. 生成一个简洁的课程描述，突出课程的核心内容和学习价值
2. 生成{num_tags}个标签，用于课程分类
3. 描述要准确、专业
4. 标签要简洁、相关性强

请直接返回JSON格式：
{{
  "description": "课程描述内容",
  "tags": ["标签1", "标签2", "标签3"]
}}
"""

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "你是专业的AI教学助理，擅长为课程生成准确的描述和标签。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=500
        )

        result = response.choices[0].message.content.strip()

        # 清理markdown代码块
        if result.startswith('```'):
            result = result.split('\n', 1)[1]
        if result.endswith('```'):
            result = result.rsplit('\n', 1)[0]
        result = result.strip()

        import json
        course_info = json.loads(result)

        # 验证并清理
        if not course_info.get('description'):
            course_info['description'] = f'学习{course_name}的核心知识和实践技能。'

        if not course_info.get('tags') or len(course_info.get('tags', [])) == 0:
            course_info['tags'] = ['入门', '基础知识']

        # 确保标签数量正确
        tags = course_info.get('tags', [])
        if len(tags) > num_tags:
            course_info['tags'] = tags[:num_tags]
        elif len(tags) < num_tags:
            # 补充通用标签
            common_tags = ['基础', '实践', '进阶', '应用']
            for tag in common_tags:
                if tag not in tags and len(course_info['tags']) < num_tags:
                    course_info['tags'].append(tag)

        print(f"AI生成描述: {course_info.get('description', '')[:50]}...")
        print(f"AI生成标签: {course_info.get('tags', [])}")

        return course_info

    except Exception as e:
        print(f"LLM生成失败: {e}")
        # 返回默认值
        return {
            "description": f'深入学习{course_name}，掌握核心概念和实践技能。',
            "tags": ["基础知识", "实践应用"]
        }

if __name__ == '__main__':
    import sys

    # 测试
    if len(sys.argv) > 1:
        course_name = sys.argv[1]
    else:
        course_name = "人工智能基础"

    lecture_content = """
    这是一门关于人工智能基础的课程，介绍AI的基本概念、历史发展和应用场景。
    包括机器学习、深度学习、自然语言处理等核心技术。
    通过实际案例帮助学生理解AI在医疗、金融、交通等领域的应用。
    """

    print(f"为课程: {course_name} 生成信息")
    print("="*60)

    info = generate_course_info(course_name, lecture_content)

    print("\n" + "="*60)
    print("结果:")
    print(f"描述: {info['description']}")
    print(f"标签: {', '.join(info['tags'])}")
