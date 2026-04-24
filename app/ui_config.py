"""UI 组件: 配置区域 + 操作按钮栏"""

import streamlit as st
from core.state import ALL_PHASES
from session import (
    reset_session, ensure_current_state,
    format_phase_name, add_log,
)


def render_config():
    """渲染项目配置区（名称/路径/模式/自动批准），返回配置元组"""
    col_config1, col_config2, col_config3, col_config4 = st.columns([2, 2, 1, 1])

    with col_config1:
        project_name = st.text_input(
            "项目名称",
            value=st.session_state.project_name,
            placeholder="my-awesome-project",
        )

    with col_config2:
        project_path = st.text_input(
            "项目路径",
            value=st.session_state.project_path,
            placeholder="./output/my-project",
        )

    with col_config3:
        workflow_mode = st.selectbox(
            "工作流",
            options=["selective", "full"],
            index=0 if st.session_state.workflow_mode == "selective" else 1,
            format_func=lambda x: "可跳过" if x == "selective" else "完整流程",
        )

    with col_config4:
        auto_approve = st.checkbox("🤖 自动批准", value=st.session_state.auto_approve)

    # 回写 session_state
    st.session_state.project_name = project_name
    st.session_state.project_path = project_path
    st.session_state.workflow_mode = workflow_mode
    st.session_state.auto_approve = auto_approve


def render_action_buttons():
    """渲染  个操作按钮：新建项目 / 快速开始 / 单步执行 / 重置"""
    col_btn1, col_btn2, col_btn3, col_btn4 = st.columns(4)

    # ---- 新建项目 ----
    with col_btn1:
        if st.button("🚀 新建项目", type="primary", use_container_width=True):
            reset_session()
            st.rerun()

    # ---- 快速开始（初始化 + 触发 init）----
    with col_btn2:
        if st.button("⚡ 快速开始", use_container_width=True,
                     disabled=not st.session_state.project_name or not st.session_state.requirements):
            if st.session_state.project_name and st.session_state.requirements:
                ensure_current_state()
                st.session_state._trigger_phase = ALL_PHASES[0]
                add_log("🚀 工作流启动", "system", f"项目: {st.session_state.project_name}")

    # ---- 单步执行 / 等待确认 ----
    with col_btn3:
        btn_label = "⏸️ 等待确认" if st.session_state.waiting_for_confirm else "▶️ 单步执行"
        disabled = st.session_state.is_complete or (not st.session_state.requirements)

        if st.button(btn_label, use_container_width=True, disabled=disabled):
            if not st.session_state.waiting_for_confirm:
                ensure_current_state()

                phases = ALL_PHASES
                current_idx = st.session_state.current_phase_idx
                if current_idx < len(phases):
                    phase = phases[current_idx]
                    st.session_state.current_state["current_phase"] = phase
                    add_log(f"⏳ 执行中: {format_phase_name(phase)}", phase, "阶段开始")
                    st.session_state._trigger_phase = phase
                else:
                    st.session_state.is_complete = True

    # ---- 重置 ----
    with col_btn4:
        if st.button("⏹️ 重置", use_container_width=True):
            reset_session()
            st.rerun()
