# AI-NATIVE-TEAM 设计规格书

> 版本：v0.1  
> 日期：2026-04-22  
> 状态：✅ 已确认

---

## 一、项目概述

### 1.1 目标
构建一个**AI 驱动的软件开发工作台**，展示"AI 作为主力工程师，人类作为 Tech Lead"的开发范式。核心价值：强制流程门禁 + 全链路工程文档 + 可观测的 AI 决策过程。

### 1.2 GitHub 展示策略
- **Demo 项目**：用 AI-NATIVE-TEAM 开发它自己的 `init` 模块（meta 循环）
- **技术栈**：Python 3.12+ | LangGraph | Streamlit | PyYAML
- **License**：MIT

---

## 二、系统架构

### 2.1 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                     Web UI (Streamlit)                      │
│                  单页模式 + Tab 切换                         │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    LangGraph StateGraph                       │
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

### 2.2 技术栈

| 组件 | 技术选型 | 说明 |
|-----|---------|------|
| Agent 编排 | LangGraph | 状态机 + 条件路由 |
| Web UI | Streamlit | 单页多 Tab 模式 |
| LLM 调用 | 抽象接口 + YAML 配置 | 支持多后端 |
| 文件操作 | 标准库 + pathlib | 产物存储 |
| 配置管理 | PyYAML | 用户可编辑 |
| 测试 | pytest | 项目自身测试 |

---

## 三、核心数据结构

### 3.1 TeamState

```python
@dataclass
class TeamState(TypedDict):
    # 项目元信息
    project_name: str
    project_path: str
    workflow_mode: str  # "full" | "selective"
    
    # 各阶段产物
    raw_requirement: str
    clarified_requirements: list[dict]
    design_spec_path: str
    execution_plan: list[dict]
    code_artifacts: dict[str, str]
    review_results: dict
    test_results: dict
    verification_results: dict
    engineering_report_path: str
    deployment_guide_path: str
    
    # 流程控制
    current_phase: str
    completed_phases: list[str]
    skipped_phases: list[str]
    pending_approval: str | None
    human_approved: bool
    auto_approve: bool  # 自动批准开关
    
    # 可观测性
    decision_log: list[dict]
    token_usage: dict
    phase_timings: dict
```

### 3.2 Phase 定义

| Phase | Agent | 输出产物 | 可跳过 | 自动批准 |
|-------|-------|---------|--------|---------|
| init | InitAgent | 项目脚手架、README | ✅ | ✅ |
| spec | SpecAgent | specs/YYYY-MM-DD--design.md | ✅ | ✅ |
| plan | PlanAgent | docs/plans/plan-*.md | ✅ | ✅ |
| execute | CodingAgent | src/** | ❌ | ❌ |
| review | ReviewAgent | docs/reports/review.md | ✅ | ✅ |
| test | TestAgent | docs/reports/test.md | ✅ | ✅ |
| verify | VerifyAgent | docs/reports/verify.md | ❌ | ✅ |
| deploy | DeployAgent | docs/guides/deployment.md | ✅ | ✅ |

---

## 四、模块详细设计

### 4.1 init 模块（第一个 Demo）

**目标**：用 AI-NATIVE-TEAM 开发它自己的 init 模块

**输出**：
- `ai_native_team/core/` - 核心代码目录
- `ai_native_team/agents/` - Agent 实现
- `ai_native_team/config.yaml` - 配置文件

**InitAgent 行为**：
1. 创建项目目录结构
2. 生成基础配置文件
3. 创建 Agent 基类框架

### 4.2 LLM 配置

```yaml
# config.yaml 示例
llm:
  provider: "openai"  # openai | deepseek | anthropic
  model: "gpt-4o"
  api_key_env: "OPENAI_API_KEY"  # 从环境变量读取
  base_url: "https://api.openai.com/v1"  # 可选，自定义 endpoint
  
  # 降级配置
  fallback:
    provider: "deepseek"
    model: "deepseek-chat"
    api_key_env: "DEEPSEEK_API_KEY"
```

---

## 五、Web UI 设计

### 5.1 页面布局

```
┌────────────────────────────────────────────────────────────┐
│  AI-NATIVE-TEAM  🚀                        [⚙️ 设置]      │
├────────────────────────────────────────────────────────────┤
│  [📁 新建项目] [📂 加载项目] [⚡ 快速开始]                   │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  Tab: [🏠 Dashboard] [📋 工作流] [💻 Coding] [📊 报告]    │
│                                                            │
│  ┌────────────────────────────────────────────────────┐   │
│  │              当前阶段可视化流程图                    │   │
│  │  init → spec → plan → execute → review → test →    │   │
│  │                       verify → deploy              │   │
│  │                     (高亮当前阶段)                  │   │
│  └────────────────────────────────────────────────────┘   │
│                                                            │
│  ┌────────────────────────────────────────────────────┐   │
│  │              主工作区（Tab 内容）                    │   │
│  │                                                    │   │
│  │  Dashboard: 项目概览、Token统计、决策日志           │   │
│  │  工作流: 阶段控制、人工审批、跳过配置               │   │
│  │  Coding: AI 执行日志、代码预览、调试进度            │   │
│  │  报告: 各阶段产物查看器                            │   │
│  └────────────────────────────────────────────────────┘   │
│                                                            │
│  ┌────────────────────────────────────────────────────┐   │
│  │  控制栏: [▶️ 执行当前阶段] [⏸️ 暂停] [⏭️ 跳过]     │   │
│  └────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────┘
```

---

## 六、实施计划

### Phase 1: 项目骨架 + 状态机
- [ ] 项目目录结构创建
- [ ] `core/state.py` - State 定义
- [ ] `core/graph.py` - LangGraph StateGraph
- [ ] `config.yaml` - LLM 配置模板

### Phase 2: Agent 基础实现
- [ ] `agents/base.py` - Agent 基类
- [ ] `agents/init_agent.py` - InitAgent 实现
- [ ] `agents/spec_agent.py` - SpecAgent 实现
- [ ] `agents/plan_agent.py` - PlanAgent 实现
- [ ] 其他 Agent 框架

### Phase 3: Web UI
- [ ] `app/main.py` - Streamlit 入口
- [ ] Tab 页面组件
- [ ] 流程可视化
- [ ] 控制按钮

### Phase 4: 串联 + Demo
- [ ] 端到端串联
- [ ] 用 AI-NATIVE-TEAM 开发 init 模块
- [ ] GitHub 文档完善

---

## 七、验收标准

1. ✅ 单页 Web UI 可正常运行
2. ✅ LangGraph 状态机完整流转
3. ✅ LLM 可通过配置文件切换
4. ✅ 人工审批关卡可配置为自动批准
5. ✅ Demo 项目（init 模块）可正常运行
6. ✅ GitHub README 清晰展示项目价值

---

*设计确认日期：2026-04-22*