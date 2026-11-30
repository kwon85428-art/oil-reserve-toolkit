"""
油气储量评估核心计算库

Usage:
    from reserve_calc import ReservesCalculator
    
    calc = ReservesCalculator()
    calc.set_standard("SPE-PRMS")
    
    # 临界产量计算
    q_crit = calc.critical_rate(k_h=150, h_b=8.5, B_o=1.25, mu_o=3.2, 
                                 r_e=450, r_w=0.12, delta_p=4.5, k_v=45)
    
    # 产量预测
    forecast = calc.decline_forecast(q_i=6500, D_i=0.15, b=0.6, years=15)
    
    # 经济寿命
    life = calc.economic_life(q_i=6500, D_i=0.15, b=0.6, q_econ=50)
"""

from .standards import StandardsEngine, StandardParams, get_standard_params, set_standard
from .decline import ArpsDecline, DeclineParams, create_decline
from .critical_rate import BarrierCriticalRate, BarrierParams, calculate_barrier_critical_rate

__version__ = "0.1.0"
__all__ = [
    "ReservesCalculator",
    "StandardsEngine",
    "StandardParams",
    "ArpsDecline",
    "DeclineParams",
    "BarrierCriticalRate",
    "BarrierParams",
    "get_standard_params",
    "set_standard",
    "create_decline",
    "calculate_barrier_critical_rate",
]


class ReservesCalculator:
    """统一的储量评估计算器（封装所有模块）"""
    
    def __init__(self):
        self._standards = StandardsEngine()
    
    @property
    def current_standard(self) -> StandardParams:
        """当前选用的标准"""
        return self._standards.current
    
    def set_standard(self, standard: str) -> None:
        """切换评估标准"""
        self._standards.set_standard(standard)
    
    def critical_rate(self, **kwargs) -> dict:
        """
        计算隔板临界产量
        
        Args:
            k_h: 水平渗透率 (mD)
            h_b: 隔板有效厚度 (m)
            B_o: 体积系数 (m³/m³)
            mu_o: 原油粘度 (mPa·s)
            r_e: 外半径 (m)
            r_w: 井半径 (m)
            delta_p: 生产压差 (MPa)
            k_v: 垂向渗透率 (mD), 可选
            
        Returns:
            包含 Q_crit_barrier, Q_crit_dupuit, ratio, safe_rate 等的字典
        """
        params = BarrierParams(**kwargs)
        return calculate_barrier_critical_rate(params)
    
    def decline_forecast(self, q_i: float, D_i: float, b: float, 
                         years: int = 15) -> list:
        """
        生成产量递减预测
        
        Args:
            q_i: 初始产量 (m³/d)
            D_i: 初始递减率 (/yr)
            b: 双曲指数
            years: 预测年限
            
        Returns:
            [(t, rate, cumulative), ...]
        """
        decline = create_decline(q_i=q_i, D_i=D_i, b=b)
        return decline.forecast(years=years)
    
    def economic_life(self, q_i: float, D_i: float, b: float, 
                      q_econ: float) -> float:
        """
        计算经济极限对应的开采年限
        
        Args:
            q_i: 初始产量 (m³/d)
            D_i: 初始递减率 (/yr)
            b: 双曲指数
            q_econ: 经济极限产量 (m³/d)
            
        Returns:
            可采年限 (年)
        """
        decline = create_decline(q_i=q_i, D_i=D_i, b=b)
        return decline.economic_life(q_econ)
    
    def ultimate_recovery(self, q_i: float, D_i: float, b: float,
                          q_econ: float) -> float:
        """
        计算最终可采储量
        
        Returns:
            最终可采储量 (m³)
        """
        decline = create_decline(q_i=q_i, D_i=D_i, b=b)
        return decline.ultimate_recovery(q_econ)
    
    def npv_estimate(self, q_i: float, D_i: float, b: float,
                     price: float, opex: float, years: int = 15) -> float:
        """
        估算 NPV（简化版，未考虑税收和折现率变化）
        
        Args:
            q_i: 初始产量 (m³/d)
            D_i: 初始递减率
            b: 双曲指数
            price: 油价 ($/bbl)
            opex: 操作成本 ($/bbl)
            years: 预测年限
            
        Returns:
            NPV (USD) - 按当前标准的折现率
        """
        decline = create_decline(q_i=q_i, D_i=D_i, b=b)
        discount_rate = self._standards.current.discount_rate
        
        npv = 0
        for t in range(1, years + 1):
            # 当年平均产量
            rate_avg = (decline.rate(t - 1) + decline.rate(t)) / 2
            annual_prod = rate_avg * 365 / 6.29  # m³ -> bbl
            
            revenue = annual_prod * price
            cost = annual_prod * opex
            cash_flow = (revenue - cost) / ((1 + discount_rate) ** t)
            npv += cash_flow
        
        return npv
