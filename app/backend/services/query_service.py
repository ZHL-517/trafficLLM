"""Query service: orchestrates agent invocation."""
from starlette.concurrency import run_in_threadpool

from app.backend.agent.decision_agent import run_decision


async def query_agent(question: str) -> dict:
    """Async wrapper for sync agent execution."""
    return await run_in_threadpool(run_decision, question)
