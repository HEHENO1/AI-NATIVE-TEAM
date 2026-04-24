# AI-NATIVE-TEAM

> 🤖 **AI 作为主力工程师，人类作为 Tech Lead**

一个规范性的 AI 开发工作台，通过 LangGraph 实现完整的软件开发流程控制。

---

## 🎯 项目理念

传统的软件开发流程中，AI 只是辅助工具。而 **AI-NATIVE-TEAM** 颠覆这一范式：

- **AI 是主力工程师**：负责需求分析、方案设计、代码开发、测试验证全流程
- **人类是 Tech Lead**：负责人工审批、质量把关、方向把控
- **强制流程门禁**：每一阶段必须有产物，产物经确认才能进入下一阶段

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔄 **完整工作流** | init → spec → plan → execute → review → test → verify → deploy |
| ⏭️ **可跳过配置** | 允许用户选择跳过部分阶段，适应不同场景 |
| 🚪 **人工审批关卡** | 每个关键节点支持人工审批，可配置自动批准 |
| 📊 **可观测性** | 完整记录 AI 决策日志、Token 消耗、阶段耗时 |
| 📝 **全链路文档** | 自动生成设计规格、实施计划、测试报告、工程总结 |
| 🎨 **Web UI 工作台** | Streamlit 单页应用，实时可视化工作流状态 |

---

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                     Web UI (Streamlit)                       │
│                  单页模式 + Tab 切换                         │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    LangGraph StateGraph                      │
│                                                             │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐        │
│  │   init  │─▶│  spec   │─▶│  plan   │─▶│ execute │        │
│  └─────────┘  └────┬────┘  └────┬────┘  └────┬────┘        │
│                    │            │            │             │
│  ┌─────────┐  ┌────▼────┐  ┌────▼────┐  ┌────▼────┐        │
│  │  deploy │◀─│ verify  │◀─│ review  │◀─│  test   │        │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘        │
│                                                             │
│                    HumanGate (可配置跳过)                    │
└─────────────────────────────────────────────────────────────┘
```

---

## 📂 项目结构

```
AI-NATIVE-TEAM/
├── core/                    # 核心模块
│   ├── state.py            # 状态定义
│   └── llm_config.py       # LLM 配置
├── agents/                 # Agent 实现
│   ├── base.py             # Agent 基类（含 log_decision）
│   ├── init_agent.py       # INIT 阶段
│   ├── spec_agent.py       # SPEC 阶段
│   ├── plan_agent.py       # PLAN 阶段
│   ├── coding_agent.py     # EXECUTE 阶段
│   ├── review_agent.py     # REVIEW 阶段
│   ├── test_agent.py       # TEST 阶段
│   ├── verify_agent.py     # VERIFY 阶段
│   └── deploy_agent.py     # DEPLOY 阶段
├── tools/                  # 工具函数
│   ├── file_ops.py         # 文件操作
│   └── git_ops.py          # Git 操作
├── app/                    # Web 应用（Streamlit）
│   ├── main.py             # 入口（~66行）
│   ├── styles.py           # 全局 CSS 样式
│   ├── session.py          # 会话状态 + 阶段辅助
│   ├── streaming.py        # 后台线程 + 流式引擎
│   ├── ui_header.py       # Header + 需求输入
│   ├── ui_config.py       # 配置区 + 操作按钮
│   ├── ui_pipeline.py     # 进度条 + 阶段标签
│   ├── ui_panels.py      # 左右主内容面板
│   └── ui_footer.py       # 底部状态栏
├── docs/                   # 设计文档
├── tests/                 # 测试
├── config.yaml            # 配置文件
├── pyproject.toml        # 项目配置
├── .env.example          # 环境变量示例
├── .gitignore            # Git 忽略配置
└── README.md
```

---

## 🚀 快速开始

### 环境要求

- Python 3.12+
- OpenAI API Key（或其他支持的 LLM）

### 安装

```bash
# 克隆项目
git clone https://github.com/yourname/ai-native-team.git
cd ai-native-team

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# 安装依赖
pip install -e .

# 配置 API Key（复制示例文件后填入）
cp .env.example .env
# 编辑 .env 填入真实 API Key

# 运行（Windows）
start.bat
# 或（通用）
streamlit run app/main.py
```

### 配置 LLM

编辑 `config.yaml`:

```yaml
llm:
  provider: "openai"        # openai | deepseek | anthropic
  model: "gpt-4o"
  api_key_env: "OPENAI_API_KEY"
  
  # 降级配置
  fallback:
    enabled: true
    provider: "deepseek"
    model: "deepseek-chat"
    api_key_env: "DEEPSEEK_API_KEY"
```

---

## 🔧 工作流阶段

| 阶段 | Agent | 可跳过 | 可自动批准 | 产出 |
|------|-------|--------|-----------|------|
| **init** | InitAgent | ✅ | ✅ | 项目脚手架、README |
| **spec** | SpecAgent | ✅ | ✅ | 设计规格书 |
| **plan** | PlanAgent | ✅ | ✅ | 实施计划 |
| **execute** | CodingAgent | ❌ | ❌ | 源代码 |
| **review** | ReviewAgent | ✅ | ✅ | 检视报告 |
| **test** | TestAgent | ✅ | ✅ | 测试报告 |
| **verify** | VerifyAgent | ❌ | ✅ | 验证报告 |
| **deploy** | DeployAgent | ✅ | ✅ | 部署指南 |

---

## 🎬 Demo: 用 AI-NATIVE-TEAM 开发它自己

这是项目自举的 meta 循环：使用 AI-NATIVE-TEAM 开发 AI-NATIVE-TEAM 的 init 模块。

```
1. 输入需求："创建一个 Python 项目初始化工具"
2. AI 分析需求，生成设计规格
3. 生成实施计划
4. 执行代码开发
5. 自动测试 + 验证
6. 生成部署指南
```

---

## 📊 可观测性

- **决策日志**：记录每个 Agent 的决策过程和依据
- **Token 消耗**：统计各阶段 LLM 调用成本
- **阶段耗时**：追踪每个阶段的执行时间
- **完整审计**：所有产物可追溯、可复现

---

## 🛠️ 开发指南

### 添加新的 Agent

```python
from agents.base import BaseAgent
from core.state import TeamState

class MyAgent(BaseAgent):
    def __init__(self, config_path: str = "config.yaml"):
        super().__init__("MyAgent", config_path)
    
    def execute(self, state: TeamState) -> TeamState:
        # 实现 Agent 逻辑
        self.log_decision(state, "action", "reasoning")
        state["completed_phases"].append(state["current_phase"])
        return state
```

### 注册到工作流

在 `core/graph.py` 中添加新节点即可。

---

## 📝 License

MIT License - 详见 [LICENSE](LICENSE)

---

## 🙏 致谢

- [LangGraph](https://github.com/langchain-ai/langgraph) - Agent 编排框架
- [Streamlit](https://streamlit.io/) - Web UI 框架
- [obra/superpowers](https://github.com/obra/superpowers) - 开发工作流哲学启发

---

*Built with ❤️ by AI-NATIVE-TEAM*