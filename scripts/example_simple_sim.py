"""简化仿真示例输入输出。"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.backend.sim.simple_simulator import simulate_congestion


if __name__ == "__main__":
    examples = [
        {"flow_per_minute": 12, "signal_cycle_seconds": 90},
        {"flow_per_minute": 22, "signal_cycle_seconds": 120},
        {"flow_per_minute": 35, "signal_cycle_seconds": 100},
    ]

    for item in examples:
        result = simulate_congestion(**item)
        print(f"输入: {item}")
        print(f"输出: {result}\n")
