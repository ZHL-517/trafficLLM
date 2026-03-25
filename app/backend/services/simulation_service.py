"""Simulation service for /simulate endpoint."""

from app.backend.sim.simple_simulator import simulate_congestion


async def run_simple_simulation(flow_per_minute: float, signal_cycle_seconds: int) -> dict:
    """Keep async signature for future IO/db extension."""
    return simulate_congestion(flow_per_minute=flow_per_minute, signal_cycle_seconds=signal_cycle_seconds)
