"""
LangGraph StateGraph 编排

定义完整的工作流状态机，包含：
- 所有 Phase 节点
- 条件路由
- Human Gate 处理
"""

from typing import Literal

from langgraph.graph import StateGraph, END

from core.state import TeamState, ALL_PHASES, PHASE_SKIP_CONFIG
from agents.init_agent import InitAgent
from agents.spec_agent import SpecAgent
from agents.plan_agent import PlanAgent
from agents.coding_agent import CodingAgent
from agents.review_agent import ReviewAgent
from agents.test_agent import TestAgent
from agents.verify_agent import VerifyAgent
from agents.deploy_agent import DeployAgent


def create_workflow_graph(config_path: str = "config.yaml"):
    """创建完整的工作流图"""
    
    # 创建状态图
    workflow = StateGraph(TeamState)
    
    # 添加所有 Phase 节点
    def _add_phase_nodes(workflow):
        """添加所有阶段的节点"""
        
        # Init Phase
        def init_node(state: TeamState) -> TeamState:
            agent = InitAgent(config_path)
            return agent.execute(state)
        
        # Spec Phase
        def spec_node(state: TeamState) -> TeamState:
            agent = SpecAgent(config_path)
            return agent.execute(state)
        
        # Plan Phase
        def plan_node(state: TeamState) -> TeamState:
            agent = PlanAgent(config_path)
            return agent.execute(state)
        
        # Execute Phase
        def execute_node(state: TeamState) -> TeamState:
            agent = CodingAgent(config_path)
            return agent.execute(state)
        
        # Review Phase
        def review_node(state: TeamState) -> TeamState:
            agent = ReviewAgent(config_path)
            return agent.execute(state)
        
        # Test Phase
        def test_node(state: TeamState) -> TeamState:
            agent = TestAgent(config_path)
            return agent.execute(state)
        
        # Verify Phase
        def verify_node(state: TeamState) -> TeamState:
            agent = VerifyAgent(config_path)
            return agent.execute(state)
        
        # Deploy Phase
        def deploy_node(state: TeamState) -> TeamState:
            agent = DeployAgent(config_path)
            return agent.execute(state)
        
        # Human Gate 节点
        def human_gate_node(state: TeamState) -> TeamState:
            """人工审批关卡"""
            if state.get("auto_approve", False):
                state["human_approved"] = True
            # 否则等待人工审批
            return state
        
        # 添加节点
        workflow.add_node("init", init_node)
        workflow.add_node("spec", spec_node)
        workflow.add_node("plan", plan_node)
        workflow.add_node("execute", execute_node)
        workflow.add_node("review", review_node)
        workflow.add_node("test", test_node)
        workflow.add_node("verify", verify_node)
        workflow.add_node("deploy", deploy_node)
        workflow.add_node("human_gate", human_gate_node)
        
        return workflow
    
    workflow = _add_phase_nodes(workflow)
    
    # 设置入口点
    workflow.set_entry_point("init")
    
    # 定义路由函数
    def phase_route(state: TeamState) -> str:
        """根据当前状态决定下一个节点"""
        
        # 如果有错误且重试次数超限，停止
        if state.get("error") and state.get("retry_count", 0) >= 3:
            return END
        
        # 如果有待审批项，进入人工关卡
        if state.get("pending_approval"):
            return "human_gate"
        
        current = state["current_phase"]
        
        # 获取下一个阶段
        phase_order = ["init", "spec", "plan", "execute", "review", "test", "verify", "deploy"]
        
        if current not in phase_order:
            return END
        
        current_idx = phase_order.index(current)
        
        # 如果是最后一个阶段，结束
        if current_idx >= len(phase_order) - 1:
            return END
        
        # 获取下一个阶段
        next_phase = phase_order[current_idx + 1]
        
        # 检查是否应该跳过
        if state["workflow_mode"] == "selective":
            if next_phase in PHASE_SKIP_CONFIG:
                if not PHASE_SKIP_CONFIG[next_phase]["can_skip"]:
                    return next_phase
                # 可跳过但需要人工审批
                if state.get("auto_approve"):
                    # 自动批准，跳过
                    state["skipped_phases"].append(next_phase)
                    # 递归获取下一个
                    return phase_route(state)
                else:
                    # 需要人工确认
                    state["pending_approval"] = next_phase
                    return "human_gate"
        
        return next_phase
    
    def human_gate_route(state: TeamState) -> str:
        """人工关卡后的路由"""
        if state.get("human_approved"):
            # 批准后继续执行待审批的阶段
            pending = state.get("pending_approval")
            state["pending_approval"] = None
            return pending
        else:
            # 未批准，结束或返回
            return END
    
    def after_phase_route(state: TeamState) -> str:
        """阶段完成后的路由"""
        # 如果有错误，返回 END
        if state.get("error"):
            return END
        
        return phase_route(state)
    
    # 添加边
    workflow.add_conditional_edges(
        "init",
        after_phase_route,
        {
            "spec": "spec",
            "plan": "plan",
            "execute": "execute",
            "review": "review",
            "test": "test",
            "verify": "verify",
            "deploy": "deploy",
            END: END,
        }
    )
    
    workflow.add_conditional_edges(
        "spec",
        after_phase_route,
        {
            "plan": "plan",
            "execute": "execute",
            "review": "review",
            "test": "test",
            "verify": "verify",
            "deploy": "deploy",
            END: END,
        }
    )
    
    workflow.add_conditional_edges(
        "plan",
        after_phase_route,
        {
            "execute": "execute",
            "review": "review",
            "test": "test",
            "verify": "verify",
            "deploy": "deploy",
            END: END,
        }
    )
    
    workflow.add_conditional_edges(
        "execute",
        after_phase_route,
        {
            "review": "review",
            "test": "test",
            "verify": "verify",
            "deploy": "deploy",
            END: END,
        }
    )
    
    workflow.add_conditional_edges(
        "review",
        after_phase_route,
        {
            "test": "test",
            "verify": "verify",
            "deploy": "deploy",
            END: END,
        }
    )
    
    workflow.add_conditional_edges(
        "test",
        after_phase_route,
        {
            "verify": "verify",
            "deploy": "deploy",
            END: END,
        }
    )
    
    workflow.add_conditional_edges(
        "verify",
        after_phase_route,
        {
            "deploy": "deploy",
            END: END,
        }
    )
    
    workflow.add_conditional_edges(
        "deploy",
        lambda _: END,
        {END: END}
    )
    
    # Human Gate 边
    workflow.add_conditional_edges(
        "human_gate",
        human_gate_route,
        {
            "init": "init",
            "spec": "spec",
            "plan": "plan",
            "execute": "execute",
            "review": "review",
            "test": "test",
            "verify": "verify",
            "deploy": "deploy",
            END: END,
        }
    )
    
    return workflow.compile()


def run_workflow(
    project_name: str,
    project_path: str,
    config_path: str = "config.yaml",
    workflow_mode: str = "selective",
    auto_approve: bool = True,
    requirements: str = "",
) -> TeamState:
    """运行完整工作流"""
    
    from core.state import create_initial_state
    
    # 创建初始状态
    state = create_initial_state(
        project_name=project_name,
        project_path=project_path,
        workflow_mode=workflow_mode,
        auto_approve=auto_approve,
    )
    
    # 设置原始需求
    if requirements:
        state["raw_requirement"] = requirements
    
    # 创建工作流图
    workflow = create_workflow_graph(config_path)
    
    # 执行工作流
    final_state = workflow.invoke(state)
    
    return final_state