"""Agent 工具定义：RAG 检索 + 交通仿真。"""
from typing import Dict
from pydantic import BaseModel, Field

from app.backend.rag.traffic_rag import retrieve_top_k
from app.backend.sim.traffic_simulator import SimulationInput, run_simulation


class SimulationToolInput(BaseModel):
    """仿真工具输入。"""

    demand_ns: int = Field(1200, ge=0, description="南北方向小时交通量")
    demand_ew: int = Field(800, ge=0, description="东西方向小时交通量")
    cycle_seconds: int = Field(120, ge=60, le=200, description="信号周期")
    green_ns: int = Field(65, ge=10, le=180, description="南北绿灯时长")
    green_ew: int = Field(45, ge=10, le=180, description="东西绿灯时长")


def knowledge_search(query: str, k: int = 4) -> str:
    """工具1：调用 RAG 进行知识检索。"""
    results = retrieve_top_k(query=query, k=k, use_rerank=True)
    if not results:
        return "未检索到有效交通知识。"

    blocks = []
    for i, r in enumerate(results, start=1):
        blocks.append(f"[{i}] 来源: {r.source}\n内容: {r.content}")
    return "\n\n".join(blocks)


def traffic_simulation(data: SimulationToolInput) -> Dict[str, float]:
    """工具2：调用仿真模块评估方案。"""
    sim_input = SimulationInput(**data.model_dump())
    return run_simulation(sim_input)
