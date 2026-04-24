"""PlanAgent - 计划编写 Agent

将设计规格转化为精确可执行的分步计划
"""

from datetime import datetime

from agents.base import BaseAgent
from core.state import TeamState


class PlanAgent(BaseAgent):
    """计划编写 Agent"""
    
    def __init__(self, config_path: str = "config.yaml"):
        super().__init__("PlanAgent", config_path)
    
    def execute(self, state: TeamState) -> TeamState:
        """执行计划编写"""
        design_spec = state.get("design_spec_content", "")
        project_name = state.get("project_name", "project")
        base_path = state.get("project_path", "./output")
        
        self.log_decision(
            state=state,
            action="开始计划编写",
            reasoning=f"基于设计规格生成实施计划",
        )
        
        # 生成实施计划
        plan = self._generate_execution_plan(design_spec, state)
        
        state["execution_plan"] = plan
        
        # 生成计划文档
        plan_doc = self._generate_plan_document(plan, project_name)
        
        # 保存产物信息到 state
        state["plan_artifacts"] = {
            "type": "execution_plan",
            "title": "实施计划",
            "content": plan_doc,
            "tasks": plan,
            "task_count": len(plan),
            "total_duration": sum(t.get('duration_minutes', 0) for t in plan),
            "generated_at": datetime.now().isoformat(),
        }
        
        # 保存计划文档
        self.save_file(f"{base_path}/docs/plans/plan.md", plan_doc)
        
        # 检查是否需要人工审批
        if state.get("auto_approve"):
            state["plan_approved"] = True
            self.log_decision(state=state, action="计划自动批准", reasoning="auto_approve=True")
        else:
            state["pending_approval"] = "plan"
        
        # 标记阶段完成
        state["completed_phases"].append("plan")
        state["current_phase"] = "execute"
        
        return state
    
    def _generate_execution_plan(self, design_spec: str, state: TeamState) -> list[dict]:
        """生成实施计划"""
        project_name = state.get("project_name", "project")
        
        # 基础计划模板
        base_plan = [
            {
                "id": 1,
                "phase": "execute",
                "task": "创建项目目录结构",
                "duration_minutes": 1,
                "description": "创建 src/, tests/, docs/ 等目录",
            },
            {
                "id": 2,
                "phase": "execute",
                "task": "实现核心功能模块",
                "duration_minutes": 5,
                "description": "根据设计规格实现主要功能代码",
            },
            {
                "id": 3,
                "phase": "execute",
                "task": "编写单元测试",
                "duration_minutes": 3,
                "description": "为核心功能编写 pytest 测试用例",
            },
            {
                "id": 4,
                "phase": "execute",
                "task": "完善文档",
                "duration_minutes": 2,
                "description": "编写 README 和代码注释",
            },
            {
                "id": 5,
                "phase": "execute",
                "task": "配置项目元数据",
                "duration_minutes": 1,
                "description": "完善 pyproject.toml 等配置文件",
            },
        ]
        
        # 如果有 LLM，尝试生成更智能的计划
        if self._llm_available():
            try:
                enhanced_plan = self._enhance_plan_with_llm(base_plan, state)
                if enhanced_plan:
                    return enhanced_plan
            except Exception:
                pass
        
        return base_plan
    
    def _llm_available(self) -> bool:
        """检查 LLM 是否可用"""
        try:
            self.invoke("OK")
            return True
        except Exception:
            return False
    
    def _enhance_plan_with_llm(self, base_plan: list[dict], state: TeamState) -> list[dict]:
        """使用 LLM 增强计划"""
        prompt = f"""根据以下项目信息，优化实施计划：

项目: {state.get('project_name')}
需求: {state.get('raw_requirement', 'N/A')}

基础计划:
{base_plan}

请分析并优化计划，添加更具体的实现细节。

输出格式（JSON数组）:
[
  {{"id": 1, "phase": "execute", "task": "任务名", "duration_minutes": X, "description": "描述"}}
]
"""
        
        response = self.invoke(prompt)
        
        # 简单解析（实际应用中需要 JSON 解析）
        return base_plan  # 暂时返回基础计划
    
    def _generate_plan_document(self, plan: list[dict], project_name: str) -> str:
        """生成计划文档"""
        doc = f"""# 实施计划

**项目**: {project_name}
**生成时间**: {datetime.now().strftime("%Y-%m-%d %H:%M")}
**总任务数**: {len(plan)}
**预计总耗时**: {sum(t.get('duration_minutes', 0) for t in plan)} 分钟

---

## 任务列表

| # | 任务 | 阶段 | 预计耗时 |
|---|------|------|----------|
"""
        for task in plan:
            doc += f"| {task['id']} | {task['task']} | {task['phase']} | {task.get('duration_minutes', 0)}分钟 |\n"
        
        doc += """
---

## 任务详情

"""
        for task in plan:
            doc += f"### {task['id']}. {task['task']}\n\n"
            doc += f"**阶段**: {task['phase']}\n\n"
            doc += f"**预计耗时**: {task.get('duration_minutes', 0)} 分钟\n\n"
            doc += f"{task.get('description', '')}\n\n---\n\n"
        
        doc += """
*由 AI-NATIVE-TEAM PlanAgent 自动生成*
"""
        
        return doc