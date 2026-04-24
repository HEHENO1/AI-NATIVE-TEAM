"""UI 组件: 流程进度条 + 8 阶段标签"""

import streamlit as st
from core.state import ALL_PHASES
from session import (
    get_phase_status, format_phase_name,
    get_phase_emoji, get_phase_color,
)


def render_pipeline():
    """渲染流程条：进度百分比 + 状态文字 + 当前阶段 + 8 个阶段标签"""
    with st.container():
        st.markdown('<div class="pipeline-container">', unsafe_allow_html=True)

        # ---- Header 行：进度 / 状态 / 当前阶段 ----
        col_pipe1, col_pipe2, col_pipe3 = st.columns([1, 1, 2])

        with col_pipe1:
            completed = len(st.session_state.current_state.get("completed_phases", [])) if st.session_state.current_state else 0
            progress_pct = int(completed / len(ALL_PHASES) * 100) if ALL_PHASES else 0
            st.markdown(f"""
            <div class="pipeline-progress">
                <span class="pipeline-progress-text">{progress_pct}%</span>
                <div class="pipeline-progress-bar">
                    <div class="pipeline-progress-fill" style="width: {progress_pct}%;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col_pipe2:
            if st.session_state.waiting_for_confirm:
                status_text = "⏸️ 等待确认"
            elif st.session_state.is_complete:
                status_text = "🎉 完成"
            elif st.session_state.is_running:
                status_text = "⏳ 运行中..."
            else:
                status_text = "⏸️ 待机"
            st.markdown(f"""
            <div style="text-align: center; color: var(--text-secondary); font-size: 0.875rem;">
                {status_text}
            </div>
            """, unsafe_allow_html=True)

        with col_pipe3:
            if st.session_state.current_state:
                current_phase = st.session_state.current_state.get("current_phase", "")
                if current_phase:
                    st.markdown(
                        f'<div style="text-align: right; color: var(--accent-blue); font-size: 0.875rem;">'
                        f'📍 {format_phase_name(current_phase)}</div>',
                        unsafe_allow_html=True
                    )

        # ---- 8 个阶段标签 ----
        phases = ALL_PHASES
        n_phases = len(phases)
        cols = st.columns(n_phases)

        for idx, (col, phase) in enumerate(zip(cols, phases)):
            status = get_phase_status(phase, st.session_state.current_state)
            emoji = get_phase_emoji(phase)
            name = format_phase_name(phase)
            status_class = f"step-{status}"

            # 状态图标
            icon_map = {
                "completed": "✓", "active": "●",
                "waiting": "?", "skipped": "○",
            }
            icon = icon_map.get(status, "○")

            with col:
                st.markdown(f"""
                <div class="step-tag {status_class}" style="text-align: center; padding: 0.625rem 0.5rem;">
                    <div style="font-size: 1.25rem; margin-bottom: 0.25rem;">{emoji}</div>
                    <div style="font-size: 0.75rem; font-weight: 600;">{name}</div>
                    <div style="font-size: 0.65rem; opacity: 0.7;">{icon}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)
