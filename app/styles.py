"""AI-NATIVE-TEAM 清新科技感 CSS 样式（浅色主题 v6）"""

CSS_STYLES = """
<style>
    /* ===== 基础变量（浅色主题）===== */
    :root {
        --bg-main: #f8fafc;
        --bg-card: #ffffff;
        --bg-hover: #f1f5f9;
        --bg-active: #eff6ff;
        --border: #e2e8f0;
        --border-light: #f1f5f9;
        --text-primary: #1e293b;
        --text-secondary: #64748b;
        --text-muted: #94a3b8;
        --accent-blue: #3b82f6;
        --accent-cyan: #06b6d4;
        --accent-green: #10b981;
        --accent-purple: #8b5cf6;
        --accent-orange: #f59e0b;
        --accent-red: #ef4444;
        --shadow-sm: 0 1px 2px rgba(0,0,0,0.05);
        --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.1);
        --shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.1);
    }

    /* ===== 全局样式 ===== */
    .stApp {
        background: var(--bg-main) !important;
    }

    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: var(--bg-main); }
    ::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: var(--text-muted); }

    /* ===== 主卡片容器 ===== */
    .main-card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: var(--shadow-sm);
    }

    /* ===== 标题区域 ===== */
    .header-section {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 1.25rem 1.5rem;
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        border-bottom: 1px solid var(--border);
        margin: -1rem -1rem 1.5rem -1rem;
        border-radius: 16px 16px 0 0;
    }
    .header-title {
        display: flex;
        align-items: center;
        gap: 1rem;
    }
    .logo-icon {
        width: 48px;
        height: 48px;
        background: linear-gradient(135deg, var(--accent-blue), var(--accent-cyan));
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
        box-shadow: var(--shadow-md);
    }
    .logo-text {
        font-size: 1.5rem;
        font-weight: 700;
        color: var(--text-primary);
        letter-spacing: -0.02em;
    }
    .logo-sub {
        font-size: 0.75rem;
        color: var(--text-secondary);
    }

    /* ===== 需求输入区 ===== */
    .requirement-section {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1rem;
        box-shadow: var(--shadow-sm);
    }
    .requirement-header {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin-bottom: 0.75rem;
    }
    .requirement-icon {
        font-size: 1.25rem;
    }
    .requirement-title {
        font-size: 1rem;
        font-weight: 600;
        color: var(--text-primary);
    }
    .requirement-hint {
        font-size: 0.75rem;
        color: var(--text-muted);
        margin-left: auto;
    }

    /* ===== 流程条（圆角标签式）===== */
    .pipeline-container {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
        box-shadow: var(--shadow-sm);
    }
    .pipeline-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
    }
    .pipeline-title {
        font-size: 0.875rem;
        font-weight: 600;
        color: var(--text-primary);
    }
    .pipeline-progress {
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .pipeline-progress-bar {
        width: 120px;
        height: 6px;
        background: var(--border);
        border-radius: 3px;
        overflow: hidden;
    }
    .pipeline-progress-fill {
        height: 100%;
        background: linear-gradient(90deg, var(--accent-blue), var(--accent-cyan));
        border-radius: 3px;
        transition: width 0.3s ease;
    }
    .pipeline-progress-text {
        font-size: 0.875rem;
        font-weight: 600;
        color: var(--accent-blue);
    }

    /* ===== 流程阶段标签 ===== */
    .pipeline-steps {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        flex-wrap: wrap;
    }
    .step-item {
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .step-tag {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        border: 2px solid transparent;
        transition: all 0.2s ease;
        cursor: pointer;
    }
    .step-tag:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-md);
    }
    .step-pending {
        background: var(--bg-hover);
        color: var(--text-muted);
        border-color: var(--border);
    }
    .step-active {
        background: linear-gradient(135deg, var(--accent-blue), var(--accent-cyan));
        color: white;
        border-color: var(--accent-blue);
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
    }
    .step-completed {
        background: var(--bg-active);
        color: var(--accent-green);
        border-color: var(--accent-green);
    }
    .step-waiting {
        background: #fef3c7;
        color: var(--accent-orange);
        border-color: var(--accent-orange);
        box-shadow: 0 4px 12px rgba(245, 158, 11, 0.3);
        animation: waiting-pulse 2s infinite;
    }
    .step-skipped {
        background: var(--bg-hover);
        color: var(--text-muted);
        border-color: var(--border);
        text-decoration: line-through;
    }
    .step-emoji {
        font-size: 1rem;
    }
    @keyframes waiting-pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.03); }
    }
    .step-connector {
        color: var(--border);
        font-size: 1.25rem;
    }

    /* ===== 操作按钮 ===== */
    .action-bar {
        display: flex;
        gap: 0.75rem;
        margin-bottom: 1rem;
    }
    .stButton > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
        border: none !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-md) !important;
    }

    /* ===== 面板容器 ===== */
    .panel {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 12px;
        overflow: hidden;
        box-shadow: var(--shadow-sm);
    }
    .panel-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 1rem 1.25rem;
        background: var(--bg-hover);
        border-bottom: 1px solid var(--border);
    }
    .panel-title {
        font-size: 0.875rem;
        font-weight: 600;
        color: var(--text-primary);
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .panel-body {
        padding: 1rem;
    }

    /* ===== 日志终端（浅色）===== */
    .terminal {
        background: #1e293b;
        border-radius: 10px;
        font-family: 'Consolas', 'Monaco', monospace;
        font-size: 0.8rem;
        line-height: 1.6;
    }
    .terminal-header {
        background: #334155;
        padding: 0.5rem 1rem;
        border-radius: 10px 10px 0 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .terminal-dot {
        width: 12px;
        height: 12px;
        border-radius: 50%;
    }
    .terminal-body {
        padding: 1rem;
        max-height: 300px;
        overflow-y: auto;
    }
    .log-line {
        display: flex;
        gap: 0.75rem;
        padding: 0.25rem 0;
        border-bottom: 1px solid rgba(255,255,255,0.05);
        animation: fadeIn 0.3s ease;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(-3px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .log-time { color: #64748b; min-width: 55px; font-size: 0.75rem; }
    .log-type {
        min-width: 70px;
        font-weight: 600;
        font-size: 0.7rem;
    }
    .log-type-init { color: #60a5fa; }
    .log-type-spec { color: #a78bfa; }
    .log-type-plan { color: #22d3ee; }
    .log-type-execute { color: #4ade80; }
    .log-type-review { color: #fbbf24; }
    .log-type-test { color: #fb923c; }
    .log-type-verify { color: #c084fc; }
    .log-type-deploy { color: #f87171; }
    .log-type-system { color: #94a3b8; }
    .log-type-user { color: #4ade80; }
    .log-type-waiting { color: #fbbf24; }
    .log-content { color: #e2e8f0; flex: 1; font-size: 0.8rem; }

    /* ===== 流式输出 ===== */
    .streaming-text {
        background: rgba(16, 185, 129, 0.08);
        border-left: 3px solid #10b981;
        padding: 0.75rem 1rem;
        border-radius: 0 8px 8px 0;
        font-family: 'Courier New', monospace;
        font-size: 0.8rem;
        color: #d1fae5;
        white-space: pre-wrap;
        word-break: break-word;
        max-height: 280px;
        overflow-y: auto;
        line-height: 1.6;
    }
    .cursor {
        animation: blink 1s step-end infinite;
        color: #4ade80;
        font-weight: bold;
    }
    @keyframes blink {
        0%, 100% { opacity: 1; }
        50% { opacity: 0; }
    }

    /* ===== AI 交互面板 ===== */
    .ai-panel {
        background: linear-gradient(135deg, #eff6ff, #ecfeff);
        border: 2px solid var(--accent-blue);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
    }
    .ai-header {
        display: flex;
        align-items: center;
        gap: 1rem;
        margin-bottom: 1rem;
    }
    .ai-avatar {
        width: 48px;
        height: 48px;
        border-radius: 50%;
        background: linear-gradient(135deg, var(--accent-blue), var(--accent-cyan));
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
        box-shadow: var(--shadow-md);
    }
    .ai-info {
        flex: 1;
    }
    .ai-name {
        font-weight: 600;
        color: var(--text-primary);
        font-size: 1rem;
    }
    .ai-status {
        font-size: 0.8rem;
        color: var(--accent-orange);
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .artifact-preview {
        background: linear-gradient(135deg, var(--accent-blue), #60a5fa);
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
        color: white;
    }
    .artifact-title {
        font-size: 0.7rem;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        opacity: 0.9;
        margin-bottom: 0.25rem;
    }
    .artifact-name {
        font-size: 1rem;
        font-weight: 700;
        margin-bottom: 0.25rem;
    }
    .artifact-desc {
        font-size: 0.8rem;
        opacity: 0.85;
    }
    .artifact-detail {
        margin-top: 0.5rem;
        padding-top: 0.5rem;
        border-top: 1px solid rgba(255,255,255,0.2);
        font-size: 0.85rem;
    }
    .ai-reasoning {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
        border-left: 4px solid var(--accent-purple);
        box-shadow: var(--shadow-sm);
    }
    .ai-reasoning-title {
        font-size: 0.75rem;
        color: var(--accent-purple);
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .ai-reasoning-content {
        font-size: 0.875rem;
        color: var(--text-primary);
        line-height: 1.7;
    }
    .ai-question {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
        border-left: 4px solid var(--accent-cyan);
        box-shadow: var(--shadow-sm);
    }
    .ai-question-text {
        color: var(--accent-blue);
        font-size: 0.9rem;
        font-weight: 500;
    }
    .ai-actions {
        display: flex;
        gap: 0.75rem;
        flex-wrap: wrap;
    }

    /* ===== 用户消息 ===== */
    .user-message {
        background: #ecfdf5;
        border: 1px solid var(--accent-green);
        border-radius: 12px;
        padding: 0.75rem 1rem;
        margin-bottom: 0.75rem;
    }
    .user-message-header {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 0.5rem;
        font-size: 0.75rem;
        color: var(--accent-green);
        font-weight: 600;
    }
    .user-message-content {
        color: var(--text-primary);
        font-size: 0.875rem;
    }

    /* ===== 统计指标 ===== */
    .stats-row {
        display: flex;
        gap: 1rem;
        margin-bottom: 1rem;
    }
    .stat-card {
        flex: 1;
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
        box-shadow: var(--shadow-sm);
    }
    .stat-value {
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 0.25rem;
    }
    .stat-label {
        font-size: 0.7rem;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .stat-blue .stat-value { color: var(--accent-blue); }
    .stat-green .stat-value { color: var(--accent-green); }
    .stat-purple .stat-value { color: var(--accent-purple); }
    .stat-orange .stat-value { color: var(--accent-orange); }

    /* ===== 代码编辑器 ===== */
    .code-editor {
        background: #1e293b;
        border-radius: 10px;
        overflow: hidden;
    }
    .code-header {
        background: #334155;
        padding: 0.75rem 1rem;
        border-bottom: 1px solid #475569;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    .code-filename {
        font-family: monospace;
        font-size: 0.8rem;
        color: #e2e8f0;
        background: #1e293b;
        padding: 0.25rem 0.75rem;
        border-radius: 4px;
        border: 1px solid #475569;
    }
    .code-body {
        padding: 1rem;
        overflow-x: auto;
        max-height: 350px;
        overflow-y: auto;
    }
    .code-body pre {
        margin: 0;
        font-family: 'Consolas', 'Monaco', monospace;
        font-size: 0.8rem;
        line-height: 1.6;
        color: #cbd5e1;
    }

    /* ===== 配置区域 ===== */
    .config-section {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
        box-shadow: var(--shadow-sm);
    }

    /* ===== Tab 样式优化 ===== */
    .stTabs [data-baseweb="tab-list"] {
        background: var(--bg-hover);
        border-radius: 10px;
        padding: 0.25rem;
        gap: 0.25rem;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border: none;
        border-radius: 8px;
        padding: 0.625rem 1rem;
        font-size: 0.875rem;
        font-weight: 500;
        color: var(--text-secondary);
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: var(--text-primary);
        background: white;
    }
    .stTabs [aria-selected="true"] {
        background: white !important;
        color: var(--accent-blue) !important;
        box-shadow: var(--shadow-sm) !important;
    }

    /* ===== 空状态 ===== */
    .empty-state {
        text-align: center;
        padding: 2.5rem;
        color: var(--text-secondary);
    }
    .empty-icon {
        font-size: 2.5rem;
        margin-bottom: 0.75rem;
        opacity: 0.5;
    }

    /* ===== 决策统计 ===== */
    .decision-stat {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.625rem 1rem;
        background: var(--bg-hover);
        border-radius: 8px;
        margin-bottom: 0.5rem;
    }
    .decision-label {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        font-size: 0.8rem;
    }
    .decision-count {
        font-weight: 600;
        color: var(--accent-blue);
    }

    /* ===== 底部状态栏 ===== */
    .footer-bar {
        border-top: 1px solid var(--border);
        padding: 1rem 0;
        margin-top: 1rem;
    }

    /* ===== 等待确认卡片 ===== */
    .waiting-card {
        background: linear-gradient(135deg, #fef3c7, #fef9c3);
        border: 2px solid var(--accent-orange);
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        margin: 1rem 0;
    }
    .waiting-icon {
        font-size: 2.5rem;
        margin-bottom: 0.75rem;
    }
    .waiting-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: var(--accent-orange);
        margin-bottom: 0.5rem;
    }
    .waiting-desc {
        font-size: 0.875rem;
        color: var(--text-secondary);
    }
</style>
"""


def inject_styles():
    """将全局 CSS 样式注入 Streamlit 页面"""
    import streamlit as st
    st.markdown(CSS_STYLES, unsafe_allow_html=True)
