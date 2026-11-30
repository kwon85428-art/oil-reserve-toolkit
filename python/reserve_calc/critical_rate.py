"""底水油藏隔板临界产量计算（李传亮创新理论）"""
import math
from dataclasses import dataclass

@dataclass
class BarrierParams:
    """隔板临界产量计算参数"""
    k_h: float      # 水平渗透率 (mD)
    h_b: float      # 隔板有效厚度 (m)
    B_o: float      # 体积系数 (m³/m³)
    mu_o: float     # 原油粘度 (mPa·s)
    r_e: float      # 外半径 (m)
    r_w: float      # 井半径 (m)
    delta_p: float  # 生产压差 (MPa)
    k_v: float = None  # 垂向渗透率 (mD)，可选
    
    def __post_init__(self):
        if self.k_h <= 0 or self.h_b <= 0:
            raise ValueError("k_h 和 h_b 必须为正数")
        if self.r_e <= self.r_w:
            raise ValueError("r_e 必须大于 r_w")

class BarrierCriticalRate:
    """
    隔板临界产量计算器
    
    核心理论：李传亮《油藏工程原理》第四版
    - 传统 Dupuit 公式假设隔板无限薄，实际隔板有厚度 h_b
    - 隔板临界产量 Q_crit,barrier > Q_crit,Dupuit
    - 与 h_b²成正比，这是隔板控水采油的理论基础
    """
    
    @staticmethod
    def critical_rate_dupuit(params: BarrierParams) -> float:
        """
        传统 Dupuit 公式临界产量
        
        Q_crit = (2π * k_h * h² * Δp) / (μ_o * B_o * ln(r_e/r_w))
        
        Returns:
            临界产量 (m³/d)
        """
        # 假设总油层厚度为 h_b 的 3 倍（经验值）
        h_total = params.h_b * 3.0
        
        numerator = 2 * math.pi * params.k_h * h_total**2 * params.delta_p
        denominator = params.mu_o * params.B_o * math.log(params.r_e / params.r_w)
        
        return numerator / denominator
    
    @staticmethod
    def critical_rate_barrier(params: BarrierParams) -> float:
        """
        李传亮隔板理论临界产量
        
        Q_crit,barrier = (2π * k_h * h_b² * Δp) / (μ_o * B_o * ln(r_e/r_w)) × f(k_v/k_h)
        
        其中隔板因子 f 考虑了垂向渗透率影响
        
        Returns:
            临界产量 (m³/d)
        """
        # 基础项
        numerator = 2 * math.pi * params.k_h * params.h_b**2 * params.delta_p
        denominator = params.mu_o * params.B_o * math.log(params.r_e / params.r_w)
        base_rate = numerator / denominator
        
        # 隔板因子 f(k_v/k_h)
        if params.k_v is not None and params.k_v > 0:
            kv_ratio = params.k_v / params.k_h
            # 简化模型：f = 1 + 0.5 * sqrt(kv_ratio)
            f_factor = 1.0 + 0.5 * math.sqrt(kv_ratio)
        else:
            f_factor = 1.0
        
        return base_rate * f_factor
    
    @staticmethod
    def breakthrough_time(params: BarrierParams, q_actual: float) -> float:
        """
        预测见水时间
        
        Args:
            q_actual: 实际配产 (m³/d)
            
        Returns:
            见水时间 (天)
        """
        if q_actual <= 0:
            return float('inf')
        
        # 简化模型：t_bt = C * h_b² / q_actual
        # C 为经验系数，通常 100-500
        C = 200  # 中等情况
        
        t_bt = C * params.h_b**2 / q_actual
        return max(0, t_bt)
    
    @staticmethod
    def safe_production_rate(params: BarrierParams, safety_factor: float = 0.7) -> float:
        """
        计算安全配产
        
        Args:
            safety_factor: 安全系数（通常 0.5-0.8）
            
        Returns:
            推荐安全配产 (m³/d)
        """
        q_crit = BarrierCriticalRate.critical_rate_barrier(params)
        return q_crit * safety_factor

def calculate_barrier_critical_rate(params: BarrierParams) -> dict:
    """
    一键计算隔板临界产量全套指标
    
    Returns:
        {
            "Q_crit_barier": float,
            "Q_crit_dupuit": float,
            "ratio": float,  # barrier/Dupuit 比值
            "safe_rate": float,  # 安全配产 (0.7 系数)
            "breakthrough_1year": float  # 若按安全配产生产，1 年后是否见水
        }
    """
    q_crit_barrier = BarrierCriticalRate.critical_rate_barrier(params)
    q_crit_dupuit = BarrierCriticalRate.critical_rate_dupuit(params)
    safe_rate = BarrierCriticalRate.safe_production_rate(params)
    bt_time = BarrierCriticalRate.breakthrough_time(params, safe_rate)
    
    return {
        "Q_crit_barrier": round(q_crit_barrier, 1),
        "Q_crit_dupuit": round(q_crit_dupuit, 1),
        "ratio": round(q_crit_barrier / q_crit_dupuit, 3),
        "safe_rate": round(safe_rate, 1),
        "breakthrough_time_days": round(bt_time, 0),
        "safe_for_1year": bt_time > 365
    }
