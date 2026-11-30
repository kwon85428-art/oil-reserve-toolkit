"""Arps 递减曲线分析：指数/双曲/调和三种模式"""
import math
from dataclasses import dataclass
from typing import Literal, List, Tuple

DeclineType = Literal["exponential", "hyperbolic", "harmonic"]

@dataclass
class DeclineParams:
    """递减曲线参数"""
    q_i: float        # 初始产量 (m³/d)
    D_i: float        # 初始递减率 (/yr, e.g., 0.15 = 15%/年)
    b: float          # 双曲指数 (0-1, b=0 为指数，b=1 为调和)
    
    def validate(self) -> None:
        if not 0 <= self.b <= 1:
            raise ValueError(f"双曲指数 b 必须在 0-1 之间，当前：{self.b}")
        if self.D_i <= 0 or self.D_i > 1:
            raise ValueError(f"递减率 D_i 应在 0-1 之间，当前：{self.D_i}")
        if self.q_i <= 0:
            raise ValueError(f"初始产量必须为正数，当前：{self.q_i}")

class ArpsDecline:
    """Arps 递减曲线计算器"""
    
    def __init__(self, params: DeclineParams):
        self.params = params
        params.validate()
    
    def rate(self, t: float) -> float:
        """
        计算 t 时刻的产量
        
        Args:
            t: 时间 (年)
            
        Returns:
            t 时刻的产量 (m³/d)
        """
        p = self.params
        
        if p.b == 0:
            # 指数递减
            return p.q_i * math.exp(-p.D_i * t)
        elif p.b == 1:
            # 调和递减
            return p.q_i / (1 + p.D_i * t)
        else:
            # 双曲递减
            return p.q_i / ((1 + p.b * p.D_i * t) ** (1 / p.b))
    
    def cumulative(self, t: float) -> float:
        """
        计算 0 到 t 的累计产量
        
        Returns:
            累计产量 (m³) - 注意单位转换：日产量 × 365 × 年数
        """
        p = self.params
        
        if p.b == 0:
            # 指数递减积分
            cum = (p.q_i * 365 / p.D_i) * (1 - math.exp(-p.D_i * t))
        elif p.b == 1:
            # 调和递减积分
            cum = (p.q_i * 365 / p.D_i) * math.log(1 + p.D_i * t)
        else:
            # 双曲递减积分
            factor = p.q_i * 365 / (p.D_i * (1 - p.b))
            term = (1 + p.b * p.D_i * t) ** ((p.b - 1) / p.b)
            cum = factor * (1 - term)
        
        return cum
    
    def time_to_rate(self, q_target: float) -> float:
        """
        反推产量降到 q_target 所需的时间
        
        Returns:
            时间 (年)
        """
        p = self.params
        
        if q_target >= p.q_i:
            return 0.0
        
        if p.b == 0:
            # 指数递减反解
            t = -math.log(q_target / p.q_i) / p.D_i
        elif p.b == 1:
            # 调和递减反解
            t = (p.q_i / q_target - 1) / p.D_i
        else:
            # 双曲递减反解
            t = ((p.q_i / q_target) ** p.b - 1) / (p.b * p.D_i)
        
        return max(0, t)
    
    def forecast(self, years: int = 15, step: float = 1.0) -> List[Tuple[float, float, float]]:
        """
        生成产量预测表
        
        Args:
            years: 预测年限
            step: 时间步长 (年)
            
        Returns:
            [(t, rate_t, cumulative_t), ...]
        """
        result = []
        t = 0
        cum = 0
        
        while t <= years:
            rate = self.rate(t)
            if t > 0:
                dt = min(step, years - (t - step))
                avg_rate = (self.rate(t - step) + rate) / 2
                cum += avg_rate * 365 * dt
            
            result.append((t, rate, cum))
            t += step
        
        return result
    
    def economic_life(self, q_econ: float) -> float:
        """
        计算经济极限产量对应的开采年限
        
        Args:
            q_econ: 经济极限产量 (m³/d)
            
        Returns:
            可采年限 (年)
        """
        return self.time_to_rate(q_econ)
    
    def ultimate_recovery(self, q_econ: float) -> float:
        """
        计算经济极限下的最终可采储量
        
        Args:
            q_econ: 经济极限产量 (m³/d)
            
        Returns:
            最终可采储量 (m³)
        """
        t_econ = self.economic_life(q_econ)
        return self.cumulative(t_econ)

# 便捷函数
def create_decline(q_i: float, D_i: float, b: float) -> ArpsDecline:
    """创建递减曲线计算器"""
    params = DeclineParams(q_i=q_i, D_i=D_i, b=b)
    return ArpsDecline(params)
