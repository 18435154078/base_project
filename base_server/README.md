# AI 智能助手 / RAG 问答系统

这是一个基于 FastAPI + LangChain + 向量检索的智能助手项目，支持用户登录、会话管理、文件上传构建知识库、基于 RAG 的问答，以及普通对话和流式对话能力。

## 1. 项目简介

该项目提供了一个可扩展的 AI 对话服务，核心能力包括：

- 用户注册、登录、JWT 鉴权
- 对话会话创建与历史消息管理
- 普通聊天接口与流式聊天接口
- 文件上传并构建向量知识库（RAG）
- 基于知识库的问答检索与生成
- 支持使用 Docker 一键部署

## 2. 核心功能

### 2.1 用户与认证

- 注册接口：`/api/auth/register`
- 登录接口：`/api/auth/login`
- 当前用户信息：`/api/auth/me`
- 刷新令牌：`/api/auth/refresh-token`
- 登出：`/api/auth/logout`

### 2.2 会话与消息

- 获取会话列表：`/api/session/list`
- 新建会话：`/api/session/add`
- 删除会话：`/api/session/delete/{session_id}`
- 获取历史消息：`/api/message/history/{session_id}`

### 2.3 对话能力

- 普通对话：`POST /api/chat/`
- 流式对话：`POST /api/chat/stream`
- Agent 对话：`POST /api/chat/agent_chat`

### 2.4 RAG 知识库

- 文件上传：`POST /api/upload/file`
- 上传文件后会进行文本清洗、分块和向量化，写入向量数据库，随后可基于上传内容进行问答。

## 3. 技术栈

- Python 3.12
- FastAPI
- SQLAlchemy
- Pydantic / Pydantic Settings
- LangChain
- FAISS / Chroma-like vector storage workflow
- Redis
- MySQL
- Docker / Docker Compose
- Ollama（当前默认模型服务）

## 4. 项目结构

```text
.
├── api/               # FastAPI 路由层
├── agent/             # agent chain / prompt / emotion logic
├── core/              # 配置、日志、异常、鉴权相关
├── crud/              # 数据库 CRUD 封装
├── memory/            # Redis 相关逻辑
├── models/            # SQLAlchemy 数据模型
├── rag/               # RAG 检索与知识库逻辑
├── schemas/           # 请求/响应 schema
├── static/            # 静态页面
├── templates/         # 模板页面
├── uploads/           # 上传文件目录
├── chroma_db/         # 向量库持久化目录
├── main.py            # 应用入口
├── server.py          # 备用服务入口
├── database.py        # 数据库连接
├── docker-compose.yml # Docker Compose 配置
├── Dockerfile         # 镜像构建文件
└── requirements.txt   # Python 依赖
```

## 5. 环境准备

### 5.1 Python 环境

建议使用 conda 或 venv 创建虚拟环境：

```bash
conda create -n langchain_study python=3.12
conda activate langchain_study
```

### 5.2 安装依赖

```bash
pip install -r requirements.txt
```

### 5.3 配置环境变量

项目启动前需要在项目根目录创建 `.env` 文件，至少包含以下配置：

```env
ENV=dev
SERVER_HOST=0.0.0.0
SERVER_PORT=8000

DOUBAO_API_KEY=
DOUBAO_BASE_URL=
DOUBAO_MODEL=

DEEPSEEK_API_KEY=
DEEPSEEK_BASE_URL=
DEEPSEEK_MODEL=

QWEN_API_KEY=
QWEN_BASE_URL=
QWEN_MODEL=

QWEN_EMBEDDING_API_KEY=
QWEN_EMBEDDING_BASE_URL=
QWEN_EMBEDDING_MODEL=

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b
OLLAMA_API_KEY=ollama

REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

DATABASE_URL=mysql+pymysql://username:password@localhost:3306/llm_project

SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ENVIRONMENT=dev
```

> 当前项目默认使用 Ollama 作为大模型服务。请确保 Ollama 服务已经启动并且对应模型已下载。

## 6. 启动项目

### 6.1 本地运行

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

启动后访问：

- Swagger 文档：`http://localhost:8000/docs`
- Redoc 文档：`http://localhost:8000/redoc`

### 6.2 使用 Docker 启动

```bash
docker compose up --build
```

服务将映射到：

- `http://localhost:8000`

## 7. 使用示例

### 7.1 注册用户

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username":"tony","password":"123456"}'
```

### 7.2 登录获取 Token

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"tony","password":"123456"}'
```

登录成功后，将返回的 `access_token` 放到请求头中：

```bash
Authorization: Bearer <access_token>
```

### 7.3 上传文件建立知识库

```bash
curl -X POST "http://localhost:8000/api/upload/file" \
  -F "file=@/path/to/your/document.txt"
```

### 7.4 发起问答

```bash
curl -X POST "http://localhost:8000/api/chat/" \
  -H "Content-Type: application/json" \
  -d '{"message":"请总结一下上传的文档内容","session_id":"demo-session"}'
```

## 8. 注意事项

- 首次进行问答前，请先上传至少一个文件来初始化知识库。
- 向量库文件会落盘到 `chroma_db/` 目录，上传文件会保存在 `uploads/` 目录。
- 如果你希望切换模型供应商，可以修改 [model.py](model.py) 中的初始化逻辑。
- 运行前请确保 MySQL、Redis 与大模型服务已正常可用。

## 9. 未来扩展方向

- 支持更多文档类型（PDF、Word、Markdown 等）
- 增加更细粒度的权限控制
- 支持多轮对话上下文优化
- 接入更丰富的 Agent 工具调用能力
