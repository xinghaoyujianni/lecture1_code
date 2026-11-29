
# 安裝一下依賴：pip install -r requirements.txt

import os
import gradio as gr
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()  # 从 .env 读取 API Key

client = OpenAI(
    api_key=os.getenv("ARK_API_KEY"),
    base_url=os.getenv("API_BASE_URL"),
)

def predict(message, history):
    # history:[(用户消息1, AI回复1), (用户消息2, AI回复2)]
    messages = [{"role": m["role"], "content": m["content"]} for m in history]
    messages.append({"role": "user", "content": message})
    reply = {"role": "assistant", "content": ""}
    for chunk in client.chat.completions.create(
        model=os.getenv("API_MODEL"),
        messages=messages,
        stream=True,          # 打开流式输出
    ):
        # 流结束前服务端会补一个只带 usage 的 chunk，它的 choices 是空列表，
        # 直接取 choices[0] 会 IndexError，所以先跳过。
        if not chunk.choices:
            continue
        reply["content"] += chunk.choices[0].delta.content or ""
        yield reply           # 每收到一段就刷新页面

# Gradio 官方分享服务器 gradio-live.com:7000 的 TLS 证书已过期，frpc 开启校验证书
# 时会报 "login to server failed: session shutdown"，导致拿不到分享链接。
# 显式指定分享服务器地址可跳过证书下载 + TLS 校验，再用 https 还原正确的公网链接。
gr.ChatInterface(predict, title="我的第一个 AI 应用").launch(
    share=True,
    share_server_address="gradio-live.com:7000",
    share_server_protocol="https",
)