# 智能交通决策助手（RAG + Agent + 仿真）

这是一个**可直接运行**的从0到1示例项目，用于构建“智能交通决策助手”系统，而不是纯问答机器人。

核心能力：
- **RAG**：基于 FAISS 的交通知识检索
- **Agent**：可调用检索工具 + 仿真工具，执行决策流程
- **交通仿真模块**：对配时方案做快速验证
- **后端 + 前端**：FastAPI API + Streamlit 界面

---

## 1. 项目结构

```text
trafficLLM/
├── app/
│   ├── backend/
│   │   ├── api/
│   │   │   ├── routes.py              # API 路由
│   │   │   └── schemas.py             # 请求/响应模型
│   │   ├── agent/
│   │   │   ├── decision_agent.py      # Agent 组装与执行
│   │   │   └── tools.py               # 工具：检索 + 仿真
│   │   ├── core/
│   │   │   └── config.py              # 配置与环境变量
│   │   ├── data/
│   │   │   └── traffic_knowledge.txt  # 示例知识库数据
│   │   ├── rag/
│   │   │   └── indexer.py             # FAISS 向量索引构建/加载
│   │   ├── sim/
│   │   │   └── traffic_simulator.py   # 简化交通仿真
│   │   └── main.py                    # FastAPI 入口
│   └── frontend/
│       └── streamlit_app.py           # Streamlit 前端
├── .env.example
├── requirements.txt
└── README.md
```

---

## 2. 环境准备

> 推荐 Python 3.10+

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

复制环境变量：

```bash
cp .env.example .env
```

编辑 `.env`，至少填写：
- `OPENAI_API_KEY`
- 若使用 Qwen 的 OpenAI 兼容接口，修改：
  - `OPENAI_BASE_URL`
  - `MODEL_NAME`

---

## 3. 启动后端 API

```bash
uvicorn app.backend.main:app --reload --port 8000
```

可用接口：
- `GET /api/health`：健康检查
- `POST /api/init`：初始化向量库（首次建议手动调用）
- `POST /api/decision`：发送交通问题，返回决策建议

### `POST /api/decision` 示例

请求：

```json
{
  "query": "早高峰南北向拥堵，如何调整信号周期与绿灯配时？请给出仿真验证结论"
}
```

---

## 4. 启动前端

另开一个终端：

```bash
streamlit run app/frontend/streamlit_app.py
```

打开浏览器后：
1. 点击“初始化向量库”
2. 输入交通问题
3. 点击“生成决策建议”

---

## 5. 系统工作流（一步一步）

1. 用户在前端输入交通问题。  
2. 前端调用 FastAPI 的 `/api/decision`。  
3. 后端 Agent 接收问题，先调用 `traffic_knowledge_search` 工具做知识检索（RAG）。  
4. Agent 再调用 `traffic_simulation` 对候选配时方案做仿真。  
5. Agent 汇总输出：问题诊断、方案建议、仿真解读、下一步动作。  

---

## 6. 仿真模块说明（简化版）

- 使用单路口两相位简化模型。
- 输入：南北/东西到达流量、周期、各相位绿灯时长。
- 输出：
  - 各方向通行能力
  - 饱和度
  - 平均延误（简化近似）
  - 排队长度

> 该模块用于“快速验证思路”，不是微观交通仿真替代品。

---

## 7. 常见问题

### Q1：为什么调用失败？
- 检查 `.env` 是否配置了可用模型接口。
- 检查后端是否在 `8000` 端口运行。

### Q2：可以接入真实路口数据吗？
可以。你可扩展：
- 增加数据库采集模块（流量/排队检测）
- 将 `traffic_simulator.py` 替换为更真实的模型或外部仿真引擎
- 增加多路口协调控制策略

---

## 8. 最小验证清单

1. `POST /api/health` 返回 `{"status":"ok"}`。  
2. `POST /api/init` 可成功创建 FAISS 索引目录。  
3. 前端可展示 Agent 输出。  
4. 输出内容包含“诊断 + 方案 + 仿真结果 + 下一步”。

至此，一个可跑通的“智能交通决策助手”最小系统就完成了。


## 附录：推荐目录结构

详见 `PROJECT_STRUCTURE.md`，包含完整目录树与模块职责说明。

## 9. 交通知识 RAG 模块（可独立运行）

### 功能
- 从 `/data` 目录加载 `txt/pdf` 文档
- 文本切分（chunk）
- 生成 embedding（优先 OpenAI 兼容，未配置 key 时自动回退本地 embedding）
- 写入 FAISS
- Top-K 检索
- 预留并实现了简易 `rerank` 接口（关键词重叠）

### 文档入库脚本

```bash
python scripts/ingest_traffic_knowledge.py
```

### 检索示例

```bash
python scripts/example_retrieval.py
```

对应核心实现见：
- `app/backend/rag/traffic_rag.py`
- `scripts/ingest_traffic_knowledge.py`
- `scripts/example_retrieval.py`

## 10. 决策Agent（自动工具调用）

已实现具备决策能力的 Agent：
- 自动判断是否调用 `knowledge_search`
- 在拥堵/配时问题中可进一步调用 `traffic_simulation`
- 输出结构化结果：`suggestion + reasons + evidence`

示例运行：

```bash
python scripts/example_agent_run.py
```

## 11. 简化交通仿真模块

已提供简化仿真函数：`simulate_congestion(flow_per_minute, signal_cycle_seconds)`。

- 输入：车流量（每分钟）、信号灯周期（秒）
- 输出：拥堵程度（低/中/高）及中间指标（能力、负载率）
- 逻辑：基于“车流/有效能力”负载率分档

示例运行：

```bash
python scripts/example_simple_sim.py
```

## 12. FastAPI 后端接口（异步 + Router 分离）

当前核心接口：
- `GET /health`：健康检查
- `POST /query`：输入用户问题，返回 Agent 结构化回答
- `POST /simulate`：输入仿真参数，返回拥堵评估结果

### 示例请求

```bash
curl -X GET 'http://127.0.0.1:8000/health'
```

```bash
curl -X POST 'http://127.0.0.1:8000/query' \
  -H 'Content-Type: application/json' \
  -d '{"question":"如何优化某路口拥堵？"}'
```

```bash
curl -X POST 'http://127.0.0.1:8000/simulate' \
  -H 'Content-Type: application/json' \
  -d '{"flow_per_minute": 28, "signal_cycle_seconds": 100}'
```

也可以运行 Python 请求示例：

```bash
python scripts/example_api_requests.py
```
