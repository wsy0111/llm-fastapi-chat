import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from openai import OpenAI
from datetime import datetime
from fastapi.staticfiles import StaticFiles

# 全局变量：仅保留聊天上下文，删除文档相关全局变量
chat_history = []

# 读取配置文件
load_dotenv()
app = FastAPI(title="双模式LLM对话接口服务（云端/本地Ollama）")


# 首页访问html
@app.get("/")
def read_root():
    return FileResponse("index.html")

# 读取切换开关
use_local = os.getenv("USE_LOCAL_MODEL", "false") == "true"

# 根据开关自动初始化对应客户端
if use_local:
    # 本地Ollama模型，不需要密钥
    client = OpenAI(
        base_url="http://127.0.0.1:11434/v1",
        api_key="dummy"  # Ollama不需要密钥，随便填占位
    )
    model_name = "deepseek-r1:1.5b"
else:
    # 云端DeepSeek，读取密钥
    client = OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com/v1"
    )
    model_name = "deepseek-chat"

# 请求参数模板
class ChatRequest(BaseModel):
    prompt: str
    temperature: float = 0.7
    max_tokens: int = 1024

@app.get("/health", summary="服务健康检测")
def service_home():
    run_mode = "本地Ollama离线模式" if use_local else "云端DeepSeek在线模式"
    return {
        "当前运行模式": run_mode,
        "调试文档地址": "http://127.0.0.1:8000/docs"
    }

# 核心问答接口
@app.post("/chat", summary="LLM智能问答接口")
def chat_service(req: ChatRequest):
    global chat_history
    # 校验空输入
    if not req.prompt.strip():
        raise HTTPException(status_code=400, detail="提问内容不能为空")

    try:
        user_input = req.prompt

        # 获取服务器当前真实时间
        user_input = req.prompt
        now = datetime.now().strftime("%Y年%m月%d日")
        # 用户提问强制前置固定日期+格式约束
        full_prompt = f"硬性要求：只输出【{now}】，除此之外一个字都不能多。问题：{user_input}"
        system_text = "严格按照给定固定日期输出，禁止输出其他任何文字、解释、过往时间。"

        messages = [
                       {"role": "system", "content": system_text}
                   ] + chat_history + [{"role": "user", "content": full_prompt}]

        # 调用大模型
        res = client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=req.temperature,
            max_tokens=req.max_tokens
        )

        # 提取AI回复
        ai_answer = res.choices[0].message.content

        # 保存本轮问答，实现多轮上下文记忆
        chat_history.append({"role": "user", "content": full_prompt})
        chat_history.append({"role": "assistant", "content": ai_answer})

        return {
            "状态码": 200,
            "当前模型": model_name,
            "运行模式": "本地离线" if use_local else "云端在线",
            "用户提问": user_input,
            "AI回答": ai_answer
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"大模型调用失败，原因：{str(e)}")