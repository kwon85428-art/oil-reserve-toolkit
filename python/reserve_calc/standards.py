"""标准映射引擎：SEC/PRMS/中国国标三套体系参数转换"""
from dataclasses import dataclass
from typing import Dict, Any, Literal

StandardType = Literal["SEC S-K 1300", "SPE-PRMS", "GB/T 19492"]

@dataclass
class StandardParams:
    """单套标准的完整参数配置"""
    name: str
    discount_rate: float
    price_basis: str
    confidence_level: str
    probable_allowed: bool
    trial_production_months: int
    abandonment_disclosure: str
    report_currency: str
    reserve_classification: Dict[str, str]
    
    # 计算公式调整因子
    volume_factor: float = 1.0  # 容积法系数
    decline_b_max: float = 1.0  # 双曲指数上限
    
class StandardsEngine:
    """标准切换引擎"""
    
    _standards: Dict[StandardType, StandardParams] = {
        "SEC S-K 1300": StandardParams(
            name="SEC S-K 1300",
            discount_rate=0.10,
            price_basis="前 90 天日均价（强制）",
            confidence_level="P90 (仅 Proved)",
            probable_allowed=False,
            trial_production_months=12,
            abandonment_disclosure="必须折现",
            report_currency="USD",
            reserve_classification={"1P": "Proved Only", "2P": "N/A", "3P": "N/A"},
            volume_factor=0.7,  # P90 置信度，通常取期望值的 70%
            decline_b_max=0.5   # SEC 要求保守递减假设
        ),
        
        "SPE-PRMS": StandardParams(
            name="SPE-PRMS (国际通用)",
            discount_rate=0.10,
            price_basis="90 日均价或合同价",
            confidence_level="P90/P50/P10 全披露",
            probable_allowed=True,
            trial_production_months=6,
            abandonment_disclosure="建议折现",
            report_currency="Local/USD",
            reserve_classification={
                "1P": "Proved", 
                "2P": "Proved + Probable", 
                "3P": "1P + Possible"
            },
            volume_factor=1.0,
            decline_b_max=1.0
        ),
        
        "GB/T 19492": StandardParams(
            name="中国国标 (GB/T 19492)",
            discount_rate=0.10,
            price_basis="合同价或市场价",
            confidence_level="默认 P50",
            probable_allowed=False,  # 控制储量单独列示
            trial_production_months=36,
            abandonment_disclosure="常忽略",
            report_currency="CNY",
            reserve_classification={
                "1P": "探明可采储量", 
                "2P": "探明 + 控制", 
                "3P": "探明 + 控制 + 预测"
            },
            volume_factor=0.85,  # 国标通常略低于 PRMS
            decline_b_max=0.8
        )
    }
    
    def __init__(self):
        self._current_standard: StandardType = "SPE-PRMS"
    
    @property
    def current(self) -> StandardParams:
        """获取当前标准配置"""
        return self._standards[self._current_standard]
    
    @property
    def available_standards(self) -> list[StandardType]:
        """可用标准列表"""
        return list(self._standards.keys())
    
    def set_standard(self, standard: StandardType) -> None:
        """切换标准"""
        if standard not in self._standards:
            raise ValueError(f"不支持的标准：{standard}. 可选：{self.available_standards}")
        self._current_standard = standard
    
    def get_reserve_label(self, level: str) -> str:
        """获取储量分级标签（双语）"""
        labels = {
            "1P": self.current.reserve_classification.get("1P", level),
            "2P": self.current.reserve_classification.get("2P", level),
            "3P": self.current.reserve_classification.get("3P", level),
        }
        return labels.get(level, level)
    
    def adjust_volume(self, raw_volume: float, confidence: str = "P50") -> float:
        """根据标准和置信度调整储量值"""
        base_factor = self.current.volume_factor
        
        # 置信度调整
        conf_factors = {"P90": 0.7, "P50": 1.0, "P10": 1.3}
        conf_factor = conf_factors.get(confidence, 1.0)
        
        return raw_volume * base_factor * conf_factor
    
    def validate_trial_production(self, months: int) -> bool:
        """验证试采期限是否满足当前标准要求"""
        return months >= self.current.trial_production_months

# 单例模式
engine = StandardsEngine()

def get_standard_params() -> StandardParams:
    """便捷函数：获取当前标准参数"""
    return engine.current

def set_standard(standard: StandardType) -> None:
    """便捷函数：切换标准"""
    engine.set_standard(standard)
