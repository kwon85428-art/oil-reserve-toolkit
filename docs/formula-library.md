# 公式库 - 储量评估核心公式全集

## 1. 隔板临界产量理论（李传亮创新）

### 1.1 传统 Dupuit 公式

$$Q_{crit,Dupuit} = \frac{2\pi k_h h^2 \Delta p}{\mu_o B_o \ln(r_e/r_w)}$$

其中：
- $k_h$: 水平渗透率 (mD)
- $h$: 油层总厚度 (m)，通常取 $3h_b$
- $\Delta p$: 生产压差 (MPa)
- $\mu_o$: 原油粘度 (mPa·s)
- $B_o$: 体积系数 (m³/m³)
- $r_e$: 外半径 (m)
- $r_w$: 井半径 (m)

### 1.2 李传亮隔板理论公式

$$Q_{crit,barrier} = \frac{2\pi k_h h_b^2 \Delta p}{\mu_o B_o \ln(r_e/r_w)} \times f\left(\frac{k_v}{k_h}\right)$$

其中：
- $h_b$: **隔板有效厚度** (m) — 关键改进点
- $f(k_v/k_h)$: 隔板因子，考虑垂向渗透率影响
  $$f = 1 + 0.5 \sqrt{\frac{k_v}{k_h}}$$

**核心结论：**
- $Q_{crit,barrier} > Q_{crit,Dupuit}$ （在相同条件下）
- 与 $h_b^2$ 成正比 — 这是隔板控水采油的理论基础
- 隔板越厚，允许的配产上限越高

---

## 2. Arps 递减曲线方程

### 2.1 通用形式

$$q(t) = \frac{q_i}{(1 + b D_i t)^{1/b}}$$

其中：
- $q_i$: 初始产量 (m³/d)
- $D_i$: 初始递减率 (/yr)
- $b$: 双曲指数 ($0 \le b \le 1$)
- $t$: 时间 (年)

### 2.2 三种特殊情形

#### 指数递减 ($b = 0$)
$$q(t) = q_i e^{-D_i t}$$

#### 调和递减 ($b = 1$)
$$q(t) = \frac{q_i}{1 + D_i t}$$

#### 双曲递减 ($0 < b < 1$)
$$q(t) = \frac{q_i}{(1 + b D_i t)^{1/b}}$$

### 2.3 累计产量积分

$$N_p(t) = \int_0^t q(\tau) d\tau$$

**指数递减:**
$$N_p(t) = \frac{q_i}{D_i}(1 - e^{-D_i t})$$

**调和递减:**
$$N_p(t) = \frac{q_i}{D_i} \ln(1 + D_i t)$$

**双曲递减:**
$$N_p(t) = \frac{q_i}{D_i(1-b)} \left[1 - (1 + b D_i t)^{\frac{b-1}{b}}\right]$$

### 2.4 经济极限反推

当 $q(t) = q_{econ}$ 时，可解出开采年限 $t_{econ}$：

**指数递减:**
$$t_{econ} = -\frac{\ln(q_{econ}/q_i)}{D_i}$$

**调和递减:**
$$t_{econ} = \frac{q_i/q_{econ} - 1}{D_i}$$

**双曲递减:**
$$t_{econ} = \frac{(q_i/q_{econ})^b - 1}{b D_i}$$

---

## 3. 物质平衡方程（单相油闭式油藏）

### 3.1 基本形式

$$N(B_o - B_{oi}) + N m B_{oi} \left(\frac{c_f + c_w S_w}{1-S_w}\right)\Delta p = N_p B_o$$

简化版（忽略溶解气）:
$$\Delta p = \frac{N_p B_o}{N c_t B_{oi}}$$

其中：
- $N$: 地质储量 (m³)
- $c_t$: 综合压缩系数
- $\Delta p$: 压力下降 (MPa)

---

## 4. 含水上升预测（甲型水驱曲线）

### 4.1 对数关系

$$\log\left(\frac{f_w}{1-f_w}\right) = A + B N_p$$

或等价形式:
$$f_w = \frac{1}{1 + e^{-(A + B N_p)}} = \frac{1}{1 + C e^{-B N_p}}$$

其中：
- $f_w$: 含水率
- $N_p$: 累计产量
- $A, B, C$: 经验常数（由历史数据拟合）

### 4.2 五阶段划分

| 阶段 | 含水率 $f_w$ | 特征 |
|------|--------------|------|
| 见水前 | $< 1\%$ | 纯油期 |
| 初见水 | $1\% - 5\%$ | 见水标志 |
| 中含水 | $20\% - 60\%$ | 快速上升期 |
| 高含水 | $60\% - 90\%$ | 稳产末期 |
| 特高含水 | $> 90\%$ | 衰退期 |

---

## 5. 应力敏感修正（李传亮创新）

### 5.1 孔隙度应力敏感

$$\phi_{eff} = \phi_0 \exp(-c_\phi \Delta p)$$

### 5.2 渗透率应力敏感

$$k_{eff} = k_0 \exp(-c_k \Delta p)$$

其中：
- $\phi_0, k_0$: 原始孔隙度和渗透率
- $c_\phi, c_k$: 应力敏感系数（实验测定）
- $\Delta p$: 压力降

**应用：** 低压区块的可采储量需要向下修正

---

## 6. 容积法储量计算

### 6.1 原油储量

$$N = 100 \times A \times h \times \phi \times S_o \times \frac{\rho_o}{B_o}$$

单位：万吨

其中：
- $A$: 面积 (km²)
- $h$: 有效厚度 (m)
- $\phi$: 孔隙度 (%)
- $S_o$: 含油饱和度 (%)
- $\rho_o$: 地面密度 (t/m³)
- $B_o$: 体积系数

### 6.2 天然气储量

$$G = 0.01 \times A \times h \times \phi \times S_g \times \frac{P_i}{P_{sc}} \times \frac{T_{sc}}{T} \times \frac{1}{Z_i}$$

单位：亿 m³

---

## 7. 标准调整因子

不同评估标准的储量调整系数：

| 标准 | 置信度 | 调整因子 |
|------|--------|---------|
| SEC S-K 1300 | P90 | $0.7 \times V_{raw}$ |
| SPE-PRMS | P50 | $1.0 \times V_{raw}$ |
| GB/T 19492 | P50 | $0.85 \times V_{raw}$ |

通用公式:
$$V_{adjusted} = V_{raw} \times F_{standard} \times F_{confidence}$$

其中:
- $F_{standard}$: 标准因子 (SEC=0.7, PRMS=1.0, 国标=0.85)
- $F_{confidence}$: 置信度因子 (P90=0.7, P50=1.0, P10=1.3)

---

## 参考文献

1. 李传，《油藏工程原理》第四版，石油工业出版社，2020
2. Arps, J.J. (1945). "Analysis of Decline Curves". Trans. AIME.
3. SPE-PRMS (2007). "Petroleum Resources Management System"
4. SEC S-K 1300 (2010). "Modernization of Oil and Gas Reserve Reporting"
