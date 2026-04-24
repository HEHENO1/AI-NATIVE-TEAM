"""UI 组件: 左侧面板（AI交互/日志/流式输出） + 右侧 Tab 面板"""

import streamlit as st
from core.state import ALL_PHASES
from session import (
    format_phase_name, get_phase_emoji, get_phase_color, add_log,
    PHASE_ARTIFACTS, ARTIFACT_KEY_MAP,
)
from streaming import run_streaming_phase


# ============================================================
#  左侧面板
# ============================================================

def _render_confirm_buttons():
    """渲染等待确认时的 AI 面板 + 4 个操作按钮"""
    current_phase = st.session_state.current_state.get("current_phase", "") if st.session_state.current_state else ""

    # ---- AI 交互面板 ----
    st.markdown("""
    <div class="ai-panel">
        <div class="ai-header">
            <div class="ai-avatar">🤖</div>
            <div class="ai-info">
                <div class="ai-name">AI 助手</div>
                <div class="ai-status">⏸️ 等待您的确认</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # 阶段产物预览
    if current_phase and current_phase in PHASE_ARTIFACTS:
        artifact_name, artifact_desc = PHASE_ARTIFACTS[current_phase]
        artifact_key = ARTIFACT_KEY_MAP.get(current_phase, "")
        artifact_data = st.session_state.current_state.get(artifact_key, {}) if st.session_state.current_state else {}

        st.markdown(f"""
        <div class="artifact-preview">
            <div class="artifact-title">📦 本阶段产物</div>
            <div class="artifact-name">{artifact_name}</div>
            <div class="artifact-desc">{artifact_desc}</div>
        """, unsafe_allow_html=True)

        # 根据阶段显示具体预览
        if current_phase == "init" and artifact_data:
            dirs = artifact_data.get("dirs", [])
            st.markdown(f"<div class='artifact-detail'>📁 目录数: {len(dirs)}</div>", unsafe_allow_html=True)
        elif current_phase == "spec" and artifact_data:
            st.markdown(f"<div class='artifact-detail'>📝 澄清要点: {artifact_data.get('clarified_points', 0)} 个</div>", unsafe_allow_html=True)
        elif current_phase == "plan" and artifact_data:
            st.markdown(f"<div class='artifact-detail'>📋 任务数: {artifact_data.get('task_count', 0)} | ⏱️ 预计: {artifact_data.get('total_duration', 0)}分钟</div>", unsafe_allow_html=True)
        elif current_phase == "execute" and artifact_data:
            st.markdown(f"<div class='artifact-detail'>📄 文件数: {artifact_data.get('file_count', 0)}</div>", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # 决策理由
    if st.session_state.current_ai_reasoning:
        st.markdown(f"""
        <div class="ai-reasoning">
            <div class="ai-reasoning-title">💭 AI 决策说明</div>
            <div class="ai-reasoning-content">{st.session_state.current_ai_reasoning}</div>
        </div>
        """, unsafe_allow_html=True)

    # AI 问题
    if st.session_state.current_ai_question:
        st.markdown(f"""
        <div class="ai-question">
            <div class="ai-question-text">❓ {st.session_state.current_ai_question}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    # ---- 确认按钮 2x2 布局 ----
    st.markdown("**🎯 请选择操作：**")
    col_c1, col_c2 = st.columns(2)

    with col_c1:
        if st.button("▶️ 确认并继续执行", type="primary", use_container_width=True):
            cp = st.session_state.current_state.get("current_phase", "")
            if cp:
                st.session_state.current_state.setdefault("completed_phases", []).append(cp)
                add_log(f"✅ 确认: {format_phase_name(cp)}", "user", "确认执行")
                st.session_state.current_phase_idx += 1
                st.session_state.waiting_for_confirm = False

                if st.session_state.current_phase_idx >= len(ALL_PHASES):
                    st.session_state.is_complete = True
                    add_log("🎉 工作流全部完成！", "system", "所有阶段已执行")
                else:
                    next_phase = ALL_PHASES[st.session_state.current_phase_idx]
                    st.session_state._trigger_phase = next_phase
                    add_log(f"⏳ 即将执行: {format_phase_name(next_phase)}", next_phase, "等待流式生成")

    with col_c2:
        if st.button("✅ 仅确认（暂停）", use_container_width=True):
            cp = st.session_state.current_state.get("current_phase", "")
            if cp:
                st.session_state.current_state.setdefault("completed_phases", []).append(cp)
                st.session_state.current_phase_idx += 1
                st.session_state.waiting_for_confirm = False
                add_log(f"✅ 用户确认: {format_phase_name(cp)}", "user", "确认执行（暂停）")
                if st.session_state.current_phase_idx >= len(ALL_PHASES):
                    st.session_state.is_complete = True
                    add_log("🎉 工作流全部完成！", "system", "所有阶段已执行")
                st.session_state.current_ai_reasoning = ""
                st.session_state.current_ai_question = ""
                st.rerun()

    col_c3, col_c4 = st.columns(2)
    with col_c3:
        if st.button("🔄 重新执行", use_container_width=True):
            cp = st.session_state.current_state.get("current_phase", "")
            if cp:
                add_log(f"🔄 重新执行: {format_phase_name(cp)}", "user", "用户要求重新执行")
            st.rerun()

    with col_c4:
        if st.button("⏭️ 跳过此阶段", use_container_width=True):
            cp = st.session_state.current_state.get("current_phase", "")
            if cp:
                st.session_state.current_state.setdefault("skipped_phases", []).append(cp)
                st.session_state.current_phase_idx += 1
                add_log(f"⏭️ 跳过: {format_phase_name(cp)}", "user", "用户跳过此阶段")
                if st.session_state.current_phase_idx >= len(ALL_PHASES):
                    st.session_state.is_complete = True
                st.session_state.waiting_for_confirm = False
                st.session_state.current_ai_reasoning = ""
                st.session_state.current_ai_question = ""
            st.rerun()


def _render_user_messages():
    """渲染用户消息历史"""
    if not st.session_state.user_messages:
        return

    st.markdown("""
    <div class="panel" style="margin-top: 1rem;">
        <div class="panel-header">
            <div class="panel-title">💬 对话历史</div>
        </div>
        <div class="panel-body">
    """, unsafe_allow_html=True)

    for msg in st.session_state.user_messages[-5:]:
        st.markdown(f"""
        <div class="user-message">
            <div class="user-message-header">👤 您</div>
            <div class="user-message-content">{msg}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("</div></div>", unsafe_allow_html=True)


def _render_execution_log():
    """渲染日志终端"""
    st.markdown("""
    <div class="panel" style="margin-top: 1rem;">
        <div class="panel-header">
            <div class="panel-title">📜 执行日志</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="terminal">', unsafe_allow_html=True)
    st.markdown("""
    <div class="terminal-header">
        <div class="terminal-dot" style="background: #ff5f56;"></div>
        <div class="terminal-dot" style="background: #ffbd2e;"></div>
        <div class="terminal-dot" style="background: #27ca40;"></div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('<div class="terminal-body">', unsafe_allow_html=True)

    if st.session_state.execution_log:
        for entry in st.session_state.execution_log[-15:]:
            action = entry.get("action", "system")
            color_class = (f"log-type-{action}"
                          if action in ["init", "spec", "plan", "execute", "review",
                                        "test", "verify", "deploy", "user", "waiting"]
                          else "log-type-system")
            content = entry.get("reasoning") or entry.get("message", "")
            st.markdown(f"""
            <div class="log-line">
                <span class="log-time">[{entry['timestamp']}]</span>
                <span class="log-type {color_class}">{action.upper()}</span>
                <span class="log-content">{content}</span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="log-line">
            <span class="log-time">--:--:--</span>
            <span class="log-type log-type-system">SYSTEM</span>
            <span class="log-content">输入需求后点击「单步执行」开始...</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('</div></div>', unsafe_allow_html=True)


def _render_decision_stats():
    """渲染决策统计面板"""
    if not st.session_state.current_state or not st.session_state.current_state.get("decision_log"):
        return

    st.markdown("""
    <div class="panel" style="margin-top: 1rem;">
        <div class="panel-header">
            <div class="panel-title">📊 AI 决策统计</div>
            <span style="color: var(--accent-blue); font-weight: 600;">"""
    + str(len(st.session_state.current_state["decision_log"])) + """ 条</span>
        </div>
        <div class="panel-body">
    """, unsafe_allow_html=True)

    phase_counts = {}
    for d in st.session_state.current_state["decision_log"]:
        phase = d.get("phase", "unknown")
        phase_counts[phase] = phase_counts.get(phase, 0) + 1

    for phase, count in sorted(phase_counts.items()):
        color = get_phase_color(phase)
        st.markdown(f"""
        <div class="decision-stat">
            <div class="decision-label">
                <span>{get_phase_emoji(phase)}</span>
                <span>{format_phase_name(phase)}</span>
            </div>
            <div class="decision-count">{count}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('</div></div>', unsafe_allow_html=True)


def render_left_panel():
    """渲染左侧完整面板：AI交互 → 对话历史 → 日志 → 流式输出 → 决策统计"""

    # 1) AI 交互面板（等待确认时）
    if st.session_state.waiting_for_confirm:
        _render_confirm_buttons()

    # 2) 用户消息历史
    _render_user_messages()

    # 3) 日志终端
    _render_execution_log()

    # 4) 流式输出区域（检测 _trigger_phase 标志位，同次 run 内完成）
    trigger = st.session_state.pop("_trigger_phase", None)
    if trigger:
        run_streaming_phase(trigger)

    # 5) 决策统计
    _render_decision_stats()


# ============================================================
#  右侧 Tab 面板
# ============================================================

def _render_tab_artifacts():
    """产物总览 Tab"""
    if not st.session_state.current_state:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">📦</div>
            <div>执行各阶段后，产物将显示在这里</div>
        </div>
        """, unsafe_allow_html=True)
        return

    state = st.session_state.current_state
    artifact_sections = [
        ("init", "🚀 INIT", "init_artifacts", "项目初始化"),
        ("spec", "📋 SPEC", "spec_artifacts", "设计规格"),
        ("plan", "📝 PLAN", "plan_artifacts", "实施计划"),
        ("execute", "⚡ CODE", "code_artifacts_info", "代码文件"),
        ("review", "🔍 REVIEW", "review_artifacts", "代码检视"),
        ("test", "🧪 TEST", "test_artifacts", "测试报告"),
        ("verify", "✅ VERIFY", "verify_artifacts", "验证结果"),
        ("deploy", "📦 DEPLOY", "deploy_artifacts", "部署信息"),
    ]

    for phase_key, phase_label, artifact_key, artifact_title in artifact_sections:
        artifact_data = state.get(artifact_key)

        if artifact_data:
            with st.expander(f"{phase_label} · {artifact_title}", expanded=(phase_key == state.get("current_phase"))):
                if artifact_key == "init_artifacts":
                    dirs = artifact_data.get("dirs", [])
                    project_path = artifact_data.get("project_path", artifact_data.get("base_path", ""))
                    col_a1, col_a2 = st.columns(2)
                    with col_a1:
                        st.info(f"📂 路径: `{project_path}`")
                    with col_a2:
                        st.info(f"📁 目录数: {len(dirs)}")
                    st.markdown("**目录结构:**")
                    for dir_path in dirs[:15]:
                        name = dir_path.split('/')[-1] if '/' in dir_path else dir_path.split('\\')[-1]
                        st.markdown(f"<span style='font-family: monospace;'>📁 {name}</span>", unsafe_allow_html=True)
                    if len(dirs) > 15:
                        st.caption(f"... 还有 {len(dirs) - 15} 个目录")

                elif artifact_key == "spec_artifacts":
                    st.markdown(f"**澄清要点**: {artifact_data.get('clarified_points', 0)} 个")
                    st.markdown(f"**规格长度**: {artifact_data.get('spec_length', 0)} 字符")
                    content = artifact_data.get("content", "")
                    if content:
                        with st.expander("📄 查看完整规格书"):
                            st.markdown(content)

                elif artifact_key == "plan_artifacts":
                    st.markdown(f"**任务数**: {artifact_data.get('task_count', 0)} 个")
                    st.markdown(f"**预计耗时**: {artifact_data.get('total_duration', 0)} 分钟")
                    tasks = artifact_data.get("tasks", [])
                    if tasks:
                        st.markdown("**任务列表:**")
                        for i, task in enumerate(tasks[:10], 1):
                            st.markdown(f"  {i}. **{task.get('task', 'N/A')}** - {task.get('duration_minutes', 0)}分钟")
                        if len(tasks) > 10:
                            st.caption(f"... 还有 {len(tasks) - 10} 个任务")
                    content = artifact_data.get("content", "")
                    if content:
                        with st.expander("📄 查看完整计划文档"):
                            st.markdown(content)

                elif artifact_key == "code_artifacts_info":
                    st.markdown(f"**文件数**: {artifact_data.get('file_count', 0)}")
                    files = artifact_data.get("files", [])
                    if files:
                        st.markdown("**生成的文件:**")
                        for filepath in files[:20]:
                            filename = filepath.split("/")[-1] if "/" in filepath else filepath.split("\\")[-1]
                            ext = filename.split(".")[-1] if "." in filename else ""
                            icon = {"py": "🐍", "js": "📜", "ts": "📘", "md": "📝", "json": "📋", "toml": "⚙️"}.get(ext, "📄")
                            st.markdown(f"  {icon} `{filename}`")
                        if len(files) > 20:
                            st.caption(f"... 还有 {len(files) - 20} 个文件")

                else:
                    for key, value in artifact_data.items():
                        if key not in ["type", "generated_at"]:
                            if isinstance(value, (str, int, float, bool)):
                                st.markdown(f"**{key}**: {value}")
                            elif isinstance(value, list) and len(value) <= 10:
                                st.markdown(f"**{key}**:")
                                for item in value:
                                    st.markdown(f"  - {item}")
                            elif isinstance(value, dict):
                                st.markdown(f"**{key}**:")
                                for k, v in value.items():
                                    st.markdown(f"  - {k}: {v}")

        elif phase_key in state.get("completed_phases", []):
            with st.expander(f"{phase_label} · 无产物数据", expanded=False):
                st.caption("该阶段无产物记录")

    # 统计摘要
    completed = len(state.get("completed_phases", []))
    if completed > 0:
        st.markdown("---")
        st.markdown("### 📊 产物统计")
        has_artifacts = [k for k in [
            "init_artifacts", "spec_artifacts", "plan_artifacts", "code_artifacts_info",
            "review_artifacts", "test_artifacts", "verify_artifacts", "deploy_artifacts"
        ] if state.get(k)]
        col_s1, col_s2, col_s3 = st.columns(3)
        with col_s1:
            st.metric("已完成阶段", completed)
        with col_s2:
            st.metric("有产出的阶段", len(has_artifacts))
        with col_s3:
            total_files = sum(state.get(k, {}).get("file_count", 0) for k in ["code_artifacts_info"])
            st.metric("生成文件", total_files)


def _render_tab_code():
    """代码查看 Tab"""
    if st.session_state.current_state and st.session_state.current_state.get("code_artifacts"):
        artifacts = st.session_state.current_state["code_artifacts"]
        st.success(f"📦 共生成 {len(artifacts)} 个文件")

        for filepath in sorted(artifacts.keys()):
            st.markdown(f"""
            <div class="code-editor">
                <div class="code-header">
                    <span class="code-filename">{filepath}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            content = artifacts[filepath]
            st.code(content, language="python" if filepath.endswith(".py") else "text", height=200)
    else:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">💻</div>
            <div>执行「单步执行」后，代码产物将显示在这里</div>
        </div>
        """, unsafe_allow_html=True)


def _render_tab_spec():
    """规格书 Tab"""
    if st.session_state.current_state and st.session_state.current_state.get("design_spec_content"):
        st.markdown(st.session_state.current_state["design_spec_content"])
    else:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">📋</div>
            <div>设计规格书将在 SPEC 阶段生成</div>
        </div>
        """, unsafe_allow_html=True)


def _render_tab_plan():
    """计划 Tab"""
    if st.session_state.current_state and st.session_state.current_state.get("execution_plan"):
        for idx, task in enumerate(st.session_state.current_state["execution_plan"], 1):
            duration = task.get("duration_minutes", 5)
            st.markdown(f"""
            <div class="panel" style="margin-bottom: 1rem;">
                <div style="padding: 1rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                        <strong style="color: var(--text-primary);">任务 #{idx}</strong>
                        <span style="color: var(--accent-blue); font-size: 0.8rem;">⏱️ {duration}min</span>
                    </div>
                    <div style="color: var(--text-secondary);">{task.get('task', 'N/A')}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">📝</div>
            <div>实施计划将在 PLAN 阶段生成</div>
        </div>
        """, unsafe_allow_html=True)


def _render_tab_report():
    """报告 Tab（Review/Test/Summary 子标签）"""
    report_tabs = st.tabs(["🔍 Review", "🧪 Test", "📊 Summary"])

    with report_tabs[0]:
        if st.session_state.current_state and st.session_state.current_state.get("review_results"):
            for file, issues in st.session_state.current_state["review_results"].items():
                st.markdown(f"""
                <div class="panel" style="margin-bottom: 1rem;">
                    <div style="padding: 1rem;">
                        <div style="display: flex; justify-content: space-between; margin-bottom: 0.75rem;">
                            <strong>📄 {file}</strong>
                            <span style="color: var(--accent-orange);">{len(issues)} 问题</span>
                        </div>
                """, unsafe_allow_html=True)
                for issue in issues:
                    st.markdown(f"<div style='color: var(--accent-orange); padding: 0.25rem 0;'>⚠️ {issue}</div>")
                st.markdown("</div></div>", unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="empty-state">
                <div class="empty-icon">🔍</div>
                <div>代码检视报告将在 REVIEW 阶段生成</div>
            </div>
            """, unsafe_allow_html=True)

    with report_tabs[1]:
        if st.session_state.current_state and st.session_state.current_state.get("test_results"):
            results = st.session_state.current_state["test_results"]
            col1, col2 = st.columns(2)
            with col1:
                st.metric("✅ 通过", results.get("passed", 0))
            with col2:
                st.metric("❌ 失败", results.get("failed", 0))
            coverage = results.get("coverage", 0)
            st.progress(coverage / 100, text=f"覆盖率: {coverage}%")
        else:
            st.markdown("""
            <div class="empty-state">
                <div class="empty-icon">🧪</div>
                <div>测试报告将在 TEST 阶段生成</div>
            </div>
            """, unsafe_allow_html=True)

    with report_tabs[2]:
        if st.session_state.current_state and st.session_state.current_state.get("engineering_report_content"):
            st.markdown(st.session_state.current_state["engineering_report_content"])
        else:
            st.markdown("""
            <div class="empty-state">
                <div class="empty-icon">📊</div>
                <div>工程总结报告将在 VERIFY 阶段生成</div>
            </div>
            """, unsafe_allow_html=True)


def _render_tab_chat():
    """与 AI 对话 Tab"""
    st.info("💡 在这里你可以随时向 AI 提问或修改需求，AI 会根据上下文给出建议。")

    user_input = st.chat_input("输入你想对 AI 说的话...")

    if user_input:
        st.session_state.user_messages.append(user_input)
        add_log(f"💬 用户: {user_input[:50]}...", "user", user_input)
        st.rerun()

    if st.session_state.user_messages:
        for msg in st.session_state.user_messages:
            st.chat_message("user").write(msg)
            with st.chat_message("assistant"):
                st.write(f"🤖 收到您的消息：「{msg}」\n\n我已记录您的反馈，将在后续阶段中考虑。您可以继续开发或调整需求。")
    else:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">💬</div>
            <div>开始对话，向 AI 提问或反馈意见</div>
        </div>
        """, unsafe_allow_html=True)


def render_right_panel():
    """渲染右侧 Tab 面板：产物 / 代码 / 规格 / 计划 / 报告 / 对话"""
    tab_artifacts, tab_code, tab_spec, tab_plan, tab_report, tab_chat = \
        st.tabs(["📦 产物", "💻 代码", "📋 规格", "📝 计划", "📊 报告", "💬 与AI对话"])

    with tab_artifacts:
        _render_tab_artifacts()

    with tab_code:
        _render_tab_code()

    with tab_spec:
        _render_tab_spec()

    with tab_plan:
        _render_tab_plan()

    with tab_report:
        _render_tab_report()

    with tab_chat:
        _render_tab_chat()
