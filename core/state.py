"""
AI-NATIVE-TEAM 核心状态定义

LangGraph StateGraph 的状态数据结构，包含：
- 项目元信息
- 各阶段产物
- 流程控制
- 可观测性数据
"""

from typing import TypedDict, NotRequired, Literal
from dataclasses import dataclass, field


class TeamState(TypedDict):
    """AI-NATIVE-TEAM 工作台状态"""
    
    # ============ 项目元信息 ============
    project_name: str                          # 项目名称
    project_path: str                          # 项目路径
    workflow_mode: Literal["full", "selective"]  # 工作流模式
    
    # ============ 各阶段产物 ============
    raw_requirement: str                      # 原始需求描述
    clarified_requirements: list[dict]        # 澄清后的需求列表
    
    # 设计规格
    design_spec_content: str                   # 设计规格书内容
    design_spec_approved: bool                 # 设计是否已批准
    
    # 实施计划
    execution_plan: list[dict]                 # 分步任务列表
    plan_approved: bool                        # 计划是否已批准
    
    # 代码产物
    code_artifacts: dict[str, str]             # {文件名: 内容}
    
    # 代码检视
    review_results: dict                       # {file: issues}
    
    # 测试结果
    test_results: dict                         # {passed, failed, coverage}
    
    # 验证结果
    verification_results: dict                # 验证证据
    
    # 工程文档
    engineering_report_content: str           # 工程报告
    deployment_guide_content: str             # 部署指南
    
    # ============ 流程控制 ============
    current_phase: str                         # 当前阶段
    completed_phases: list[str]               # 已完成阶段
    skipped_phases: list[str]                  # 跳过的阶段
    pending_approval: str | None              # 待审批的关卡
    human_approved: bool                       # 人工是否批准
    auto_approve: bool                         # 是否自动批准
    
    # ============ 可观测性 ============
    decision_log: list[dict]                   # AI 决策日志
    token_usage: dict                          # Token 消耗统计
    phase_timings: dict                        # 各阶段耗时
    
    # ============ 错误处理 ============
    error: str | None                          # 当前错误信息
    retry_count: int                           # 重试次数


@dataclass
class DecisionLogEntry:
    """决策日志条目"""
    phase: str
    action: str
    reasoning: str
    timestamp: str
    artifacts: list[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            "phase": self.phase,
            "action": self.action,
            "reasoning": self.reasoning,
            "timestamp": self.timestamp,
            "artifacts": self.artifacts,
        }


@dataclass
class PhaseTiming:
    """阶段耗时记录"""
    phase: str
    start_time: str
    end_time: str
    duration_seconds: float
    status: Literal["completed", "skipped", "failed"]
    
    def to_dict(self) -> dict:
        return {
            "phase": self.phase,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration_seconds": self.duration_seconds,
            "status": self.status,
        }


# 定义所有阶段
ALL_PHASES = [
    "init",
    "spec",
    "plan",
    "execute",
    "review",
    "test",
    "verify",
    "deploy",
]

# 阶段可跳过性配置
PHASE_SKIP_CONFIG = {
    "init": {"can_skip": True, "can_auto_approve": True},
    "spec": {"can_skip": True, "can_auto_approve": True},
    "plan": {"can_skip": True, "can_auto_approve": True},
    "execute": {"can_skip": False, "can_auto_approve": False},
    "review": {"can_skip": True, "can_auto_approve": True},
    "test": {"can_skip": True, "can_auto_approve": True},
    "verify": {"can_skip": False, "can_auto_approve": True},
    "deploy": {"can_skip": True, "can_auto_approve": True},
}


def create_initial_state(
    project_name: str,
    project_path: str,
    workflow_mode: str = "selective",
    auto_approve: bool = True,
) -> TeamState:
    """创建初始状态"""
    return TeamState(
        # 项目元信息
        project_name=project_name,
        project_path=project_path,
        workflow_mode=workflow_mode,
        
        # 阶段产物（初始为空）
        raw_requirement="",
        clarified_requirements=[],
        design_spec_content="",
        design_spec_approved=False,
        execution_plan=[],
        plan_approved=False,
        code_artifacts={},
        review_results={},
        test_results={},
        verification_results={},
        engineering_report_content="",
        deployment_guide_content="",
        
        # 流程控制
        current_phase="init",
        completed_phases=[],
        skipped_phases=[],
        pending_approval=None,
        human_approved=False,
        auto_approve=auto_approve,
        
        # 可观测性
        decision_log=[],
        token_usage={},
        phase_timings={},
        
        # 错误处理
        error=None,
        retry_count=0,
    )