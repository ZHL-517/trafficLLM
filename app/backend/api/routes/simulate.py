"""Simulation route."""
from fastapi import APIRouter, HTTPException

from app.backend.api.schemas import SimulateRequest, SimulateResponse
from app.backend.services.simulation_service import run_simple_simulation

router = APIRouter(tags=["simulation"])


@router.post("/simulate", response_model=SimulateResponse)
async def simulate(req: SimulateRequest) -> SimulateResponse:
    try:
        result = await run_simple_simulation(req.flow_per_minute, req.signal_cycle_seconds)
        return SimulateResponse(**result)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"simulate failed: {exc}") from exc
