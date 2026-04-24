"""AI-NATIVE-TEAM Web 应用 - 清新科技风格 v6 (重构版)

模块结构:
  main.py          ← 本文件：入口组装层（~140行）
  styles.py         → 全局 CSS 样式常量
  session.py        → 会话状态管理 + 阶段辅助函数
  streaming.py      → 后台线程 + 流式执行引擎
  ui_header.py      → Header + 需求输入区
  ui_config.py      → 配置区域 + 操作按钮
  ui_pipeline.py    → 进度条 + 阶段标签
  ui_panels.py      → 左右主内容面板
  ui_footer.py      → 底部状态栏
"""

import streamlit as st

# ---- 本地模块 ----
from styles import inject_styles
from session import init_session_state
from ui_header import render_header, render_requirement_input
from ui_config import render_config, render_action_buttons
from ui_pipeline import render_pipeline
from ui_panels import render_left_panel, render_right_panel
from ui_footer import render_footer

# ============================================================
# 页面配置
# ============================================================

st.set_page_config(
    page_title="AI-NATIVE-TEAM",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============================================================
# 初始化
# ============================================================

inject_styles()           # 注入全局 CSS
init_session_state()      # 初始化会话默认值

# ============================================================
# 页面渲染（自上而下）
# ============================================================

render_header()                       # ① Logo 标题区
render_requirement_input()            # ② 需求输入（含示例选择器）
render_config()                       # ③ 项目配置栏
render_action_buttons()               # ④ 个操作按钮
render_pipeline()                     # ⑤ 流程进度条 + 阶段标签

# ============================================================
# 主内容区: 左右分栏
# ============================================================

col_left, col_right = st.columns([1, 1.3])

with col_left:
    render_left_panel()               # 左侧: AI交互 / 日志 / 流式输出 / 决策统计

with col_right:
    render_right_panel()              # 右侧: 6个Tab（产物/代码/规格/计划/报告/对话）

render_footer()                       # 底部状态栏
