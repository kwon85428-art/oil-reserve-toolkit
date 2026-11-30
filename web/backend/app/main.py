"""FastAPI 后端：储量评估 API 服务"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import math

app = FastAPI(title="油气储量评估 API", version="0.1.0")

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
    return {"message": "油气储量评估 API", "version": "0.1.0"}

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
