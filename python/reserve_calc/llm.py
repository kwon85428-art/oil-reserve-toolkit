"""LLM 分析通道:上海 AI Lab Intern-Discovery(OpenAI 兼容端点)

职责分层:数值计算交给本包其他模块,LLM 只做解读层——
口径差异解读、敏感性汇总、报告草稿。key 走环境变量,绝不写入代码。

用法:
    from reserve_calc.llm import LLMAnalyzer

    llm = LLMAnalyzer()                      # key 读 DISCOVERY_API_KEY
    r = llm.analyze("k_v 降到 20 mD 安全配产如何变化?",
                    context={"Q_crit": "11857.9 m3/d", "k_v": "45 mD"})
    print(r.answer)                          # 最终回答
    print(r.reasoning)                       # 思维链(推理模型)
"""
import os
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

DEFAULT_BASE_URL = "https://discovery-api.intern-ai.org.cn/v1"
DEFAULT_MODEL = "Sage-S2.1-Flash"


@dataclass
class LLMResult:
    """LLM 分析结果"""
    answer: str
    reasoning: Optional[str] = None
    model: str = ""
    usage: Dict[str, Any] = field(default_factory=dict)


class LLMAnalyzer:
    """Intern-Discovery 分析器(同步客户端)

    推理模型两个已实测的坑,本类已内置处理:
    1. max_tokens 预算会被思维链吃光 → 默认 6000,空正文自动加倍重试一次
    2. 响应含 reasoning_content(思维链)与 content 两个字段,分别解析
    """

    def __init__(self, base_url: Optional[str] = None,
                 api_key: Optional[str] = None, model: Optional[str] = None,
                 timeout: float = 180.0):
        self.base_url = (base_url or os.environ.get("DISCOVERY_BASE_URL")
                         or DEFAULT_BASE_URL).rstrip("/")
        self.api_key = api_key or os.environ.get("DISCOVERY_API_KEY") or ""
        self.model = model or os.environ.get("LLM_MODEL") or DEFAULT_MODEL
        self.timeout = timeout

    def _check_key(self) -> None:
        if not self.api_key:
            raise RuntimeError(
                "缺少 API key:设置环境变量 DISCOVERY_API_KEY,"
                "或构造时传入 api_key=...")

    @staticmethod
    def _pack_context(context: Optional[Dict[str, Any]]) -> str:
        """上下文打包为文本;只取标量字段,过滤 None"""
        if not context:
            return ""
        lines = [f"- {k}: {v}" for k, v in context.items()
                 if v is not None and isinstance(v, (str, int, float))]
        return ("计算结果上下文:\n" + "\n".join(lines) + "\n\n") if lines else ""

    def _call(self, question: str, context: Optional[Dict[str, Any]],
              model: str, max_tokens: int) -> Dict[str, Any]:
        """单次上游调用;空正文自动加倍预算重试一次"""
        import httpx

        user_msg = self._pack_context(context) + f"问题:{question}"
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content":
                 "你是油气田开发工程师的 AI 助手。基于给定的油藏参数和计算结果,"
                 "用专业、简洁的中文回答问题,涉及公式时给出表达式。"},
                {"role": "user", "content": user_msg},
            ],
            "max_tokens": max_tokens,
        }
        headers = {"Authorization": f"Bearer {self.api_key}",
                   "Content-Type": "application/json"}

        budget = max_tokens
        for _ in range(2):
            resp = httpx.post(f"{self.base_url}/chat/completions",
                              json={**payload, "max_tokens": budget},
                              headers=headers, timeout=self.timeout)
            if resp.status_code != 200:
                raise RuntimeError(
                    f"上游返回 {resp.status_code}: {resp.text[:200]}")
            data = resp.json()
            msg = (data.get("choices") or [{}])[0].get("message") or {}
            if (msg.get("content") or "").strip() or \
               (data.get("choices") or [{}])[0].get("finish_reason") == "stop":
                return data
            budget *= 2  # 推理吃光预算 → 加倍再来
        raise RuntimeError("模型连续两次返回空内容(预算可能仍不足)")

    def analyze(self, question: str,
                context: Optional[Dict[str, Any]] = None,
                model: Optional[str] = None,
                max_tokens: int = 6000) -> LLMResult:
        """单条分析

        Args:
            question: 分析问题
            context: 计算结果键值对(标量),自动打包进 prompt
            model: 覆盖默认模型
            max_tokens: 推理预算(思维链也计入),空正文自动加倍重试
        """
        self._check_key()
        data = self._call(question, context, model or self.model, max_tokens)
        msg = (data.get("choices") or [{}])[0].get("message") or {}
        return LLMResult(
            answer=(msg.get("content") or "").strip(),
            reasoning=msg.get("reasoning_content") or None,
            model=data.get("model") or (model or self.model),
            usage=data.get("usage") or {},
        )

    def batch_analyze(self, jobs: List[Dict[str, Any]],
                      fail_fast: bool = True) -> List[Optional[LLMResult]]:
        """批量分析(顺序执行)

        Args:
            jobs: [{"question": ..., "context": ...}, ...]
            fail_fast: True 遇错即抛;False 记 None 继续

        Returns:
            与 jobs 等长的结果列表,失败位为 None
        """
        results: List[Optional[LLMResult]] = []
        for i, job in enumerate(jobs):
            try:
                results.append(
                    self.analyze(job["question"], job.get("context"),
                                 job.get("model"), job.get("max_tokens", 6000)))
            except Exception:
                if fail_fast:
                    raise
                results.append(None)
            if i < len(jobs) - 1:
                time.sleep(0.5)  # 轻限速,避免打满上游
        return results

    def sensitivity_summary(self, sensitivity: Dict[str, List[float]],
                            base_case: Optional[Dict[str, Any]] = None) -> LLMResult:
        """敏感性分析结果 → 不确定性主导因素汇总

        Args:
            sensitivity: {参数名: [低值, 高值]} 或 {参数名: 敏感性指标}
            base_case: 基准工况计算结果(可选)
        """
        lines = [f"- {k}: {v}" for k, v in sensitivity.items()]
        ctx = {"敏感性分析结果": "; ".join(lines)}
        if base_case:
            ctx.update(base_case)
        return self.analyze(
            "基于以上参数敏感性结果,判断哪些参数主导不确定性,"
            "给出下一轮数据获取(如试井、取心)的优先级建议。", context=ctx)
