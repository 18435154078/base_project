# base_client 前端说明

这是一个基于 Vue 3 + Vite 的前端项目，作为 AI 智能助手的交互界面，负责实现登录、注册、会话聊天、消息展示等功能，并与后端接口进行通信。

## 1. 项目定位

本项目是整个系统的客户端部分，主要提供：

- 用户登录 / 注册页面
- AI 对话界面
- 会话列表创建与切换
- 历史消息展示
- 与后端聊天接口、会话接口、认证接口集成

## 2. 技术栈

- Vue 3
- Vite
- Vue Router
- Pinia
- Axios
- Marked / DOMPurify / Highlight.js

## 3. 项目结构

```text
src/
├── api/            # 接口封装
├── components/     # 通用组件与聊天相关组件
├── router/         # 路由配置
├── store/          # Pinia 状态管理
├── utils/          # 工具模块
├── views/          # 页面级视图
├── App.vue         # 根组件
├── main.js         # 入口文件
└── permission.js   # 权限相关逻辑
```

## 4. 主要页面

- Login.vue：登录 / 注册页面
- Chat.vue：聊天主页面，包含会话侧边栏、消息区和输入框
- Home.vue：首页入口（当前项目中较少直接使用）

## 5. 运行方式

### 安装依赖

```bash
npm install
```

### 启动开发环境

```bash
npm run dev
```

启动后可在浏览器中访问本地开发地址，通常为：

```text
http://localhost:5173
```

### 构建生产版本

```bash
npm run build
```

## 6. 环境配置

项目通过环境变量配置后端接口地址，通常需要在项目根目录下创建 `.env` 文件，例如：

```env
VITE_API_BASE_URL=http://localhost:8000
```

如果后端地址不同，请根据实际部署地址调整。

## 7. 与后端的关系

前端通过 Axios 向后端发送请求，主要包含：

- 用户认证接口
- 会话管理接口
- 消息历史接口
- 聊天生成接口

## 8. 说明

当前前端页面以聊天助手交互为核心，适合配合后端的 FastAPI 服务一起使用，便于进行 AI 对话、RAG 问答和会话管理的完整体验演示。
