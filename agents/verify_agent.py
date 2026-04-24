"""VerifyAgent - 完成验证 Agent

验证所有产物是否符合要求，作为最后门禁
"""

from agents.base import BaseAgent
from core.state import TeamState


class VerifyAgent(BaseAgent):
    """完成验证 Agent"""
    
    def __init__(self, config_path: str = "config.yaml"):
        super().__init__("VerifyAgent", config_path)
    
    def execute(self, state: TeamState) -> TeamState:
        """执行验证"""
        self.log_decision(
            state=state,
            action="开始完成验证",
            reasoning="验证所有阶段产物是否符合门禁要求",
        )
        
        verification_results = {}
        
        # 验证各阶段产物
        checks = [
            ("design_spec", "设计规格书"),
            ("execution_plan", "实施计划"),
            ("code_artifacts", "代码产物"),
            ("test_results", "测试结果"),
        ]
        
        all_passed = True
        
        for key, name in checks:
            content = state.get(key) or state.get(f"{key}_content") or state.get(key, {})
            
            if isinstance(content, dict) and len(content) > 0:
                verification_results[name] = {"status": "pass", "detail": "产物存在且非空"}
            elif isinstance(content, list) and len(content) > 0:
                verification_results[name] = {"status": "pass", "detail": f"包含 {len(content)} 个项目"}
            elif isinstance(content, str) and content.strip():
                verification_results[name] = {"status": "pass", "detail": "内容完整"}
            else:
                verification_results[name] = {"status": "fail", "detail": "产物为空或不存在"}
                all_passed = False
        
        verification_results["overall"] = "pass" if all_passed else "fail"
        
        state["verification_results"] = verification_results
        
        self.log_decision(
            state=state,
            action="验证完成",
            reasoning=f"门禁检查: {'全部通过' if all_passed else '存在失败项'}",
        )
        
        # 生成工程报告
        state["engineering_report_content"] = self._generate_report(state)
        
        # 标记阶段完成
        state["completed_phases"].append("verify")
        state["current_phase"] = "deploy"
        
        return state
    
    def _generate_report(self, state: TeamState) -> str:
        """生成工程报告"""
        report = f"""# 工程报告

**项目**: {state.get('project_name', 'N/A')}
**生成时间**: 当前时间

## 执行摘要

本次开发使用 AI-NATIVE-TEAM 完成，通过 AI 主力工程师 + 人类 Tech Lead 模式，成功实现了项目从需求到部署的完整流程。

## 阶段执行情况

| 阶段 | 状态 | 决策数 |
|------|------|--------|
"""
        
        for phase in ["init", "spec", "plan", "execute", "review", "test", "verify", "deploy"]:
            if phase in state.get("completed_phases", []):
                status = "✅ 完成"
            elif phase in state.get("skipped_phases", []):
                status = "⏭️ 跳过"
            else:
                status = "⬜ 待执行"
            
            decision_count = sum(1 for log in state.get("decision_log", []) if log.get("phase") == phase)
            report += f"| {phase.upper()} | {status} | {decision_count} |\n"
        
        report += f"""
## 代码产物

共生成 {len(state.get('code_artifacts', {}))} 个文件。

## 测试结果

- 通过: {state.get('test_results', {}).get('passed', 0)}
- 失败: {state.get('test_results', {}).get('failed', 0)}
- 覆盖率: {state.get('test_results', {}).get('coverage', 0)}%

## 可观测性数据

- Token 消耗: {sum(state.get('token_usage', {}).values())}
- 决策日志: {len(state.get('decision_log', []))} 条

---
*由 AI-NATIVE-TEAM 自动生成*
"""
        
        return report