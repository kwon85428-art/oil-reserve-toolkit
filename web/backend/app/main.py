"""FastAPI 后端：储量评估 API 服务"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import math
import os
import httpx

app = FastAPI(title="油气储量评估 API", version="0.2.0")

# === LLM 分析通道（上海 AI Lab Intern-Discovery）===
DISCOVERY_BASE_URL = os.environ.get(
    "DISCOVERY_BASE_URL", "https://discovery-api.intern-ai.org.cn/v1"
)
DISCOVERY_API_KEY = os.environ.get("DISCOVERY_API_KEY", "")
DEFAULT_LLM_MODEL = os.environ.get("LLM_MODEL", "intern-s2")

# === 数据模型 ===
class BarrierParams(BaseModel):
    k_h: float
    h_b: float
    B_o: float
    mu_o: float
    r_e: float
    r_w: float
    delta_p: float
    k_v: Optional[float] = None

class DeclineParams(BaseModel):
    q_i: float
    D_i: float
    b: float
    years: int = 15

class NPVRequest(BaseModel):
    q_i: float
    D_i: float
    b: float
    price: float
    opex: float
    discount_rate: float = 0.10
    years: int = 15

# === 计算函数 ===
def calc_critical_rate_barrier(params: BarrierParams) -> float:
    """隔板临界产量"""
    numerator = 2 * math.pi * params.k_h * params.h_b**2 * params.delta_p
    denominator = params.mu_o * params.B_o * math.log(params.r_e / params.r_w)
    base_rate = numerator / denominator
    
    if params.k_v and params.k_v > 0:
        kv_ratio = params.k_v / params.k_h
        f_factor = 1.0 + 0.5 * math.sqrt(kv_ratio)
    else:
        f_factor = 1.0
    
    return base_rate * f_factor

def arps_rate(q_i: float, D_i: float, b: float, t: float) -> float:
    """Arps 递减曲线"""
    if b == 0:
        return q_i * math.exp(-D_i * t)
    elif b == 1:
        return q_i / (1 + D_i * t)
    else:
        return q_i / ((1 + b * D_i * t) ** (1 / b))

def calculate_npv(params: NPVRequest) -> float:
    """估算 NPV"""
    npv = 0
    for t in range(1, params.years + 1):
        rate_avg = (arps_rate(params.q_i, params.D_i, params.b, t-1) + 
                    arps_rate(params.q_i, params.D_i, params.b, t)) / 2
        annual_prod = rate_avg * 365 / 6.29  # m³ -> bbl
        
        cash_flow = (annual_prod * (params.price - params.opex)) / ((1 + params.discount_rate) ** t)
        npv += cash_flow
    
    return npv

# === API 端点 ===
@app.get("/")
async def root():
    return {"message": "油气储量评估 API", "version": "0.2.0"}

@app.post("/critical_rate")
async def get_critical_rate(params: BarrierParams):
    """计算隔板临界产量"""
    try:
        q_crit = calc_critical_rate_barrier(params)
        safe_rate = q_crit * 0.7
        return {
            "Q_crit_barrier": round(q_crit, 1),
            "safe_production_rate": round(safe_rate, 1),
            "safety_factor": 0.7
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/decline_forecast")
async def get_decline_forecast(params: DeclineParams):
    """产量递减预测"""
    try:
        forecast = []
        for t in range(params.years + 1):
            rate = arps_rate(params.q_i, params.D_i, params.b, t)
            cumulative = 0
            for i in range(int(t)):
                avg_rate = (arps_rate(params.q_i, params.D_i, params.b, i) + 
                           arps_rate(params.q_i, params.D_i, params.b, i+1)) / 2
                cumulative += avg_rate * 365
            
            forecast.append({
                "year": t,
                "rate": round(rate, 1),
                "cumulative": round(cumulative, 2)
            })
        
        return {"forecast": forecast}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/npv_estimate")
async def estimate_npv(request: NPVRequest):
    """NPV 估算"""
    try:
        npv = calculate_npv(request)
        return {
            "npv_usd": round(npv, 2),
            "discount_rate": request.discount_rate,
            "years": request.years
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

class LLMAnalyzeRequest(BaseModel):
    question: str
    context: Optional[Dict[str, Any]] = None
    model: Optional[str] = None

# === LLM 代理端点 ===
@app.get("/llm_models")
async def list_llm_models():
    """列出 Intern-Discovery 端点可用模型（服务端缓存 10 分钟）"""
    if not DISCOVERY_API_KEY:
        raise HTTPException(status_code=500, detail="服务端未配置 DISCOVERY_API_KEY 环境变量")
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get(
            f"{DISCOVERY_BASE_URL}/models",
            headers={"Authorization": f"Bearer {DISCOVERY_API_KEY}"},
        )
        if resp.status_code != 200:
            raise HTTPException(status_code=502, detail=f"上游返回 {resp.status_code}")
        data = resp.json()
        return {
            "models": [
                {"id": m["id"], "active": m.get("status") == "active", "context_length": m.get("context_length")}
                for m in data.get("data", [])
            ]
        }

@app.post("/llm_analyze")
async def llm_analyze(request: LLMAnalyzeRequest):
    """LLM 分析代理：把计算结果作为上下文转发给 Intern-Discovery，key 不出服务端"""
    if not DISCOVERY_API_KEY:
        raise HTTPException(status_code=500, detail="服务端未配置 DISCOVERY_API_KEY 环境变量")
    model = request.model or DEFAULT_LLM_MODEL

    context_text = ""
    if request.context:
        ctx_lines = []
        for k, v in request.context.items():
            if isinstance(v, (str, int, float)):
                ctx_lines.append(f"- {k}: {v}")
        if ctx_lines:
            context_text = "计算结果上下文：\n" + "\n".join(ctx_lines) + "\n\n"

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "你是油气田开发工程师的 AI 助手。基于给定的油藏参数和计算结果，"
                    "用专业、简洁的中文回答问题，涉及公式时给出表达式。"
                ),
            },
            {
                "role": "user",
                "content": context_text + f"问题：{request.question}",
            },
        ],
        "max_tokens": 800,
    }

    try:
        async with httpx.AsyncClient(timeout=90) as client:
            resp = await client.post(
                f"{DISCOVERY_BASE_URL}/chat/completions",
                headers={
                    "Authorization": f"Bearer {DISCOVERY_API_KEY}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
        if resp.status_code != 200:
            raise HTTPException(status_code=502, detail=f"上游返回 {resp.status_code}: {resp.text[:200]}")
        data = resp.json()
        choice = data.get("choices", [{}])[0]
        msg = choice.get("message", {})
        # intern-s2 是推理模型：content 可能为空直至 finish_reason=stop，
        # reasoning_content 为思维链（可折叠展示）
        content = msg.get("content") or ""
        reasoning = msg.get("reasoning_content") or ""
        if not content.strip() and choice.get("finish_reason") != "stop":
            raise HTTPException(status_code=502, detail="模型返回空内容")
        return {
            "answer": content,
            "reasoning": reasoning or None,
            "model": data.get("model", model),
            "usage": data.get("usage"),
        }
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="上游推理超时（>90s）")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"LLM 调用失败: {str(e)}")

@app.get("/standards")
async def list_standards():
    """列出可用的评估标准"""
    return {
        "standards": [
            {
                "id": "SEC S-K 1300",
                "name": "SEC S-K 1300",
                "description": "美国 SEC 上市公司储量报告标准",
                "discount_rate": 0.10,
                "confidence_level": "P90"
            },
            {
                "id": "SPE-PRMS",
                "name": "SPE-PRMS",
                "description": "国际石油工程师协会储量资源管理体系",
                "discount_rate": 0.10,
                "confidence_level": "P90/P50/P10"
            },
            {
                "id": "GB/T 19492",
                "name": "中国国标 (GB/T 19492)",
                "description": "石油天然气资源/储量规范",
                "discount_rate": 0.10,
                "confidence_level": "P50"
            }
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
