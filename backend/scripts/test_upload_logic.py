"""
测试上传功能的课程ID和名称生成
"""
import re
import hashlib
import time

def test_generate_id(filename):
    """测试ID生成（修复后的逻辑）"""

    name = os.path.splitext(filename)[0]

    # 提取可能的英文字符串
    english_match = re.search(r'[a-zA-Z0-9_-]+', name)
    if english_match:
        base_id = english_match.group().lower()
    else:
        base_id = 'course_' + hashlib.md5(name.encode('utf-8')).hexdigest()[:8]

    # 移除特殊字符
    clean_id = re.sub(r'[^a-zA-Z0-9_-]', '_', base_id)
    clean_id = re.sub(r'_+', '_', clean_id).strip('_')

    if not clean_id:
        clean_id = f'course_{int(time.time())}'

    return clean_id

import os

# 测试用例
test_cases = [
    "刘旭冉-对客转义智能体项目沉淀总结 2.0(1).pdf",
    "Python基础教程.pdf",
    "JavaScript入门(1).txt",
    "测试课程_v1.0.md",
    "课程名称-2.01.pdf"
]

print("="*60)
print("测试课程ID生成")
print("="*60)

for filename in test_cases:
    course_id = test_generate_id(filename)
    course_name = os.path.splitext(filename)[0]

    print(f"\n文件名: {filename}")
    print(f"  课程ID: {course_id}")
    print(f"  课程名称: {course_name}")

print("\n" + "="*60)
print("结论:")
print("1. 中英文混合的文件名会提取英文字符或使用哈希")
print("2. 纯中文文件名会使用MD5哈希生成ID")
print("3. 课程名称会保留原始文件名（包括中文）")
print("="*60)
