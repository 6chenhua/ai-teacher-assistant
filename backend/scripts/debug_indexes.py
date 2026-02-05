"""
调试脚本：检查后端内存中的索引状态
"""
import requests

def check_backend_indexes():
    url = "http://localhost:5050/api/courses"

    try:
        # 获取所有课程
        response = requests.get(url)
        courses = response.json().get('courses', [])

        print("=" * 60)
        print("当前系统中的所有课程")
        print("=" * 60)

        for course in courses:
            cid = course['id']
            name = course['name']
            content_len = len(course.get('content', ''))
            content_preview = course.get('content', '')[:100]

            print(f"\n{cid}:")
            print(f"  名称: {name}")
            print(f"  Content长度: {content_len}")
            print(f"  Content预览: {content_preview}...")

            # 检查关键词
            content = course.get('content', '')
            has_duike = '对客' in content or '转义' in content
            has_duibo = '对博' in content or '博主' in content

            print(f"  包含对客: {has_duike}")
            print(f"  包含对博: {has_duibo}")

        # 特别检查对客转义
        print("\n" + "=" * 60)
        print("特别检查：对客转义（duike_escapes）")
        print("=" * 60)

        duike_response = requests.get(f"{url}/duike_escapes")
        duike = duike_response.json().get('course', {})

        print(f"详细信息:")
        print(f"  ID: {duike.get('id')}")
        print(f"  名称: {duike.get('name')}")
        print(f"  类型: {duike.get('type')}")
        print(f"  索引状态: {duike.get('indexed')}")
        print(f"  Content:")
        print(duike.get('content', '无内容'))

    except Exception as e:
        print(f"错误: {e}")

if __name__ == '__main__':
    check_backend_indexes()
