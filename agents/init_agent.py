"""
InitAgent - 项目初始化 Agent

功能：
1. 创建项目目录结构
2. 生成基础配置文件
3. 创建 Agent 基类框架
4. 初始化 Git 仓库
"""

import os
from datetime import datetime
from pathlib import Path

from agents.base import BaseAgent
from core.state import TeamState


# 默认项目结构模板
DEFAULT_PROJECT_STRUCTURE = """
{project_name}/
├── src/
│   └── {module_name}/
│       ├── __init__.py
│       └── main.py
├── tests/
│   └── test_{module_name}.py
├── docs/
│   └── README.md
├── pyproject.toml
└── README.md
"""


class InitAgent(BaseAgent):
    """项目初始化 Agent"""
    
    def __init__(self, config_path: str = "config.yaml"):
        super().__init__("InitAgent", config_path)
    
    def execute(self, state: TeamState) -> TeamState:
        """执行初始化逻辑"""
        project_name = state["project_name"]
        project_path = state["project_path"]
        
        self.log_decision(
            state=state,
            action="开始项目初始化",
            reasoning=f"初始化项目: {project_name}",
        )
        
        # 如果是 meta 项目（AI-NATIVE-TEAM 开发自己）
        if project_name == "ai-native-team":
            self._init_ai_native_team(state)
        else:
            self._init_generic_project(state)
        
        # 标记阶段完成
        state["completed_phases"].append("init")
        state["current_phase"] = "spec"
        
        return state
    
    def _init_ai_native_team(self, state: TeamState):
        """初始化 AI-NATIVE-TEAM 项目本身"""
        base_path = state["project_path"]
        
        # 创建目录结构
        dirs = [
            f"{base_path}/core",
            f"{base_path}/agents",
            f"{base_path}/tools",
            f"{base_path}/workflows",
            f"{base_path}/app/pages",
            f"{base_path}/app/components",
            f"{base_path}/docs/specs",
            f"{base_path}/docs/plans",
            f"{base_path}/docs/guides",
            f"{base_path}/docs/reports",
            f"{base_path}/output/.gitkeep",
            f"{base_path}/tests",
        ]
        
        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
        
        # 创建核心文件
        self._create_core_files(base_path)
        
        # 创建 Agent 框架
        self._create_agent_framework(base_path)
        
        # 创建 Streamlit 应用
        self._create_streamlit_app(base_path)
        
        self.log_decision(
            state=state,
            action="AI-NATIVE-TEAM 项目结构创建完成",
            reasoning="Meta 循环：项目自身作为第一个 Demo",
            artifacts=[f"{base_path}/core/state.py", f"{base_path}/agents/"],
        )
        
        # 保存项目结构信息到 state
        state["init_artifacts"] = {
            "type": "project_structure",
            "base_path": base_path,
            "dirs": dirs,
            "created": datetime.now().isoformat(),
        }
    
    def _create_core_files(self, base_path: str):
        """创建核心文件"""
        # state.py 已在前面创建
        # llm_config.py 已在前面创建
        
        # 创建 __init__.py
        self.save_file(
            f"{base_path}/core/__init__.py",
            '"""AI-NATIVE-TEAM 核心模块"""',
        )
        
        self.save_file(
            f"{base_path}/core/config.py",
            '''"""配置管理模块"""

import os
from typing import Optional
import yaml


def load_config(config_path: str = "config.yaml") -> dict:
    """加载 YAML 配置文件"""
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"配置文件不存在: {config_path}")
    
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_workflow_config(config: dict) -> dict:
    """获取工作流配置"""
    return config.get("workflow", {})


def get_output_config(config: dict) -> dict:
    """获取输出目录配置"""
    return config.get("output", {})


def get_observability_config(config: dict) -> dict:
    """获取可观测性配置"""
    return config.get("observability", {})
''',
        )
    
    def _create_agent_framework(self, base_path: str):
        """创建 Agent 框架"""
        # Agent 基类已在前面创建
        
        # __init__.py
        self.save_file(
            f"{base_path}/agents/__init__.py",
            '''"""AI-NATIVE-TEAM Agent 模块"""

from agents.base import BaseAgent
from agents.init_agent import InitAgent
from agents.spec_agent import SpecAgent
from agents.plan_agent import PlanAgent
from agents.coding_agent import CodingAgent
from agents.review_agent import ReviewAgent
from agents.test_agent import TestAgent
from agents.verify_agent import VerifyAgent
from agents.deploy_agent import DeployAgent

__all__ = [
    "BaseAgent",
    "InitAgent",
    "SpecAgent",
    "PlanAgent",
    "CodingAgent",
    "ReviewAgent",
    "TestAgent",
    "VerifyAgent",
    "DeployAgent",
]
''',
        )
        
        # 创建占位 Agent（后续实现）
        agent_templates = [
            ("spec_agent.py", "SpecAgent", "需求分析"),
            ("plan_agent.py", "PlanAgent", "计划编写"),
            ("coding_agent.py", "CodingAgent", "代码执行"),
            ("review_agent.py", "ReviewAgent", "代码检视"),
            ("test_agent.py", "TestAgent", "测试执行"),
            ("verify_agent.py", "VerifyAgent", "完成验证"),
            ("deploy_agent.py", "DeployAgent", "部署指南"),
        ]
        
        for filename, class_name, description in agent_templates:
            self.save_file(
                f"{base_path}/agents/{filename}",
                f'''"""Agent 模块 - {description}"""

from agents.base import BaseAgent
from core.state import TeamState


class {class_name}(BaseAgent):
    """Agent: {description}"""
    
    def __init__(self, config_path: str = "config.yaml"):
        super().__init__("{class_name}", config_path)
    
    def execute(self, state: TeamState) -> TeamState:
        """执行 {description} 逻辑"""
        # TODO: 实现 {description} 逻辑
        state["completed_phases"].append(state["current_phase"])
        return state
''',
            )
    
    def _create_streamlit_app(self, base_path: str):
        """创建 Streamlit 应用"""
        self.save_file(
            f"{base_path}/app/__init__.py",
            '"""AI-NATIVE-TEAM Web 应用"""',
        )
        
        self.save_file(
            f"{base_path}/app/main.py",
            '''"""AI-NATIVE-TEAM 主应用入口"""

import streamlit as st

st.set_page_config(
    page_title="AI-NATIVE-TEAM",
    page_icon="🚀",
    layout="wide",
)

st.title("🚀 AI-NATIVE-TEAM")
st.markdown("*AI 作为主力工程师，人类作为 Tech Lead*")

# TODO: 实现完整 UI
st.info("项目初始化中，请等待完整实现...")
''',
        )
        
        self.save_file(
            f"{base_path}/app/components/__init__.py",
            '"""UI 组件模块"""',
        )
        
        self.save_file(
            f"{base_path}/app/pages/__init__.py",
            '"""页面模块"""',
        )
    
    def _init_generic_project(self, state: TeamState):
        """初始化通用项目"""
        project_name = state["project_name"]
        project_path = state["project_path"]
        
        # 解析模块名
        module_name = project_name.replace("-", "_")
        
        # 创建目录结构
        dirs = [
            f"{project_path}/src",
            f"{project_path}/tests",
            f"{project_path}/docs",
        ]
        
        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
        
        # 创建基础文件
        self.save_file(
            f"{project_path}/README.md",
            f"""# {project_name}

项目由 AI-NATIVE-TEAM 生成
创建时间: {datetime.now().isoformat()}
""",
        )
        
        self.save_file(
            f"{project_path}/src/__init__.py",
            f'"""{project_name} 模块"""',
        )
        
        self.save_file(
            f"{project_path}/src/main.py",
            f'''"""{project_name} 主模块"""

def main():
    print("Hello from {project_name}!")


if __name__ == "__main__":
    main()
''',
        )
        
        self.log_decision(
            state=state,
            action=f"项目 {project_name} 初始化完成",
            reasoning="创建标准项目结构",
        )
        
        # 保存项目结构信息到 state
        state["init_artifacts"] = {
            "type": "project_structure",
            "project_name": project_name,
            "project_path": project_path,
            "dirs": dirs,
            "created": datetime.now().isoformat(),
        }