# 📄 PDF/TXT格式讲义和题目导入指南

本指南说明如何将PDF和TXT格式的讲义和题目导入AI教学助手系统。

---

## 🎯 支持的格式

| 讲义格式 | 题目格式 |
|----------|----------|
| ✅ PDF | ✅ PDF |
| ✅ TXT | ✅ TXT |
| ✅ MD | ✅ MD |

---

## 🛠️ 两种导入方式

### 方式1：使用批量导入工具 ⭐推荐

适合有多个文件的情况，自动识别讲义和题目。

### 方式2：使用单文件导入工具

适合导入单个文件，可以手动指定课程信息。

---

## 📦 方式1：批量导入

### 步骤1：准备文件目录

创建一个目录，放入所有课程文件：

```
my_courses/
├── python_lecture.pdf       # Python讲义
├── python_questions.pdf    # Python题目
├── java_lecture.txt        # Java讲义
├── java_questions.txt      # Java题目
└── database_quiz.pdf       # 数据库题目
```

**文件命名规则**：
- 讲义：建议包含 `lecture` 或课程名
- 题目：建议包含 `test`、`exam`、`question`、`quiz`、`习题`、`试卷`

工具会智能识别文件类型，但如果文件名不清晰，也可以在导入时明确指定。

### 步骤2：扫描目录结构

```bash
cd backend
python batch_import.py list /path/to/your/courses
```

输出示例：
```
扫描目录: /path/to/your/courses
============================================================

【讲义】
  文件: python_lecture.pdf
  格式: .pdf
  大小: 1.23 MB

【题目】
  文件: python_questions.pdf
  格式: .pdf
  大小: 0.45 MB

============================================================
总计: 1 个讲义, 1 个题目
============================================================
```

### 步骤3：执行批量导入

```bash
cd backend
python batch_import.py import /path/to/your/courses
```

工具会自动：
1. 识别讲义和题目文件
2. 匹配同名讲义和题目
3. 提取文件内容
4. 转换为JSON格式
5. 保存到对应的 `data/` 目录

导入示例输出：
```
============================================================
开始导入讲义...
============================================================

处理: python_lecture.pdf
讲义ID: python_lecture
✓ 已保存到: backend/data/lectures/python_lecture.json
  发现关联题目: python_questions.pdf
  发现 8 道题目
✓ 已保存到: backend/data/questions/python_lecture.json
  ✓ 导入成功

============================================================
✓ 批量导入完成！
  成功导入 1 门课程
============================================================
```

---

## 📄 方式2：单文件导入

### 导入讲义（PDF/TXT）

```bash
cd backend
python batch_import.py single <文件路径> --type lecture --name "课程名称"
```

**参数说明**：
- `--type lecture`: 指定为讲义文件
- `--name`: 课程名称（必需）
- `--desc`: 课程描述（可选）
- `--tags`: 标签，用逗号分隔（可选）

**示例**：
```bash
# 导入PDF讲义
python batch_import.py single my_course.pdf --type lecture --name "Python基础" --desc "学习Python编程基础知识" --tags "Python,编程,入门"

# 导入TXT讲义
python batch_import.py single database.txt --type lecture --name "数据库原理"
```

### 导入题目（PDF/TXT）

```bash
cd backend
python batch_import.py single <文件路径> --type question
```

**示例**：
```bash
# 导入PDF题目
python batch_import.py single my_exam.pdf --type question

# 导入TXT题目
python batch_import.py single my_test.txt --type question
```

---

## 📝 题目文件格式要求

### 格式1：标准格式（推荐）

每道题包含：题目 + 4个选项 + 答案 + 解析

```
Q1: 以下哪个是Python的正确变量命名？
A. 2variable
B. my_variable
C. my-variable
D. My Variable
答案: B
解析: Python变量名必须以字母或下划线开头，不能使用连字符。

Q2: Python中，以下哪个数据类型是可变的？
A. tuple
B. string
C. list
D. int
答案: C
解析: 列表（list）是可变的，可以添加、删除或修改元素。
```

### 格式2：简化格式

```
1. Python中，range(5)会生成哪些数字？
(A) 1, 2, 3, 4, 5
(B) 0, 1, 2, 3, 4
(C) 0, 1, 2, 3, 4, 5
(D) 1, 2, 3, 4
正确答案: B
```

### 格式3：紧凑格式

```
3. Python中使用哪个关键字定义函数？
A. function  B. def  C. func  D. define
答案:B
解析:def关键字用于定义函数
```

---

## 📄 讲义文件格式要求

### PDF讲义
- 支持提取文本的PDF文件
- 建议使用标准排版
- 避免使用复杂的表格和图片

### TXT/MD讲义
- 支持Markdown格式
- 建议使用清晰的章节标题
- 可以包含代码块

**示例（TXT格式）**：
```text
第一章：Python基础

1.1 Python简介
Python是一种高级编程语言...

1.2 变量和数据类型
Python中有多种数据类型...

第二章：控制流

2.1 if语句
if语句用于条件判断...

2.2 循环
Python支持for循环和while循环...
```

**示例（Markdown格式）**：
```markdown
# Python基础教程

## 第一章：简介

Python是一种简单易学的编程语言...

## 第二章：变量

### 2.1 变量定义
```python
x = 10
name = "Alice"
```

### 2.2 数据类型
- int（整数）
- str（字符串）
- list（列表）
```

---

## 🔄 导入后验证

### 1. 检查生成的JSON文件

```bash
cd backend
python add_course.py --list
```

### 2. 重启后端服务

```bash
cd backend
python -m app.main
```

### 3. 访问前端验证

打开浏览器访问 http://localhost:5173，检查新课程是否出现。

---

## ⚠️ 常见问题

### Q1: PDF提取失败

**原因**：
1. PDF是扫描图片，无法提取文本
2. PDF格式复杂
3. 缺少PDF解析库

**解决**：
1. 安装PDF解析库：`pip install pdfplumber` 或 `pip install PyPDF2`
2. 对于扫描版PDF，使用OCR工具先转换为文本
3. 尝试将PDF导出为TXT格式

### Q2: 题目解析失败

**原因**：
1. 题目格式不符合要求
2. 选项数量不是4个
3. 答案格式不规范

**解决**：
1. 检查题目格式是否参考示例
2. 确保每道题有完整的4个选项
3. 标准化答案格式

### Q3: 导入后看不到课程

**原因**：
1. 后端服务未重启
2. JSON文件格式错误
3. 浏览器缓存

**解决**：
1. 重启后端服务
2. 检查生成的JSON文件
3. 强制刷新浏览器（Ctrl+F5）

### Q4: 中文显示乱码

**原因**：
1. 文件编码不是UTF-8
2. PDF文字编码特殊

**解决**：
1. 确保TXT文件使用UTF-8编码
2. 使用编辑器转换编码
3. PDF一般能正确识别中文

### Q5: 讲义内容提取不完整

**原因**：
1. PDF有特殊格式（表格、分栏）
2. 文档结构复杂

**解决**：
1. 手动编辑生成的JSON文件
2. 将PDF导出为TXT后导入
3. 使用专业PDF工具提取文本

---

## 🛠️ 手动编辑JSON文件

如果自动导入效果不满意，可以手动编辑生成的JSON文件：

### 编辑讲义JSON

```bash
# 找到生成的文件
cd backend/data/lectures
nano your_course.json
```

检查和修改：
- `name`: 课程名称
- `description`: 课程描述
- `tags`: 课程标签
- `content`: 讲义内容（可以手动调整格式）

### 编辑题目JSON

```bash
# 找到生成的文件
cd backend/data/questions
nano your_course.json
```

检查和修改：
- 每道题的`question`字段
- `options`数组是否有4个选项
- `correct_answer`是否正确（0=A, 1=B, 2=C, 3=D）
- `explanation`是否完整

---

## 📊 批量导入工作流程总结

```
1. 准备文件
   ↓
2. 放入同一目录
   ↓
3. 扫描目录（python batch_import.py list）
   ↓
4. 执行导入（python batch_import.py import）
   ↓
5. 检查生成的JSON
   ↓
6. 重启后端服务
   ↓
7. 验证功能
```

---

## ✅ 导入成功检查清单

导入完成后检查：

- [ ] 工具显示"导入成功"
- [ ] JSON文件生成到正确的目录
- [ ] `python add_course.py --list`显示新课程
- [ ] 后端服务无错误
- [ ] 前端课程列表显示新课程
- [ ] 点击进入可以看到讲义
- [ ] 问答功能可以访问
- [ ] 测试功能有题目

---

## 🆘 获取帮助

如果遇到问题：

1. 检查文件格式是否正确
2. 查看工具输出的错误信息
3. 检查生成的JSON文件
4. 参考其他示例文件
5. 可以手动编辑JSON修正错误

---

## 🎉 开始导入

现在你可以开始导入你的PDF和TXT课程了！

**快速开始**：
```bash
cd backend
# 1. 扫描你的课程目录
python batch_import.py list /path/to/your/courses

# 2. 批量导入所有文件
python batch_import.py import /path/to/your/courses

# 3. 验证导入结果
python add_course.py --list
```

祝你导入顺利！🚀
