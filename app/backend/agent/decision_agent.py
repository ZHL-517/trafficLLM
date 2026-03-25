"""具备决策能力的交通 Agent：可自动调用知识检索与仿真工具。"""
from __future__ import annotations

import json
from typing import Any, Dict, List

from pydantic import BaseModel, Field
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.tools import StructuredTool, Tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

from app.backend.core.config import get_settings
from app.backend.agent.tools import knowledge_search, traffic_simulation, SimulationToolInput


class DecisionOutput(BaseModel):
    """结构化输出。"""

    suggestion: List[str] = Field(default_factory=list, description="可执行建议")
    reasons: List[str] = Field(default_factory=list, description="建议理由")
    evidence: List[str] = Field(default_factory=list, description="依据（检索/仿真结果）")


def _llm() -> ChatOpenAI:
    settings = get_settings()
    return ChatOpenAI(
        model=settings.model_name,
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
        temperature=0.2,
    )


def get_agent_executor() -> AgentExecutor:
    """创建 LangChain Function Calling Agent。"""
    search_tool = Tool(
        name="knowledge_search",
        func=knowledge_search,
        description="检索交通知识。输入应是问题描述，例如'如何优化某路口拥堵'。",
    )

    sim_tool = StructuredTool.from_function(
        func=traffic_simulation,
        name="traffic_simulation",
        description=(
            "评估信号配时对延误、排队、饱和度的影响。"
            "当问题涉及路口拥堵优化、配时调整时优先调用。"
        ),
        args_schema=SimulationToolInput,
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "你是城市交通决策Agent。你必须先判断问题类型并自动选择工具："
                "1) 交通运行类(拥堵/配时/路口优化)应调用 knowledge_search + traffic_simulation；"
                "2) 交通规划类(公交线路、出行策略)至少调用 knowledge_search；"
                "3) 只有在仿真确有必要时才调用 traffic_simulation。"
                "最后必须仅输出 JSON，格式为"
                '{"suggestion": ["..."], "reasons": ["..."], "evidence": ["..."]}。'
                "evidence中应体现具体检索结论或仿真指标。"
            ),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    agent = create_openai_functions_agent(_llm(), [search_tool, sim_tool], prompt)
    return AgentExecutor(
        agent=agent,
        tools=[search_tool, sim_tool],
        verbose=False,
        handle_parsing_errors=True,
        max_iterations=6,
    )


def _parse_output(raw: str) -> DecisionOutput:
    """解析 Agent 输出为结构化对象。"""
    try:
        data = json.loads(raw)
        return DecisionOutput(**data)
    except Exception:
        return DecisionOutput(
            suggestion=[raw.strip() or "建议补充更多交通数据后再决策"],
            reasons=["模型输出未完全遵循JSON，已进行兜底封装"],
            evidence=["请检查模型指令与工具调用日志"],
        )


def run_decision(user_query: str) -> Dict[str, Any]:
    executor = get_agent_executor()
    result = executor.invoke({"input": user_query})
    parsed = _parse_output(result.get("output", ""))
    return parsed.model_dump()
