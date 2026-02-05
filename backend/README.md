# Backend 目录结构说明

## 📁 目录组织

### 核心目录
```
backend/
├── app/                    # 应用主程序
│   ├── __init__.py
│   ├── main.py            # Flask 应用入口
│   ├── routes/            # API 路由层
│   │   ├── chat.py
│   │   ├── courses.py
│   │   ├── files.py
│   │   ├── questions.py
│   │   ├── upload.py
│   │   └── users.py
│   └── services/          # 业务逻辑层
│       ├── chat_service.py
│       ├── data_service.py
│       ├── file_service.py
│       └── upload_service.py
├── config.py              # 配置文件
├── add_course.py          # 添加课程工具
├── utils/                 # 工具类（可复用）
│   ├── file_converter.py  # 文件格式转换器
│   └── llm_generate_course_info.py  # LLM 课程信息生成
└── scripts/               # 脚本文件（临时/特定任务）
    ├── batch_import.py            # 批量导入工具
    ├── check_pdf_type.py          # PDF 类型检查
    ├── debug_indexes.py           # 索引调试
    ├── fix_duike_content.py       # 数据修复脚本
    ├── generate_duike_lecture.py  # 讲义生成
    ├── generate_duike_questions.py # 题目生成
    ├── gpt_vision_ocr.py          # GPT 视觉 OCR
    ├── index_courses.py           # 课程索引
    ├── init_index.py              # 索引初始化
    ├── llm_parse_duibo.py         # LLM 解析
    ├── llm_parse_duike.py         # LLM 解析
    ├── ocr_extract_pdf.py         # OCR 提取 PDF
    ├── online_ocr_extract.py      # 在线 OCR 提取
    ├── parse_duibo.py             # 数据解析
    ├── test_duike_chat.py         # 测试脚本
    └── test_upload_logic.py       # 上传逻辑测试
```

### 数据目录
```
backend/data/
├── lectures/          # 课程讲义 (JSON)
├── questions/         # 题目数据 (JSON)
├── users/             # 用户数据
└── src/               # 原始上传文件
    ├── lectures/
    └── questions/
```

---

## 📝 文件说明

### 🔧 utils/ - 工具类（可复用）

| 文件 | 功能 | 使用场景 |
|------|------|----------|
| `file_converter.py` | 文件格式转换器（PDF/TXT/MD → JSON） | 上传课程时转换格式 |
| `llm_generate_course_info.py` | LLM 自动生成课程描述和标签 | 上传时增强课程信息 |

### 📜 scripts/ - 脚本文件（临时/特定任务）

| 类别 | 文件 | 功能 |
|------|------|------|
| **导入工具** | `batch_import.py` | 批量导入课程讲义和题目 |
| **OCR工具** | `ocr_extract_pdf.py` | 本地 OCR 提取 PDF 文本 |
| | `online_ocr_extract.py` | 在线 OCR 提取 PDF |
| | `gpt_vision_ocr.py` | GPT 视觉 OCR 提取 |
| **数据生成** | `generate_duike_lecture.py` | 生成对客转义课程讲义 |
| | `generate_duike_questions.py` | 生成对客转义课程题目 |
| **数据解析** | `parse_duibo.py` | 解析对博数据 |
| | `llm_parse_duibo.py` | LLM 解析对博数据 |
| | `llm_parse_duike.py` | LLM 解析对客转义数据 |
| **索引管理** | `index_courses.py` | 手动触发课程索引 |
| | `init_index.py` | 初始化索引系统 |
| | `debug_indexes.py` | 索引调试工具 |
| **数据修复** | `fix_duike_content.py` | 修复特定课程内容 |
| | `check_pdf_type.py` | 检查 PDF 文件类型 |
| **测试脚本** | `test_duike_chat.py` | 测试聊天功能 |
| | `test_upload_logic.py` | 测试上传逻辑 |

### 🎯 根目录核心文件

| 文件 | 功能 | 使用说明 |
|------|------|----------|
| `config.py` | 全局配置 | API 密钥、路径配置等 |
| `add_course.py` | 课程添加工具 | 通过命令行添加课程 |
| `app/main.py` | Flask 应用入口 | 启动后端服务：`python -m app.main` |

---

## 🚀 使用说明

### 启动后端服务
```bash
cd backend
python -m app.main
```

### 添加课程（方式一：命令行工具）
```bash
cd backend
python add_course.py lecture.json questions.json
```

### 添加课程（方式二：批量导入）
```bash
cd backend/scripts
python batch_import.py --input ../data/courses --output ../data/lectures
```

### 转换文件格式
```python
from utils.file_converter import FileConverter
converter = FileConverter()
json_data = converter.convert_lecture_to_json(file_path, course_info)
```

### 生成课程信息（LLM）
```python
from utils.llm_generate_course_info import generate_course_info
info = generate_course_info(course_name, lecture_content, num_tags=3)
```

---

## ⚙️ 迁移说明

原来的文件已按照以下规则迁移：

1. **utils/** - 可复用的工具类
   - `file_converter.py`
   - `llm_generate_course_info.py`

2. **scripts/** - 临时或特定任务的脚本
   - 所有 OCR 工具
   - 数据生成脚本
   - 数据解析脚本
   - 索引管理工具
   - 测试脚本
   - 数据修复脚本

3. **根目录** - 保留的核心文件
   - `config.py`
   - `add_course.py`（常用，保留在根目录）

---

## 🔍 依赖关系

```
app/main.py
    ├── app/routes/*.py
    │       └── app/services/*.py
    │               ├── data_service.py
    │               ├── upload_service.py
    │               │       └── utils/file_converter.py
    │               │       └── utils/llm_generate_course_info.py
    │               └── chat_service.py
    └── config.py
```

---

## 📌 注意事项

- **不要随意删除 `config.py`** - 包含重要配置信息
- **scripts/ 下的文件** - 大多是临时脚本，可按需删除或保留
- **utils/ 下的文件** - 是核心工具，不应删除
- **app/ 目录** - 是主要应用代码，谨慎修改
