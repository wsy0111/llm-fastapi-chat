# LLM-FastAPI-Chat 大模型对话接口Demo
## 项目简介
基于Python FastAPI搭建轻量化后端接口服务，一套代码支持两种大模型调用模式：
1. 云端模式：远程调用DeepSeek LLM在线API
2. 本地离线模式：对接Ollama本地部署deepseek-r1:1.5b模型，断网可用、无调用费用
通过.env配置文件一键切换运行模式，代码使用Git托管至GitHub。

## 技术栈
Python 3.10
FastAPI / Uvicorn
python-dotenv 环境配置管理
openai兼容SDK
Ollama（本地离线模型）

## 实现功能
1. GET健康检测接口，展示当前运行模式（云端在线/本地离线）
2. POST对话接口，接收用户提问，支持多轮对话上下文记忆，连贯对话
3. Pydantic校验请求参数，拦截空白提问输入
4. 全局异常捕获，调用失败返回清晰可读报错信息
5. .env文件隔离API密钥与运行模式开关，搭配.gitignore防止敏感信息上传仓库
6. FastAPI自带/docs可视化在线接口调试页面，快速测试接口

## 本地启动步骤
### 1. 安装依赖
pip install fastapi uvicorn openai python-dotenv

### 2. 切换运行模式（修改.env配置文件）
- USE_LOCAL_MODEL=true  → Ollama本地离线模式（需提前安装Ollama并拉取deepseek-r1:1.5b模型）
- USE_LOCAL_MODEL=false → DeepSeek云端在线模式（需在.env配置DEEPSEEK_API_KEY）

### 3. 启动后端服务
uvicorn main:app --reload

### 4. 接口调试/可视化文档地址
http://127.0.0.1:8000/docs

### 5. 前端对话页面访问地址
http://127.0.0.1:8000