"""简化交通仿真模块。

输入:
- flow_per_minute: 每分钟到达车流量
- signal_cycle_seconds: 信号周期（秒）

输出:
- congestion_level: 拥堵程度（低/中/高）

逻辑说明:
1) 假设单车道饱和放行能力约为 30 辆/分钟（经验常数）。
2) 实际有效能力会随周期变化：周期越长，损失时间占比越低，能力略高。
   这里用一个简单系数 capacity_factor = min(max(cycle / 120, 0.8), 1.2)。
3) 计算负载率 load_ratio = flow / effective_capacity。
4) 依据负载率分档:
   - load_ratio < 0.75 -> 低拥堵
   - 0.75 <= load_ratio < 1.00 -> 中拥堵
   - load_ratio >= 1.00 -> 高拥堵
"""
from typing import Dict


def simulate_congestion(flow_per_minute: float, signal_cycle_seconds: int) -> Dict[str, float | str]:
    """根据简单容量模型输出拥堵等级。"""
    if flow_per_minute < 0:
        raise ValueError("flow_per_minute 不能小于 0")
    if signal_cycle_seconds <= 0:
        raise ValueError("signal_cycle_seconds 必须大于 0")

    # 基础通行能力（辆/分钟）
    base_capacity = 30.0

    # 周期修正系数：限制在 [0.8, 1.2]，避免过度放大。
    capacity_factor = min(max(signal_cycle_seconds / 120.0, 0.8), 1.2)
    effective_capacity = base_capacity * capacity_factor

    load_ratio = flow_per_minute / effective_capacity if effective_capacity > 0 else 999.0

    if load_ratio < 0.75:
        congestion_level = "低"
    elif load_ratio < 1.0:
        congestion_level = "中"
    else:
        congestion_level = "高"

    return {
        "flow_per_minute": round(flow_per_minute, 2),
        "signal_cycle_seconds": signal_cycle_seconds,
        "effective_capacity": round(effective_capacity, 2),
        "load_ratio": round(load_ratio, 3),
        "congestion_level": congestion_level,
    }
