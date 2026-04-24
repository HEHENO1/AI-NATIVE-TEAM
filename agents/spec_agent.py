"""SpecAgent - 需求分析 Agent

通过苏格拉底式问答澄清需求，产出结构化设计规格书
"""

from datetime import datetime

from agents.base import BaseAgent
from core.state import TeamState


class SpecAgent(BaseAgent):
    """需求分析与设计规格 Agent"""
    
    def __init__(self, config_path: str = "config.yaml"):
        super().__init__("SpecAgent", config_path)
    
    def execute(self, state: TeamState) -> TeamState:
        """执行需求分析"""
        raw_req = state.get("raw_requirement", "")
        
        self.log_decision(
            state=state,
            action="开始需求分析",
            reasoning=f"原始需求: {raw_req[:100]}..." if raw_req else "无原始需求，使用默认值",
        )
        
        # 苏格拉底式问答分析（如果 LLM 可用）
        questions = self._generate_questions(raw_req)
        
        # 生成澄清后的需求
        clarified = self._clarify_requirements(raw_req, questions)
        
        # 生成设计规格
        design_spec = self._generate_design_spec(clarified, state)
        
        state["clarified_requirements"] = clarified
        state["design_spec_content"] = design_spec
        
        # 保存产物信息到 state
        state["spec_artifacts"] = {
            "type": "design_spec",
            "title": "设计规格书",
            "content": design_spec,
            "clarified_points": len(clarified),
            "spec_length": len(design_spec),
            "generated_at": datetime.now().isoformat(),
        }
        
        self.log_decision(
            state=state,
            action="设计规格生成完成",
            reasoning=f"生成了 {len(clarified)} 个澄清需求点，规格书长度 {len(design_spec)} 字符",
            artifacts=["design_spec.md"],
        )
        
        # 检查是否需要人工审批
        if state.get("auto_approve"):
            state["design_spec_approved"] = True
            self.log_decision(state=state, action="设计自动批准", reasoning="auto_approve=True")
        else:
            state["pending_approval"] = "spec"
            self.log_decision(state=state, action="待人工审批", reasoning="需要用户确认设计规格")
        
        # 标记阶段完成
        state["completed_phases"].append("spec")
        state["current_phase"] = "plan"
        
        return state
    
    def _generate_questions(self, requirement: str) -> list[str]:
        """生成澄清问题"""
        if not requirement:
            return []
        
        prompt = f"""根据以下需求，生成 3-5 个关键澄清问题：

需求：{requirement}

要求：
- 每个问题聚焦一个维度（目的/约束/成功标准/边界情况）
- 使用多选题格式便于用户回答
- 保持简洁，每个问题不超过 20 字

问题列表："""
        
        try:
            response = self.invoke(prompt)
            
            # 简单解析
            questions = []
            for line in response.split("\n"):
                line = line.strip()
                if line and (line.startswith("-") or line.startswith("Q") or line[0].isdigit()):
                    questions.append(line.lstrip("- Q0123456789. "))
            
            return questions[:5] if questions else []
        except Exception:
            return []
    
    def _clarify_requirements(self, raw_req: str, questions: list[str]) -> list[dict]:
        """澄清需求"""
        clarified = [
            {
                "aspect": "核心目标",
                "detail": raw_req if raw_req else "创建一个可用的项目",
            },
            {
                "aspect": "技术约束",
                "detail": "基于 Python 3.12+，可扩展架构" if not questions else "待用户回答后确定",
            },
            {
                "aspect": "成功标准",
                "detail": "代码可运行、有测试覆盖、有文档说明",
            },
            {
                "aspect": "输出产物",
                "detail": "完整源代码 + 测试 + 文档",
            },
        ]
        return clarified
    
    def _generate_design_spec(self, clarified: list[dict], state: TeamState) -> str:
        """生成设计规格书"""
        project_name = state.get("project_name", "project")
        
        spec_content = f"""# 设计规格书

**项目**: {project_name}
**生成时间**: {datetime.now().strftime("%Y-%m-%d %H:%M")}

---

## 1. 项目概述

{project_name} 是由 AI-NATIVE-TEAM 生成的软件开发项目。

## 2. 需求澄清

| 维度 | 描述 |
|------|------|
"""
        for item in clarified:
            spec_content += f"| {item['aspect']} | {item['detail']} |\n"
        
        spec_content += f"""
## 3. 技术方案

### 3.1 技术栈
- **语言**: Python 3.12+
- **框架**: 基于标准库，最小依赖
- **测试**: pytest

### 3.2 项目结构
```
{project_name}/
├── src/
│   └── {project_name.replace('-', '_')}/
│       ├── __init__.py
│       └── main.py
├── tests/
│   └── test_main.py
├── docs/
│   └── README.md
├── pyproject.toml
└── README.md
```

### 3.3 核心模块

#### main.py
主入口模块，提供基础功能实现。

## 4. 验收标准

- [ ] 代码可运行
- [ ] 单元测试通过
- [ ] 文档完整
- [ ] 可部署到目标环境

## 5. 后续计划

详细实施计划由 PlanAgent 生成。

---

*由 AI-NATIVE-TEAM SpecAgent 自动生成*
"""
        
        return spec_content