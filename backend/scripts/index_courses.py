import requests

# API基础URL
BASE_URL = 'http://localhost:5000'

def index_all_courses():
    """索引所有课程"""
    print("开始索引所有课程...")
    
    # 获取所有课程
    response = requests.get(f'{BASE_URL}/api/courses')
    if response.status_code != 200:
        print(f"获取课程列表失败: {response.status_code}")
        return
    
    courses = response.json().get('courses', [])
    print(f"找到 {len(courses)} 个课程\n")
    
    for course in courses:
        course_id = course.get('id')
        course_name = course.get('name')
        
        print(f"正在索引课程: {course_name} (ID: {course_id})")
        
        # 访问课程详情会自动触发索引
        response = requests.get(f'{BASE_URL}/api/courses/{course_id}')
        
        if response.status_code == 200:
            print(f"  ✓ 索引完成")
        else:
            print(f"  ✗ 索引失败: {response.status_code}")
        print()
    
    print("所有课程索引完成！")

if __name__ == '__main__':
    index_all_courses()
