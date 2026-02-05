"""
课程索引初始化脚本
在服务启动时为所有课程建立索引
"""

from config import Config
from app.services.data_service import DataService
from app.services.chat_service import get_chat_service
import os
import json

def initialize_course_indices():
    """初始化所有课程的索引"""
    print("开始初始化课程索引...")
    
    data_service = DataService()
    chat_service = get_chat_service()
    
    # 获取所有课程
    lectures_dir = Config.LECTURES_DIR
    if not os.path.exists(lectures_dir):
        print(f"讲义目录不存在: {lectures_dir}")
        return
    
    course_files = [f for f in os.listdir(lectures_dir) if f.endswith('.json')]
    print(f"找到 {len(course_files)} 个课程文件\n")
    
    for filename in course_files:
        course_path = os.path.join(lectures_dir, filename)
        course_id = filename[:-5]  # 去掉 .json 扩展名
        
        # 读取课程数据
        with open(course_path, 'r', encoding='utf-8') as f:
            course_data = json.load(f)
        
        course_name = course_data.get('name', course_id)
        course_type = course_data.get('type', '')
        text_content = course_data.get('content', '')
        source_file = course_data.get('source_file')
        
        print(f"正在索引课程: {course_name} (ID: {course_id})")
        
        try:
            success = chat_service.index_course_from_sources(
                course_id=course_id,
                course_type=course_type,
                text_content=text_content,
                source_file=source_file
            )
            
            if success:
                # 更新课程的索引状态
                data_service.update_course_indexed_status(course_id, True)
                content_len = len(chat_service.course_contents.get(course_id, ''))
                print(f"  [OK] 索引完成 (内容长度: {content_len} 字符)")
            else:
                print(f"  [FAIL] 索引失败")
        except Exception as e:
            print(f"  [ERROR] 索引出错: {str(e)}")
        
        print()
    
    print("=" * 50)
    print(f"完成！已建立 {len(chat_service.course_contents)} 个课程的索引")
    print("=" * 50)

if __name__ == '__main__':
    initialize_course_indices()
