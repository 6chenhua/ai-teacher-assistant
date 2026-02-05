# AI教学助手

一个基于AI的智能教学平台，支持课程问答学习、智能练习和学习进度跟踪。

## 功能特性

1. **课程管理** - 支持多课程管理，每门课程包含讲义和题目
2. **问答式学习** - 基于课程讲义使用RAG技术进行智能问答
3. **智能题目** - 课程题目+AI自动生成题目
4. **测试评分** - 自动评分，60分为合格线
5. **知识推荐** - 根据错题推荐需要复习的知识点
6. **进度跟踪** - 记录用户学习进度和测试成绩

## 技术栈

- **后端**: Flask + Python
- **前端**: React + Vite
- **AI模型**: OpenAI API
- **向量数据库**: ChromaDB
- **RAG框架**: LangChain
- **数据存储**: JSON文件

## 项目结构

```
ai-teacher-opencode/
├── backend/                 # Flask后端
│   ├── app/
│   │   ├── routes/         # API路由
│   │   ├── services/       # 业务逻辑服务
│   │   └── utils/          # 工具函数
│   ├── data/               # 数据文件
│   │   ├── lectures/       # 课程讲义
│   │   ├── questions/      # 题目数据
│   │   └── users/          # 用户数据
│   ├── requirements.txt    # Python依赖
│   ├── config.py          # 配置文件
│   └── .env.example       # 环境变量示例
├── frontend/              # React前端
│   ├── src/
│   │   ├── components/    # 组件
│   │   ├── pages/        # 页面
│   │   ├── services/     # API服务
│   │   └── context/      # React Context
│   ├── package.json      # Node依赖
│   └── vite.config.js    # Vite配置
└── README.md
```

## 快速开始

### 前置要求

- Python 3.8+
- Node.js 16+
- OpenAI API密钥

### 1. 配置环境变量

在backend目录下创建.env文件：

```bash
cd backend
cp .env.example .env
```

编辑.env文件，填入你的OpenAI API密钥：

```
OPENAI_API_KEY=your_openai_api_key_here
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret-key
CORS_ORIGINS=http://localhost:5173
```

### 2. 启动后端服务

```bash
cd backend
pip install -r requirements.txt
python -m app.main
```

后端服务将在 http://localhost:5000 启动

### 3. 启动前端服务

```bash
cd frontend
npm install
npm run dev
```

前端服务将在 http://localhost:5173 启动

### 4. 访问应用

打开浏览器访问 http://localhost:5173

注册账号后即可开始学习

## API文档

### 用户认证

- POST `/api/users/register` - 用户注册
- POST `/api/users/login` - 用户登录
- GET `/api/users/me` - 获取当前用户信息

### 课程管理

- GET `/api/courses` - 获取所有课程
- GET `/api/courses/:id` - 获取课程详情
- GET `/api/courses/:id/progress` - 获取课程进度
- POST `/api/courses/:id/index` - 索引课程内容

### 问答

- POST `/api/chat/:courseId` - 发送问题

### 测试

- GET `/api/questions/:courseId` - 获取测试题目
- POST `/api/questions/:courseId/submit` - 提交答案
- GET `/api/questions/:courseId/recommendations` - 获取学习建议

## 添加课程

在 `backend/data/lectures/` 创建新的JSON文件：

```json
{
  "id": "course_id",
  "name": "课程名称",
  "description": "课程描述",
  "tags": ["标签1", "标签2"],
  "content": "课程讲义内容..."
}
```

在 `backend/data/questions/` 创建对应的题目JSON文件：

```json
{
  "questions": [
    {
      "id": "q1",
      "question": "题目内容",
      "options": ["选项A", "选项B", "选项C", "选项D"],
      "correct_answer": 0,
      "explanation": "解析内容"
    }
  ]
}
```

## 配置说明

可以在 `backend/config.py` 中修改：

- `PASSING_SCORE` - 及格分数（默认60）
- `AUTO_GEN_QUESTION_RATIO` - 自动生成题目的比例（默认0.3，即30%）

## 注意事项

1. 确保OpenAI API密钥有效
2. 第一次访问课程时会自动建立索引，可能需要几秒钟
3. 用户数据存储在 `backend/data/users/` 目录的JSON文件中
4. 向量数据库存储在 `backend/data/vectorstore_courseId/` 目录

## 许可证

MIT License