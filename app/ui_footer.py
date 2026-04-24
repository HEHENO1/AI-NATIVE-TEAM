"""UI 组件: 底部状态栏"""

import streamlit as st


def render_footer():
    """渲染底部状态栏（Token 用量 / 版本信息 / 耗时）"""
    st.markdown("---")
    col_f1, col_f2, col_f3 = st.columns(3)

    with col_f1:
        if st.session_state.current_state:
            total_tokens = sum(st.session_state.current_state.get("token_usage", {}).values())
            if total_tokens > 0:
                st.markdown(
                    f'<div style="color: var(--text-secondary);">📊 Token: '
                    f'<span style="color: var(--accent-purple); font-weight: 600;">{total_tokens:,}</span></div>',
                    unsafe_allow_html=True
                )
            else:
                st.caption("⚡ AI-NATIVE-TEAM v0.6")
        else:
            st.caption("⚡ AI-NATIVE-TEAM v0.6")

    with col_f2:
        st.caption("Powered by LangGraph + Streamlit")

    with col_f3:
        if st.session_state.current_state and st.session_state.current_state.get("phase_timings"):
            total_time = sum(st.session_state.current_state["phase_timings"].values())
            st.markdown(
                f'<div style="text-align: right; color: var(--text-secondary);">'
                f'⏱️ 耗时: <span style="color: var(--accent-blue);">{total_time:.1f}s</span></div>',
                unsafe_allow_html=True
            )
