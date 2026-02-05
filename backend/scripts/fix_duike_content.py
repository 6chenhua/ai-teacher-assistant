"""
为对客转义课程生成基础说明内容
"""
import json
from app.services.data_service import DataService

# 读取现有课程JSON
with open('data/lectures/duike_escapes.json', 'r', encoding='utf-8') as f:
    course = json.load(f)

# 写入说明性内容
course['content'] = f"""# 对客转义：智能体项目沉淀总结

## 概述

本课程讲解「对客转义」智能体系统的设计与实现，通过实例演示统筹智能体的拆分演化过程与应用场景迁移。

## 学习目标

通过本课程，你将掌握：
- 统筹智能体的设计原理与拆分演化过程
- 提示词拆分三大原则（单一职责、代码优先、优先级分层）
- 识别"假选择"技巧与确定性规则剥离
- RAG优先策略与检索拦截机制
- 业务特性利用与dispatch_map设计
- 场景迁移应用能力

## 注意事项

当前课程讲义为扫描版PDF，AI问答功能暂时无法检索详细内容。

**建议操作：**
1. 请使用「测试功能」进行练习
2. 如果需要AI问答，请将PDF转换为可提取文本的版本后重新上传

## 课程文件

- 讲义：{course.get('source_file', '刘旭冉-对客转义智能体项目沉淀总结 2.0(1).pdf')}
- 题目：已包含25道单选题
"""

course['indexed'] = False

# 保存回去
with open('data/lectures/duike_escapes.json', 'w', encoding='utf-8') as f:
    json.dump(course, f, ensure_ascii=False, indent=2)

print('✓ 对客转义课程内容已更新')
print(f'Content长度: {len(course["content"])}')
print()
print('建议：将扫描版PDF转为可提取文本的版本')
print('转换方法：\n  1. 使用Adobe Acrobat导出文本\n  2. 使用在线OCR工具转换为Word/TXT\n  3. 使用Python的pytesseract库进行OCR转换')
