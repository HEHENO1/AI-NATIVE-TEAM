"""会话状态管理 + 阶段辅助函数"""

import streamlit as st
from datetime import datetime
from core.state import ALL_PHASES, TeamState


# ============================================================
# 会话状态初始化
# ============================================================

SESSION_DEFAULTS = {
    "project_name": "my-project",
    "project_path": "./output/my-project",
    "workflow_mode": "selective",
    "auto_approve": False,
    "requirements": "",
    "current_state": None,
    "execution_log": [],
    "current_phase_idx": 0,
    "is_running": False,        # 流程条显示"运行中"状态
    "is_complete": False,
    "waiting_for_confirm": False,
    "current_ai_reasoning": "",
    "current_ai_question": "",
    "user_messages": [],
    "_trigger_phase": None,  # 触发标志位：按钮设置 → 下方消费后 pop
}


def init_session_state():
    """初始化 session_state 默认值（只写入不存在的 key）"""
    for key, value in SESSION_DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_session():
    """重置会话到初始状态（新建项目 / 重置按钮共用）"""
    reset_keys = [
        "current_state", "execution_log", "current_phase_idx",
        "is_complete", "waiting_for_confirm",
        "current_ai_reasoning", "current_ai_question", "user_messages",
    ]
    for key in reset_keys:
        default = SESSION_DEFAULTS.get(key)
        st.session_state[key] = type(default)() if callable(type(default)) else default
    # 特殊处理：list 类型需要新实例
    st.session_state.execution_log = []
    st.session_state.user_messages = []


# ============================================================
# 阶段辅助函数
# ============================================================

PHASE_NAMES = {
    "init": "INIT", "spec": "SPEC", "plan": "PLAN",
    "execute": "CODE", "review": "REVIEW", "test": "TEST",
    "verify": "VERIFY", "deploy": "DEPLOY",
}

PHASE_EMOJIS = {
    "init": "🚀", "spec": "📋", "plan": "📝",
    "execute": "⚡", "review": "🔍", "test": "🧪",
    "verify": "✅", "deploy": "📦",
}

PHASE_COLORS = {
    "init": "#3b82f6", "spec": "#8b5cf6", "plan": "#06b6d4",
    "execute": "#10b981", "review": "#f59e0b", "test": "#f97316",
    "verify": "#a855f7", "deploy": "#ef4444",
}

PHASE_ARTIFACTS = {
    "init": ("🚀 项目结构", "创建的目录结构"),
    "spec": ("📋 设计规格书", "需求澄清 + 技术方案"),
    "plan": ("📝 实施计划", f"任务列表 + 预计耗时"),
    "execute": ("💻 代码文件", "生成的源代码文件"),
    "review": ("🔍 代码检视报告", "问题列表 + 改进建议"),
    "test": ("🧪 测试报告", "通过/失败统计 + 覆盖率"),
    "verify": ("✅ 验证报告", "功能验证 + 质量评估"),
    "deploy": ("📦 部署信息", "部署命令 + 配置说明"),
}

ARTIFACT_KEY_MAP = {
    "init": "init_artifacts", "spec": "spec_artifacts", "plan": "plan_artifacts",
    "execute": "code_artifacts_info", "review": "review_artifacts",
    "test": "test_artifacts", "verify": "verify_artifacts", "deploy": "deploy_artifacts",
}


def get_phase_status(phase: str, state: TeamState) -> str:
    """获取阶段状态: pending / completed / active / waiting / skipped"""
    if state is None:
        return "pending"
    if phase in state.get("skipped_phases", []):
        return "skipped"
    if phase in state.get("completed_phases", []):
        return "completed"
    if phase == state.get("current_phase", ""):
        return "waiting" if st.session_state.waiting_for_confirm else "active"
    return "pending"


def format_phase_name(phase: str) -> str:
    """格式化阶段显示名称"""
    return PHASE_NAMES.get(phase, phase.upper())


def get_phase_emoji(phase: str) -> str:
    """获取阶段 emoji"""
    return PHASE_EMOJIS.get(phase, "📄")


def get_phase_color(phase: str) -> str:
    """获取阶段主题色"""
    return PHASE_COLORS.get(phase, "#64748b")


def add_log(message: str, action: str = "", reasoning: str = ""):
    """追加一条执行日志"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    entry = {
        "timestamp": timestamp,
        "message": message,
        "action": action,
        "reasoning": reasoning,
    }
    st.session_state.execution_log.append(entry)


def ensure_current_state():
    """确保 current_state 已初始化（快速开始 / 单步执行 共用逻辑）"""
    if not st.session_state.current_state:
        from core.state import create_initial_state as _create_initial_state
        st.session_state.current_state = _create_initial_state(
            project_name=st.session_state.project_name,
            project_path=st.session_state.project_path,
            workflow_mode=st.session_state.workflow_mode,
            auto_approve=st.session_state.auto_approve,
        )
        st.session_state.current_state["raw_requirement"] = st.session_state.requirements
        add_log(f"✅ 项目初始化: {st.session_state.project_name}", "system", "状态初始化")
