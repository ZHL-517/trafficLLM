"""Agent 示例运行：展示复杂问题的自动工具调用与结构化输出。"""
from pathlib import Path
import sys
import json

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.backend.agent.decision_agent import run_decision


if __name__ == "__main__":
    queries = [
        "如何优化某路口拥堵？请给出可执行方案。",
        "是否应该增加公交线路？请给出建议与依据。",
    ]

    for q in queries:
        print(f"\n=== 问题: {q} ===")
        output = run_decision(q)
        print(json.dumps(output, ensure_ascii=False, indent=2))
