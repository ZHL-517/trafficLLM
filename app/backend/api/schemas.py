"""API schemas: request / response models."""
from typing import Any, Dict, List
from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=1, description="用户问题")


class QueryResponse(BaseModel):
    suggestion: List[str] = Field(default_factory=list)
    reasons: List[str] = Field(default_factory=list)
    evidence: List[str] = Field(default_factory=list)


class SimulateRequest(BaseModel):
    flow_per_minute: float = Field(..., ge=0, description="每分钟车流量")
    signal_cycle_seconds: int = Field(..., gt=0, description="信号周期秒")


class SimulateResponse(BaseModel):
    flow_per_minute: float
    signal_cycle_seconds: int
    effective_capacity: float
    load_ratio: float
    congestion_level: str


class HealthResponse(BaseModel):
    status: str
    service: str


class ErrorResponse(BaseModel):
    detail: str
    extra: Dict[str, Any] | None = None
