"""测试 core 模块"""

import pytest
from core.state import (
    TeamState,
    create_initial_state,
    ALL_PHASES,
    PHASE_SKIP_CONFIG,
)


def test_all_phases_defined():
    """测试所有阶段是否定义"""
    assert len(ALL_PHASES) == 8
    assert "init" in ALL_PHASES
    assert "execute" in ALL_PHASES
    assert "deploy" in ALL_PHASES


def test_phase_skip_config():
    """测试阶段跳过配置"""
    assert PHASE_SKIP_CONFIG["init"]["can_skip"] is True
    assert PHASE_SKIP_CONFIG["execute"]["can_skip"] is False
    assert PHASE_SKIP_CONFIG["verify"]["can_skip"] is False


def test_create_initial_state():
    """测试创建初始状态"""
    state = create_initial_state(
        project_name="test-project",
        project_path="./output/test",
        workflow_mode="selective",
        auto_approve=True,
    )
    
    assert state["project_name"] == "test-project"
    assert state["project_path"] == "./output/test"
    assert state["workflow_mode"] == "selective"
    assert state["auto_approve"] is True
    assert state["current_phase"] == "init"
    assert state["completed_phases"] == []


def test_state_is_typeddict():
    """测试状态是 TypedDict"""
    state: TeamState = {
        "project_name": "test",
        "project_path": "./",
        "workflow_mode": "full",
        "raw_requirement": "",
        "clarified_requirements": [],
        "design_spec_content": "",
        "design_spec_approved": False,
        "execution_plan": [],
        "plan_approved": False,
        "code_artifacts": {},
        "review_results": {},
        "test_results": {},
        "verification_results": {},
        "engineering_report_content": "",
        "deployment_guide_content": "",
        "current_phase": "init",
        "completed_phases": [],
        "skipped_phases": [],
        "pending_approval": None,
        "human_approved": False,
        "auto_approve": True,
        "decision_log": [],
        "token_usage": {},
        "phase_timings": {},
        "error": None,
        "retry_count": 0,
    }
    
    assert state["project_name"] == "test"