"""
课程添加工具
用于批量添加课程讲义和题目到系统
"""
import json
import os
import sys

# 添加项目路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from config import Config

def validate_lecture(course_data):
    """验证课程讲义数据格式"""
    required_fields = ['id', 'name', 'description', 'content']
    for field in required_fields:
        if field not in course_data:
            return False, f"缺少必需字段: {field}"

    if not course_data['id'].replace('_', '').replace('-', '').isalnum():
        return False, "课程ID只能包含字母、数字、下划线和连字符"

    if len(course_data['name']) > 100:
        return False, "课程名称过长（最多100字符）"

    if not course_data['content'].strip():
        return False, "课程内容不能为空"

    return True, "验证通过"

def validate_questions(questions_data):
    """验证题目数据格式"""
    if 'questions' not in questions_data:
        return False, "缺少questions字段"

    if not isinstance(questions_data['questions'], list):
        return False, "questions必须是数组"

    if len(questions_data['questions']) < 1:
        return False, "至少需要1道题目"

    for idx, q in enumerate(questions_data['questions']):
        required_fields = ['id', 'question', 'options', 'correct_answer', 'explanation']
        for field in required_fields:
            if field not in q:
                return False, f"第{idx + 1}题缺少字段: {field}"

        if not isinstance(q['options'], list) or len(q['options']) != 4:
            return False, f"第{idx + 1}题选项必须为4个选项"

        if not isinstance(q['correct_answer'], int) or q['correct_answer'] not in [0, 1, 2, 3]:
            return False, f"第{idx + 1}题correct_answer必须是0-3的整数"

    return True, "验证通过"

def add_course(lecture_path, questions_path=None):
    """
    添加课程到系统

    Args:
        lecture_path: 讲义JSON文件路径
        questions_path: 题目JSON文件路径（可选）
    """
    print("=" * 60)
    print("课程添加工具")
    print("=" * 60)

    # 读取讲义
    print(f"\n1. 读取课程讲义: {lecture_path}")
    try:
        with open(lecture_path, 'r', encoding='utf-8') as f:
            lecture_data = json.load(f)
        course_id = lecture_data['id']
        print(f"   ✓ 课程ID: {course_id}")
    except Exception as e:
        print(f"   ✗ 读取失败: {e}")
        return False

    # 验证讲义
    print(f"\n2. 验证课程讲义...")
    valid, msg = validate_lecture(lecture_data)
    if not valid:
        print(f"   ✗ 验证失败: {msg}")
        return False
    print(f"   ✓ {msg}")

    # 读取题目（如果提供）
    questions_data = None
    if questions_path:
        print(f"\n3. 读取题目数据: {questions_path}")
        try:
            with open(questions_path, 'r', encoding='utf-8') as f:
                questions_data = json.load(f)
            print(f"   ✓ 共 {len(questions_data['questions'])} 道题")
        except Exception as e:
            print(f"   ✗ 读取失败: {e}")
            return False

        # 验证题目
        print(f"\n4. 验证题目数据...")
        valid, msg = validate_questions(questions_data)
        if not valid:
            print(f"   ✗ 验证失败: {msg}")
            return False
        print(f"   ✓ {msg}")
    else:
        print(f"\n3. 跳过题目（将使用AI自动生成）")

    # 保存讲义
    lecture_file = os.path.join(Config.LECTURES_DIR, f"{course_id}.json")
    print(f"\n5. 保存课程讲义...")
    try:
        with open(lecture_file, 'w', encoding='utf-8') as f:
            json.dump(lecture_data, f, ensure_ascii=False, indent=2)
        print(f"   ✓ 保存成功: {lecture_file}")
    except Exception as e:
        print(f"   ✗ 保存失败: {e}")
        return False

    # 保存题目（如果提供）
    if questions_data:
        questions_file = os.path.join(Config.QUESTIONS_DIR, f"{course_id}.json")
        print(f"\n6. 保存题目数据...")
        try:
            with open(questions_file, 'w', encoding='utf-8') as f:
                json.dump(questions_data, f, ensure_ascii=False, indent=2)
            print(f"   ✓ 保存成功: {questions_file}")
        except Exception as e:
            print(f"   ✗ 保存失败: {e}")
            return False

    print("\n" + "=" * 60)
    print("✓ 课程添加成功！")
    print("=" * 60)
    print(f"\n课程信息:")
    print(f"  名称: {lecture_data['name']}")
    print(f"  ID: {course_id}")
    print(f"  描述: {lecture_data['description']}")
    print(f"  标签: {', '.join(lecture_data.get('tags', []))}")
    if questions_data:
        print(f"  题目数: {len(questions_data['questions'])}")

    return True

def list_courses():
    """列出所有已加载的课程"""
    print("\n已加载的课程:")
    print("-" * 60)

    if not os.path.exists(Config.LECTURES_DIR):
        print("暂无课程")
        return

    for filename in os.listdir(Config.LECTURES_DIR):
        if filename.endswith('.json'):
            course_id = filename[:-5]
            lecture_file = os.path.join(Config.LECTURES_DIR, filename)

            try:
                with open(lecture_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                questions_file = os.path.join(Config.QUESTIONS_DIR, filename)
                has_questions = os.path.exists(questions_file)

                question_count = 0
                if has_questions:
                    with open(questions_file, 'r', encoding='utf-8') as f:
                        q_data = json.load(f)
                        question_count = len(q_data.get('questions', []))

                print(f"ID: {course_id}")
                print(f"  名称: {data.get('name', 'N/A')}")
                print(f"  描述: {data.get('description', 'N/A')}")
                print(f"  题目: {question_count} 道 ({'手动' if has_questions else 'AI生成'})")
                print()
            except Exception as e:
                print(f"ID: {course_id}")
                print(f"  ✗ 读取失败: {e}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("\n用法:")
        print("  添加课程（讲义+题目）:")
        print(f"    python {sys.argv[0]} <讲义JSON路径> [题目JSON路径]")
        print("\n  查看所有课程:")
        print(f"    python {sys.argv[0]} --list")
        print("\n示例:")
        print(f"    python {sys.argv[0]} my_course_lecture.json my_course_questions.json")
        print(f"    python {sys.argv[0]} my_course_lecture.json")
        sys.exit(1)

    if sys.argv[1] == '--list':
        list_courses()
    else:
        lecture_path = sys.argv[1]
        questions_path = sys.argv[2] if len(sys.argv) > 2 else None
        add_course(lecture_path, questions_path)
