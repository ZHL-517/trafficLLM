"""检索示例：Top-K + rerank。"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.backend.rag.traffic_rag import retrieve_top_k


if __name__ == "__main__":
    query = "早高峰主干道拥堵，是否应该增加南北向绿灯？"
    results = retrieve_top_k(query=query, k=3, use_rerank=True)

    print(f"查询: {query}\n")
    for i, item in enumerate(results, start=1):
        print(f"[{i}] score={item.score} source={item.source}")
        print(item.content)
        print("-" * 80)
