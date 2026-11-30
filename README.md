# 🛢️ oil-reserve-toolkit · 油气储量评估工具包

**一套支持 SEC/PRMS/中国国标三套标准动态切换的开源储量评估工具链。**

## 🎯 定位

- **问题**：跨境并购/财报审计时，需要按不同标准重算储量 NPV，传统方法靠 Excel 手工翻公式，易错且慢
- **方案**：数据只输一次 → 选择标准 → 系统自动适配参数口径 → 输出合规报告
- **覆盖场景**：上市公司年报 (SEC)、技术尽调 (PRMS)、国内备案 (GB/T)

## 📦 包含模块

```
oil-reserve-toolkit/
├── docs/                    # 1. 文档化
│   ├── api.md              # API 接口说明
│   ├── formula-library.md  # 公式全集 (LaTeX+ 中文注释)
│   └── data-sources.md     # 数据来源与引用规范
│
├── python/                  # 2. Python 封装
│   ├── reserve_calc/       # 核心计算库
│   │   ├── __init__.py
│   │   ├── standards.py    # 标准映射引擎
│   │   ├── decline.py      # Arps 递减曲线
│   │   ├── material_balance.py
│   │   ├── water_cut.py
│   │   └── volatility.py   # 应力敏感修正
│   ├── tests/
│   └── requirements.txt
│
├── web/                     # 3. Web 版在线计算器
│   ├── frontend/           # React + TypeScript
│   │   ├── src/
│   │   │   ├── components/
│   │   │   ├── pages/
│   │   │   └── services/
│   │   └── package.json
│   ├── backend/            # FastAPI (Python)
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── api/
│   │   │   └── core/
│   │   └── requirements.txt
│   └── docker-compose.yml
│
├── excel/                   # 4. Excel 原型 (参考实现)
│   └── reservoir_barrier_critical_rate.xlsx
│
├── standards/               # 5. 制度文本 (来自 oil-chuliang)
│   ├── QSY01180-2020.md
│   ├── QSY01182-2020.md
│   └── SEC-K1300-summary.md
│
├── LICENSE                 # MIT 协议
├── README.md
└── CONTRIBUTING.md
```

## 🚀 快速开始

### 方式一：Excel 直接使用
下载 `excel/reservoir_barrier_critical_rate.xlsx`，打开即用。  
👉 [在线预览](https://www.workbuddy.ai/space/d/vbFKB9eBt4vuK8l1ZcpINZ)

### 方式二：Python SDK
```python
from reserve_calc import Standards, ReservesCalculator

# 初始化计算器
calc = ReservesCalculator()

# 输入参数
params = {
    'k_h': 150,        # mD
    'h_b': 8.5,        # m
    'B_o': 1.25,       # m³/m³
    'μ_o': 3.2,        # mPa·s
    'r_e': 450,        # m
    'r_w': 0.12,       # m
    'Δp': 4.5,         # MPa
    'k_v': 45,         # mD
}

# 切换到 SEC 标准并计算
calc.set_standard('SEC S-K 1300')
q_crit = calc.critical_rate(params)
print(f"临界产量：{q_crit:.1f} m³/d")

# 切换到 PRMS 标准，自动适配
calc.set_standard('SPE-PRMS')
npv_prms = calc.npv_forecast(q_crit, discount_rate=0.10)
```

### 方式三：Web 在线版
```bash
cd web && docker-compose up -d
# 访问 http://localhost:3000
```

## 📊 核心功能

| 模块 | 功能 | 标准联动 | 状态 |
|------|------|---------|------|
| 临界产量计算 | 隔板理论 vs Dupuit | ✅ | ✅ |
| Arps 递减预测 | 指数/双曲/调和 | ✅ | ✅ |
| 物质平衡压力 | 闭式油藏模型 | ✅ | ✅ |
| 含水上升预测 | 甲型水驱曲线 | ✅ | ✅ |
| 可采储量动态 | 应力敏感修正 | ✅ | ✅ |
| 开采年限预测 | 经济极限反推 | ✅ | ✅ |
| 多标准 NPV | SEC/PRMS/国标三算对比 | ✅ | 🚧 |
| 双语报告生成 | PDF/Word 导出 | ✅ | 🚧 |

## 🤖 LLM 分析通道（Intern-Discovery）

Web 版内置 AI 分析面板，把计算结果作为上下文转发给上海 AI Lab Intern-Discovery 端点（intern-s2 等 11 个模型，OpenAI 兼容）。

**两种部署形态：**

| 形态 | 调用路径 | Key 位置 |
|------|---------|---------|
| FastAPI 后端（推荐） | 前端 → `/llm_analyze`（同源代理） | 服务端环境变量，浏览器不可见 |
| 纯静态部署（回退） | 前端 → discovery-api 直调 | 浏览器 localStorage，用户自填 |

**后端配置**（复制 `.env.example` 为 `.env`）：

```bash
DISCOVERY_BASE_URL=https://discovery-api.intern-ai.org.cn/v1
DISCOVERY_API_KEY=sk-...        # 绝不入 git
LLM_MODEL=intern-s2            # 默认模型
```

**实测记录**(2026-11-30):`POST /llm_analyze` 端到端通过,intern-s2 对「k_v 降至 20 mD 时安全配产如何变化」给出 Chaperon 关系式分析 + 工程建议。注意 intern-s2 是推理模型,响应含 `reasoning_content`(思维链,前端可折叠展示)。

**Python SDK 用法**(批量/可编程场景):

```python
from reserve_calc.llm import LLMAnalyzer

llm = LLMAnalyzer()   # key 读环境变量 DISCOVERY_API_KEY
r = llm.analyze("k_v 降到 20 mD 安全配产如何变化?",
                context={"Q_crit": "11857.9 m3/d", "k_v": "45 mD"})
print(r.answer, r.reasoning)          # 回答 + 思维链

# 批量 + 敏感性汇总
llm.batch_analyze([{"question": ...}, {"question": ...}])
llm.sensitivity_summary({"k_v": [20, 45], "delta_p": [3, 5]})
```

内置推理模型两坑的处理:6000 token 预算起步、空正文自动加倍重试;`reasoning_content` 单独解析。测试:`python/tests/test_llm.py`(离线 3 组 + 有 key 时真实调用)。

## 🔗 关联项目

- **[oil-chuliang](https://github.com/kwon85428-art/oil-chuliang)**: 石油储量专题库（制度文本 + 技术谱系）
- **[oilgas-reserve-research](https://github.com/kwon85428-art/oilgas-reserve-research)**: Skill 路由层（7 张能力卡）

## 📜 许可证

MIT License - 欢迎 Fork & Star

## 🤝 贡献指南

欢迎提交 Issue/Pull Request，特别是：
- 补充更多国际标准的边界条件
- 增加 CCUS/非常规油气模块
- 优化 Web 交互体验

---

*2026-11-30 建立 · 阿枢 ⚙️*
