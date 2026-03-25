# 智能交通决策助手：推荐目录结构

```text
traffic-decision-assistant/
├── backend/                         # 后端服务（FastAPI + Agent + RAG + 仿真）
│   ├── main.py                      # FastAPI 入口
│   ├── api/                         # API 层（路由、Schema、依赖）
│   │   ├── routes/
│   │   │   ├── health.py            # 健康检查接口
│   │   │   ├── decision.py          # 决策生成接口
│   │   │   └── simulation.py        # 仿真调用接口（可选）
│   │   ├── schemas/
│   │   │   ├── decision.py          # 决策请求/响应模型
│   │   │   └── simulation.py        # 仿真请求/响应模型
│   │   └── deps.py                  # API 依赖注入
│   ├── rag/                         # RAG 模块
│   │   ├── loader.py                # 文档加载器（txt/pdf/csv）
│   │   ├── chunker.py               # 文本切分
│   │   ├── embeddings.py            # 向量化封装（OpenAI/Qwen兼容）
│   │   ├── vector_store.py          # FAISS 索引构建/加载/检索
│   │   └── service.py               # 对上层暴露 RAG 查询服务
│   ├── agent/                       # Agent 模块
│   │   ├── tools/                   # 可调用工具集合
│   │   │   ├── rag_tool.py          # 知识检索工具
│   │   │   └── sim_tool.py          # 仿真工具
│   │   ├── planner.py               # 任务分解与决策策略
│   │   ├── executor.py              # Agent 执行器（LangChain）
│   │   └── prompts.py               # 系统提示词模板
│   ├── simulation/                  # 交通仿真模块
│   │   ├── intersection.py          # 路口模型
│   │   ├── signal_timing.py         # 信号配时逻辑
│   │   ├── evaluator.py             # 指标评估（延误/排队/饱和度）
│   │   └── service.py               # 仿真服务接口
│   ├── services/                    # 业务编排层（连接 API、Agent、RAG、仿真）
│   │   └── decision_service.py
│   └── tests/                       # 后端测试
│       ├── test_api.py
│       ├── test_rag.py
│       ├── test_agent.py
│       └── test_simulation.py
│
├── frontend/                        # Streamlit 前端
│   ├── app.py                       # 页面入口
│   ├── pages/
│   │   ├── 1_decision.py            # 决策页面
│   │   └── 2_simulation.py          # 仿真对比页面（可选）
│   ├── components/
│   │   ├── query_box.py             # 输入组件
│   │   ├── result_panel.py          # 结果展示组件
│   │   └── charts.py                # 指标图表组件
│   └── api_client.py                # 调用 backend API 的客户端封装
│
├── data/                            # 数据目录
│   ├── raw/
│   │   └── traffic_docs/            # 原始交通文档（政策、规范、经验库）
│   ├── processed/
│   │   └── chunks.jsonl             # 切分后的语料
│   ├── vector_store/
│   │   └── faiss_index/             # FAISS 索引文件
│   └── samples/
│       ├── traffic_knowledge.txt    # 示例交通文档
│       └── intersection_cases.csv   # 示例路口工况
│
├── config/                          # 配置中心
│   ├── settings.py                  # 环境变量读取（Pydantic Settings）
│   ├── logging.yaml                 # 日志配置
│   ├── model.yaml                   # 模型与推理参数
│   └── simulation.yaml              # 仿真默认参数
│
├── utils/                           # 通用工具
│   ├── logger.py                    # 日志工具
│   ├── file_io.py                   # 文件读写工具
│   ├── time_utils.py                # 时间处理工具
│   ├── metrics.py                   # 评估指标计算工具
│   └── exceptions.py                # 自定义异常
│
├── scripts/                         # 启动/构建脚本
│   ├── build_index.py               # 离线构建向量索引
│   ├── run_backend.sh               # 启动后端
│   └── run_frontend.sh              # 启动前端
├── .env.example
├── requirements.txt
└── README.md
```

## 模块职责说明

### 1) backend/
- **api/**：对外 HTTP 接口层，负责参数校验、返回格式、错误处理。
- **rag/**：负责知识文档加载、切分、向量化、检索（FAISS）。
- **agent/**：负责决策智能体流程（调用检索与仿真工具，生成最终建议）。
- **simulation/**：负责交通策略快速验证，输出延误、排队、饱和度等指标。
- **services/**：聚合业务流程，降低 API 与底层模块耦合。
- **tests/**：后端单测与集成测试。

### 2) frontend/
- 基于 Streamlit 的交互界面，支持问题输入、决策展示、仿真结果可视化。

### 3) data/
- 管理原始知识、处理后语料、向量索引与示例数据，便于复现与扩展。

### 4) config/
- 集中维护环境变量、模型参数、仿真参数、日志配置。

### 5) utils/
- 放置跨模块复用的通用能力（日志、文件工具、异常、指标函数等）。
