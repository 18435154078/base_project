# Base Project

这是一个基于前后端分离架构的 AI 智能助手项目，包含前端界面和后端服务。

## 项目简介

本项目由两个子项目组成：

- base_client：Vue 3 + Vite 开发的前端应用，提供登录、注册、聊天、会话管理等交互界面。
- base_server：FastAPI + Python 开发的后端服务，提供用户认证、聊天生成、会话管理、文件上传与 RAG 知识库问答能力。

## 主要功能

- 用户登录与注册
- AI 对话与流式回复
- 会话创建、切换与删除
- 上传文档并基于知识库进行问答
- 支持 Docker 部署

## 技术栈

- 前端：Vue 3、Vite、Vue Router、Pinia、Axios
- 后端：Python、FastAPI、SQLAlchemy、Redis、MySQL、LangChain

## 目录说明

```text
base_client/   前端项目
base_server/   后端项目
```

## 使用方式

1. 启动后端服务
2. 启动前端应用
3. 通过浏览器访问前端页面与 AI 助手进行交互
