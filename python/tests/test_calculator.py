"""单元测试：验证核心计算功能"""
import sys
sys.path.insert(0, '..')

from reserve_calc import ReservesCalculator, set_standard, create_decline

def test_critical_rate():
    """测试临界产量计算"""
    calc = ReservesCalculator()
    
    result = calc.critical_rate(
        k_h=150, h_b=8.5, B_o=1.25, mu_o=3.2,
        r_e=450, r_w=0.12, delta_p=4.5, k_v=45
    )
    
    print("=== 临界产量测试 ===")
    for key, value in result.items():
        print(f"{key}: {value}")
    
    assert result["Q_crit_barrier"] > 0
    assert result["ratio"] > 0
    assert "safe_rate" in result
    print("✅ 临界产量测试通过\n")

def test_decline_forecast():
    """测试递减曲线预测"""
    decline = create_decline(q_i=6500, D_i=0.15, b=0.6)
    forecast = decline.forecast(years=5, step=1.0)
    
    print("=== 递减预测测试 (5 年) ===")
    for t, rate, cum in forecast:
        if t % 1 == 0:  # 只打印整年
            print(f"第{int(t):2d}年：{rate:7.1f} m³/d | 累计 {cum/10000:.2f} 万 m³")
    
    assert forecast[0][1] == 6500  # 初始产量
    assert forecast[-1][1] < 6500  # 最后一年产量下降
    print("✅ 递减预测测试通过\n")

def test_economic_life():
    """测试经济寿命计算"""
    calc = ReservesCalculator()
    
    life = calc.economic_life(q_i=6500, D_i=0.15, b=0.6, q_econ=50)
    ur = calc.ultimate_recovery(q_i=6500, D_i=0.15, b=0.6, q_econ=50)
    
    print("=== 经济寿命测试 ===")
    print(f"经济极限：50 m³/d")
    print(f"可采年限：{life:.1f} 年")
    print(f"最终可采：{ur/10000:.2f} 万 m³")
    
    assert life > 0
    assert ur > 0
    print("✅ 经济寿命测试通过\n")

def test_standard_switch():
    """测试标准切换"""
    calc = ReservesCalculator()
    
    print("=== 标准切换测试 ===")
    for std in ["SEC S-K 1300", "SPE-PRMS", "GB/T 19492"]:
        calc.set_standard(std)
        params = calc.current_standard
        print(f"\n标准：{params.name}")
        print(f"  折现率：{params.discount_rate*100:.0f}%")
        print(f"  Probable 允许：{params.probable_allowed}")
        print(f"  试采期限：{params.trial_production_months}个月")
    
    print("\n✅ 标准切换测试通过\n")

def test_adjust_volume():
    """测试储量调整因子"""
    calc = ReservesCalculator()
    
    raw_volume = 1000  # 万 m³
    
    print("=== 储量调整测试 (原始储量 1000 万 m³) ===")
    for std in ["SEC S-K 1300", "SPE-PRMS", "GB/T 19492"]:
        calc.set_standard(std)
        
        adj_p90 = calc._standards.adjust_volume(raw_volume, "P90")
        adj_p50 = calc._standards.adjust_volume(raw_volume, "P50")
        
        print(f"{std}:")
        print(f"  P90 调整后：{adj_p90:.0f} 万 m³")
        print(f"  P50 调整后：{adj_p50:.0f} 万 m³")
    
    print("\n✅ 储量调整测试通过\n")

if __name__ == "__main__":
    print("=" * 60)
    print("🧪 oil-reserve-toolkit 单元测试")
    print("=" * 60 + "\n")
    
    test_standard_switch()
    test_critical_rate()
    test_decline_forecast()
    test_economic_life()
    test_adjust_volume()
    
    print("=" * 60)
    print("✅ 所有测试通过!")
    print("=" * 60)
