"""UI 组件: 页面 Header + 需求输入区"""

import streamlit as st


EXAMPLE_REQUIREMENTS = {
    "💡 选择示例需求": "",
    "🌐 Web爬虫": "创建一个 Python Web 爬虫，抓取豆瓣电影Top250，包括电影名称、评分、评价人数等信息，支持导出为 CSV 文件。",
    "📊 数据看板": "使用 Streamlit 创建一个股票数据看板，支持输入股票代码查看K线图、成交量、MACD指标，支持日线和周线切换，数据从 AKShare 获取。",
    "🤖 AI助手": "用 Python + Streamlit 做一个本地 AI 对话助手，基于智谱 GLM-4 API，支持多轮对话、对话历史保存、可切换系统提示词。",
    "📱 REST API": "用 FastAPI 创建一个学生成绩管理 REST API，包含成绩的增删改查接口，使用 SQLite 存储数据，提供 Swagger 文档。",
}


def render_header():
    """渲染页面顶部 Logo 标题区"""
    st.markdown("""
    <div class="header-section">
        <div class="header-title">
            <div class="logo-icon">⚡</div>
            <div>
                <div class="logo-text">AI-NATIVE-TEAM</div>
                <div class="logo-sub">交互式 AI 开发工作台</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_requirement_input():
    """渲染需求输入区（含示例选择器），返回需求文本"""
    st.markdown("""
    <div class="requirement-section">
        <div class="requirement-header">
            <span class="requirement-icon">📝</span>
            <span class="requirement-title">开发需求</span>
            <span class="requirement-hint">💡 点击示例快速体验，或直接输入你的需求</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    example_choice = st.selectbox(
        "示例需求",
        options=list(EXAMPLE_REQUIREMENTS.keys()),
        index=0,
        label_visibility="collapsed",
        help="选择一个示例需求，自动填入输入框",
        key="example_selector",
    )

    # 将选中示例填入 session_state
    if example_choice != "💡 选择示例需求":
        st.session_state.requirements_input = EXAMPLE_REQUIREMENTS[example_choice]
    elif "requirements_input" not in st.session_state:
        st.session_state.requirements_input = ""

    requirements = st.text_area(
        "描述你想要开发的功能...",
        height=100,
        placeholder="例如：创建一个 Python Web 爬虫，抓取豆瓣电影Top250...",
        label_visibility="collapsed",
        key="requirements_input"
    )
    st.session_state.requirements = requirements
