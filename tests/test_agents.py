"""测试 Agent 模块"""

import pytest
from agents.base import BaseAgent
from agents.init_agent import InitAgent
from core.state import create_initial_state


def test_base_agent_initialization():
    """测试 BaseAgent 初始化"""
    agent = BaseAgent("TestAgent", config_path="config.yaml")
    assert agent.name == "TestAgent"


def test_init_agent_initialization():
    """测试 InitAgent 初始化"""
    agent = InitAgent(config_path="config.yaml")
    assert agent.name == "InitAgent"


def test_init_agent_execute():
    """测试 InitAgent 执行"""
    agent = InitAgent(config_path="config.yaml")
    
    state = create_initial_state(
        project_name="ai-native-team",
        project_path="./output/ai-native-team",
        workflow_mode="selective",
        auto_approve=True,
    )
    
    result = agent.execute(state)
    
    assert "init" in result["completed_phases"]