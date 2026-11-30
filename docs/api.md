# API 接口文档

## 基础信息

- **Base URL**: `http://localhost:8000`
- **版本**: v0.1.0
- **数据格式**: JSON

---

## 端点列表

### 1. 临界产量计算

**POST** `/critical_rate`

计算底水油藏隔板临界产量。

**请求体:**
```json
{
  "k_h": 150,        // 水平渗透率 (mD)
  "h_b": 8.5,        // 隔板有效厚度 (m)
  "B_o": 1.25,       // 体积系数
  "mu_o": 3.2,       // 原油粘度 (mPa·s)
  "r_e": 450,        // 外半径 (m)
  "r_w": 0.12,       // 井半径 (m)
  "delta_p": 4.5,    // 生产压差 (MPa)
  "k_v": 45          // 垂向渗透率 (mD), 可选
}
```

**响应:**
```json
{
  "Q_crit_barrier": 11857.9,
  "safe_production_rate": 8300.6,
  "safety_factor": 0.7
}
```

---

### 2. 产量递减预测

**POST** `/decline_forecast`

生成 Arps 递减曲线预测。

**请求体:**
```json
{
  "q_i": 6500,       // 初始产量 (m³/d)
  "D_i": 0.15,       // 初始递减率 (0.15 = 15%/年)
  "b": 0.6,          // 双曲指数 (0-1)
  "years": 15        // 预测年限，默认 15
}
```

**响应:**
```json
{
  "forecast": [
    {"year": 0, "rate": 6500.0, "cumulative": 0.0},
    {"year": 1, "rate": 5630.4, "cumulative": 2213800.0},
    {"year": 2, "rate": 4933.0, "cumulative": 4141600.0},
    ...
  ]
}
```

---

### 3. NPV 估算

**POST** `/npv_estimate`

估算油田项目 NPV（简化版）。

**请求体:**
```json
{
  "q_i": 6500,
  "D_i": 0.15,
  "b": 0.6,
  "price": 80,         // 油价 ($/bbl)
  "opex": 20,          // 操作成本 ($/bbl)
  "discount_rate": 0.10,  // 折现率，默认 10%
  "years": 15
}
```

**响应:**
```json
{
  "npv_usd": 12500000.00,
  "discount_rate": 0.10,
  "years": 15
}
```

---

### 4. 标准列表

**GET** `/standards`

获取支持的评估标准列表。

**响应:**
```json
{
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
```

---

## 错误处理

所有错误返回统一格式：

```json
{
  "detail": "错误描述信息"
}
```

常见错误码：
- `400`: 参数错误
- `500`: 服务器内部错误

---

## 使用示例 (Python)

```python
import requests

# 临界产量计算
response = requests.post('http://localhost:8000/critical_rate', json={
    'k_h': 150, 'h_b': 8.5, 'B_o': 1.25, 'mu_o': 3.2,
    'r_e': 450, 'r_w': 0.12, 'delta_p': 4.5, 'k_v': 45
})
print(response.json())
```
