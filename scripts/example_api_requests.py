"""FastAPI 接口请求示例。

运行前请先启动后端:
uvicorn app.backend.main:app --reload --port 8000
"""
import requests

BASE = "http://127.0.0.1:8000"


def main() -> None:
    print("GET /health")
    print(requests.get(f"{BASE}/health", timeout=10).json())

    print("\nPOST /simulate")
    sim_payload = {"flow_per_minute": 28, "signal_cycle_seconds": 100}
    print(requests.post(f"{BASE}/simulate", json=sim_payload, timeout=10).json())

    print("\nPOST /query")
    query_payload = {"question": "如何优化某路口拥堵？"}
    print(requests.post(f"{BASE}/query", json=query_payload, timeout=60).json())


if __name__ == "__main__":
    main()
