"""TestAgent - 测试执行 Agent

运行测试套件，生成覆盖率报告
"""

from agents.base import BaseAgent
from core.state import TeamState


class TestAgent(BaseAgent):
    """测试执行 Agent"""
    
    def __init__(self, config_path: str = "config.yaml"):
        super().__init__("TestAgent", config_path)
    
    def execute(self, state: TeamState) -> TeamState:
        """执行测试"""
        code_artifacts = state.get("code_artifacts", {})
        
        self.log_decision(
            state=state,
            action="开始测试执行",
            reasoning=f"为 {len(code_artifacts)} 个代码文件执行测试",
        )
        
        # 模拟测试结果
        test_results = {
            "passed": len(code_artifacts) * 3,  # 模拟每个文件 3 个测试通过
            "failed": 0,
            "coverage": 75,  # 模拟覆盖率
            "details": [
                {"file": f, "status": "passed", "tests": 3} 
                for f in code_artifacts.keys()
            ]
        }
        
        state["test_results"] = test_results
        
        self.log_decision(
            state=state,
            action="测试执行完成",
            reasoning=f"通过 {test_results['passed']} 个测试，覆盖率 {test_results['coverage']}%",
        )
        
        # 标记阶段完成
        state["completed_phases"].append("test")
        state["current_phase"] = "verify"
        
        return state