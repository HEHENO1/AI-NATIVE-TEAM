"""后台异步执行引擎（流式输出核心）"""

import time
import threading
import streamlit as st

# 跨脚本持久化的共享状态（按钮处理器和流式渲染区都能访问）
_bg_state = {
    "thread": None,
    "done": None,
    "streaming_tokens": [],          # 流式累积文本
    "phase_result": None,           # 最终 TeamState
    "phase_error": None,            # 错误信息
    "done_event": threading.Event(),  # 后台是否已完成
}


def _bg_execute_phase(agent, state):
    """后台线程：执行 Agent，monkey-patch invoke 实现流式 token 追加"""
    _bg_state["done_event"].clear()
    try:
        _orig_invoke = agent.invoke

        def _streaming_invoke(prompt: str) -> str:
            """包装 invoke：调用 LLM 流式接口，同时追加 token 到共享列表"""
            full = []
            try:
                for token in agent.llm.invoke_stream(prompt):
                    token_str = str(token)
                    full.append(token_str)
                    _bg_state["streaming_tokens"].append(token_str)
                return "".join(full)
            except Exception:
                result = _orig_invoke(prompt)
                _bg_state["streaming_tokens"].append(result)
                return result

        agent.invoke = _streaming_invoke
        result = agent.execute(state)
        agent.invoke = _orig_invoke
        _bg_state["phase_result"] = result
    except Exception as e:
        _bg_state["phase_error"] = str(e)
    finally:
        _bg_state["done_event"].set()


def process_phase_result(state, phase):
    """处理阶段完成后的状态更新、摘要日志、自动批准逻辑"""
    from core.state import ALL_PHASES
    from session import format_phase_name, add_log

    st.session_state.current_state = state
    summary_parts = []

    if phase == "init":
        dirs = state.get("init_artifacts", {}).get("directories", []) or state.get("init_artifacts", {}).get("dirs", [])
        summary_parts.append(f"创建了 {len(dirs)} 个目录")
    elif phase == "spec":
        spec = state.get("spec_artifacts", {})
        summary_parts.append(f"澄清了 {spec.get('clarified_points', 0)} 个要点")
        summary_parts.append(f"生成了 {spec.get('spec_length', 0)} 字规格书")
    elif phase == "plan":
        plan = state.get("plan_artifacts", {})
        summary_parts.append(f"生成了 {plan.get('task_count', 0)} 个任务")
        summary_parts.append(f"预计耗时 {plan.get('total_duration', 0)} 分钟")
    elif phase == "execute":
        code_info = state.get("code_artifacts_info", {})
        summary_parts.append(f"生成了 {code_info.get('file_count', 0)} 个代码文件")
    elif phase == "deploy":
        summary_parts.append("生成了部署指南")

    if summary_parts:
        add_log(f"📋 {format_phase_name(phase)} 摘要: {' | '.join(summary_parts)}", phase, "阶段产物汇总")

    reasoning = state.get("last_reasoning", "")
    question = state.get("last_question", "")
    if not reasoning:
        reasoning = f"已完成 {format_phase_name(phase)} 阶段，生成的内容已准备好供您审阅。"
    st.session_state.current_ai_reasoning = reasoning
    st.session_state.current_ai_question = question

    if st.session_state.auto_approve:
        state.setdefault("completed_phases", []).append(phase)
        st.session_state.current_phase_idx += 1
        add_log(f"✅ 完成: {format_phase_name(phase)}", phase, "阶段执行成功（自动批准）")
        if st.session_state.current_phase_idx >= len(ALL_PHASES):
            st.session_state.is_complete = True
            add_log("🎉 工作流全部完成！", "system", "所有阶段已执行")
        else:
            st.session_state.is_running = True
    else:
        st.session_state.waiting_for_confirm = True
        add_log(f"⏸️ 等待确认: {format_phase_name(phase)}", "waiting", reasoning)


# Agent 映射表
_AGENT_MAP = None


def _get_agent_map():
    """延迟导入避免循环依赖"""
    global _AGENT_MAP
    if _AGENT_MAP is None:
        from agents.init_agent import InitAgent
        from agents.spec_agent import SpecAgent
        from agents.plan_agent import PlanAgent
        from agents.coding_agent import CodingAgent
        from agents.review_agent import ReviewAgent
        from agents.test_agent import TestAgent
        from agents.verify_agent import VerifyAgent
        from agents.deploy_agent import DeployAgent
        _AGENT_MAP = {
            "init": InitAgent, "spec": SpecAgent, "plan": PlanAgent,
            "execute": CodingAgent, "review": ReviewAgent,
            "test": TestAgent, "verify": VerifyAgent, "deploy": DeployAgent,
        }
    return _AGENT_MAP


def run_streaming_phase(trigger):
    """
    执行一个阶段的流式输出（在 main.py 调用）。
    启动后台线程 → 同步轮询 _bg_state → 原地刷新 placeholder → 完成后处理结果。
    返回 (是否有错误,)
    """
    from session import format_phase_name, get_phase_color, add_log

    phase_name_str = format_phase_name(trigger)
    agent_cls = _get_agent_map()[trigger]
    agent = agent_cls()

    # 流式面板标题
    st.markdown(f"""
    <div class="panel" style="margin-top: 1rem; border-color: {get_phase_color(trigger)};">
        <div class="panel-header">
            <div class="panel-title">🤖 AI 正在生成 — {phase_name_str}</div>
            <span style="color: {get_phase_color(trigger)}; font-size: 0.8rem;">● 实时流式输出</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 创建占位符（同帧内原地刷新，不触发 rerun）
    stream_placeholder = st.empty()

    # 准备后台线程状态
    _bg_state["streaming_tokens"] = []
    _bg_state["phase_result"] = None
    _bg_state["phase_error"] = None
    _bg_state["done_event"].clear()

    # 启动后台线程
    t = threading.Thread(
        target=_bg_execute_phase,
        args=(agent, st.session_state.current_state),
        daemon=True,
    )
    t.start()

    # 同步等待 + 原地更新（不 rerun！）
    last_rendered_len = 0
    max_wait = 120  # 最长等 2 分钟
    start_time = time.time()

    while time.time() - start_time < max_wait:
        tokens = _bg_state["streaming_tokens"]
        current_text = "".join(tokens)

        # 只有新 token 到达时才渲染（减少闪烁）
        if len(current_text) > last_rendered_len:
            last_rendered_len = len(current_text)
            stream_placeholder.markdown(
                f'<div class="streaming-text">{current_text}<span class="cursor">▌</span></div>',
                unsafe_allow_html=True,
            )

        if _bg_state["done_event"].is_set():
            break

        time.sleep(0.15)  # 150ms 刷新间隔

    # 后台完成 → 显示最终结果
    final_tokens = _bg_state["streaming_tokens"]
    final_text = "".join(final_tokens)

    if final_text:
        stream_placeholder.markdown(
            f'<div class="streaming-text">{final_text}</div>',
            unsafe_allow_html=True,
        )
    else:
        stream_placeholder.info("AI 已完成思考...")

    # 处理结果
    if _bg_state.get("phase_error"):
        st.error(f"⚠️ 执行出错: {_bg_state['phase_error']}")
        add_log(f"❌ 执行错误: {_bg_state['phase_error']}", "system", "异常")
        return True  # has_error

    elif _bg_state.get("phase_result"):
        process_phase_result(_bg_state["phase_result"], trigger)

    return False  # no error
