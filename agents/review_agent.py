"""ReviewAgent - 代码检视 Agent

自动执行代码 Review，生成问题报告和修复建议
"""

from agents.base import BaseAgent
from core.state import TeamState


class ReviewAgent(BaseAgent):
    """代码检视 Agent"""
    
    def __init__(self, config_path: str = "config.yaml"):
        super().__init__("ReviewAgent", config_path)
    
    def execute(self, state: TeamState) -> TeamState:
        """执行代码检视"""
        code_artifacts = state.get("code_artifacts", {})
        
        self.log_decision(
            state=state,
            action="开始代码检视",
            reasoning=f"检视 {len(code_artifacts)} 个代码文件",
        )
        
        review_results = {}
        
        # 对每个文件进行检视
        for filepath, content in code_artifacts.items():
            issues = self._review_file(filepath, content)
            if issues:
                review_results[filepath] = issues
        
        state["review_results"] = review_results
        
        self.log_decision(
            state=state,
            action="代码检视完成",
            reasoning=f"发现 {sum(len(v) for v in review_results.values())} 个问题",
        )
        
        # 标记阶段完成
        state["completed_phases"].append("review")
        state["current_phase"] = "test"
        
        return state
    
    def _review_file(self, filepath: str, content: str) -> list[str]:
        """检视单个文件"""
        issues = []
        
        # 简单的静态检查
        lines = content.split("\n")
        
        # 检查文件是否有内容
        if not content.strip():
            issues.append("文件内容为空")
        
        # 检查是否有 TODO
        for i, line in enumerate(lines, 1):
            if "TODO" in line:
                issues.append(f"第 {i} 行: 发现未完成的 TODO")
            if len(line) > 120:
                issues.append(f"第 {i} 行: 行长度超过 120 字符")
        
        # 检查是否有明显的语法问题
        if content.count("{") != content.count("}"):
            issues.append("大括号数量不匹配")
        
        return issues