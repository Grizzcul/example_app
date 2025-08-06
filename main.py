import json
import hashlib
import redis
import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# ---------- 1. 配置 ----------
REDIS_URL = "redis://localhost:6379/0"          # 本机 Docker 开的
DIFY_CHAT_URL = "http://localhost/v1/chat-messages"
DIFY_API_KEY  = "Bearer app-nY5cxofGQMXWBODsFFb4yJ64"
DIFY_USER     = "translator_user"

# ---------- 2. 初始化 ----------
app = FastAPI()
r = redis.Redis.from_url(REDIS_URL, decode_responses=True)

# ---------- 3. 请求/响应模型 ----------
class TranslateRequest(BaseModel):
    text: str
    target_lang: str

class TranslateResponse(BaseModel):
    translated_text: str

# ---------- 4. 工具函数 ----------
def build_cache_key(text: str, lang: str) -> str:
    """保证 key 唯一且简短"""
    raw = f"{text}||{lang}"
    return "tr:" + hashlib.md5(raw.encode()).hexdigest()

def call_dify(text: str, target_lang: str) -> str:
    """
    真正调 Dify 的函数。
    这里用同步 requests 即可，后期可换成 aiohttp。
    """
    payload = {
    "inputs": {},
    "query": f"把下面这句话翻译成{target_lang}：\n{text}",
    "response_mode": "blocking",
    "user": "translator_user"
    }
    headers = {
    "Authorization": "Bearer app-nY5cxofGQMXWBODsFFb4yJ64",
    "Content-Type": "application/json"
    }
    resp = requests.post(DIFY_CHAT_URL, json=payload, headers=headers, timeout=30)
    if resp.status_code != 200:
        raise HTTPException(status_code=500, detail=f"Dify 错误: {resp.text}")
    data = resp.json()
    # Dify 返回结构：{"answer": "xxx"}
    return data.get("answer", "").strip()

# ---------- 5. 路由 ----------
@app.post("/translate", response_model=TranslateResponse)
def translate(req: TranslateRequest):
    key = build_cache_key(req.text, req.target_lang)

    # 1. 先查缓存
    cached = r.get(key)
    if cached:
        return {"translated_text": cached}

    # 2. 缓存未命中，调 Dify
    translated = call_dify(req.text, req.target_lang)

    # 3. 写回缓存（永不过期，或自行设置 ex=3600 等）
    r.set(key, translated, ex=3600)

    return {"translated_text": translated}