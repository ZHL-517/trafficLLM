"""简单交通仿真：单路口两相位信号配时。"""
from dataclasses import dataclass
from typing import Dict


@dataclass
class SimulationInput:
    demand_ns: int  # 南北方向每小时到达车辆
    demand_ew: int  # 东西方向每小时到达车辆
    cycle_seconds: int = 120
    green_ns: int = 60
    green_ew: int = 50


def run_simulation(inp: SimulationInput) -> Dict[str, float]:
    """使用简化容量模型估算排队与延误。"""
    sat_flow = 1800  # 每车道饱和流率(veh/h)
    effective_cycle = max(inp.cycle_seconds, 60)

    cap_ns = sat_flow * (inp.green_ns / effective_cycle)
    cap_ew = sat_flow * (inp.green_ew / effective_cycle)

    x_ns = inp.demand_ns / max(cap_ns, 1)
    x_ew = inp.demand_ew / max(cap_ew, 1)

    # 简化 Webster 延误近似（演示用途）
    delay_ns = (0.5 * effective_cycle * (1 - inp.green_ns / effective_cycle) ** 2) / max(1 - min(x_ns, 0.95), 0.05)
    delay_ew = (0.5 * effective_cycle * (1 - inp.green_ew / effective_cycle) ** 2) / max(1 - min(x_ew, 0.95), 0.05)

    queue_ns = max(inp.demand_ns - cap_ns, 0) / 3600 * effective_cycle
    queue_ew = max(inp.demand_ew - cap_ew, 0) / 3600 * effective_cycle

    return {
        "capacity_ns": round(cap_ns, 2),
        "capacity_ew": round(cap_ew, 2),
        "saturation_ns": round(x_ns, 3),
        "saturation_ew": round(x_ew, 3),
        "avg_delay_ns": round(delay_ns, 2),
        "avg_delay_ew": round(delay_ew, 2),
        "queue_ns": round(queue_ns, 2),
        "queue_ew": round(queue_ew, 2),
    }
