"""LLM 模块测试:离线逻辑全跑,真实调用仅在有 key 时执行"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reserve_calc.llm import LLMAnalyzer, LLMResult


def test_no_key_raises():
    """无 key 构造 → analyze 应抛清晰错误"""
    saved = os.environ.pop("DISCOVERY_API_KEY", None)
    try:
        llm = LLMAnalyzer(api_key="")
        try:
            llm.analyze("test")
            raise AssertionError("无 key 应抛 RuntimeError")
        except RuntimeError as e:
            assert "DISCOVERY_API_KEY" in str(e)
    finally:
        if saved:
            os.environ["DISCOVERY_API_KEY"] = saved
    print("✅ 无 key 报错测试通过\n")


def test_context_packing():
    """上下文打包:只取标量,过滤 None"""
    ctx = {"Q_crit": 11857.9, "k_v": 45, "note": "good",
           "empty": None, "nested": {"a": 1}}
    packed = LLMAnalyzer._pack_context(ctx)
    assert "Q_crit: 11857.9" in packed
    assert "note: good" in packed
    assert "empty" not in packed
    assert "nested" not in packed
    assert LLMAnalyzer._pack_context(None) == ""
    print("✅ 上下文打包测试通过\n")


def test_result_structure():
    """LLMResult 结构默认值"""
    r = LLMResult(answer="x")
    assert r.reasoning is None and r.usage == {}
    print("✅ 结果结构测试通过\n")


def test_live_call():
    """真实调用(需 DISCOVERY_API_KEY,无则跳过)"""
    if not os.environ.get("DISCOVERY_API_KEY"):
        print("⏭ 未设置 DISCOVERY_API_KEY,跳过真实调用\n")
        return
    llm = LLMAnalyzer()
    r = llm.analyze("安全配产 8300 m3/d、临界产量 11857 m3/d,安全系数够吗?",
                    context={"Q_crit": "11857.9 m3/d",
                             "Q_safe": "8300.6 m3/d"})
    assert isinstance(r, LLMResult)
    assert len(r.answer) > 50, "回答过短,可能空正文"
    print("=== 真实调用 ===")
    print("model:", r.model, "| usage:", r.usage)
    print("answer 前 200 字:", r.answer[:200])
    print("✅ 真实调用测试通过\n")


if __name__ == "__main__":
    test_no_key_raises()
    test_context_packing()
    test_result_structure()
    test_live_call()
    print("全部完成")
