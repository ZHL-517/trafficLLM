"""Streamlit 前端。"""
import os
import requests
import streamlit as st

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")

st.set_page_config(page_title="智能交通决策助手", page_icon="🚦", layout="wide")
st.title("🚦 智能交通决策助手")
st.caption("Agent + 仿真")

query = st.text_area(
    "请输入交通问题（示例：早高峰南北向拥堵，如何优化？）",
    height=120,
)

if st.button("生成决策建议", type="primary"):
    if not query.strip():
        st.warning("请先输入问题。")
    else:
        with st.spinner("Agent分析中..."):
            resp = requests.post(f"{API_BASE}/query", json={"question": query}, timeout=180)
            resp.raise_for_status()
            result = resp.json()

        st.subheader("建议")
        for item in result.get("suggestion", []):
            st.write(f"- {item}")

        st.subheader("理由")
        for item in result.get("reasons", []):
            st.write(f"- {item}")

        st.subheader("依据")
        for item in result.get("evidence", []):
            st.write(f"- {item}")

st.divider()
st.subheader("快速仿真")
flow = st.number_input("车流量(辆/分钟)", min_value=0.0, value=28.0, step=1.0)
cycle = st.number_input("信号周期(秒)", min_value=1, value=100, step=5)

if st.button("运行仿真"):
    resp = requests.post(
        f"{API_BASE}/simulate",
        json={"flow_per_minute": flow, "signal_cycle_seconds": int(cycle)},
        timeout=60,
    )
    resp.raise_for_status()
    st.json(resp.json())
