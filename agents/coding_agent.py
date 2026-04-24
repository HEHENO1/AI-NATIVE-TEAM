"""CodingAgent - 代码执行 Agent

负责实际代码开发，通过 LLM 生成高质量代码
"""

from datetime import datetime
from pathlib import Path

from agents.base import BaseAgent
from core.state import TeamState


# 默认的项目脚手架模板
DEFAULT_TEMPLATE = {
    "python": {
        "pyproject.toml": '''[project]
name = "{project_name}"
version = "0.1.0"
description = "{description}"
requires-python = ">=3.12"
dependencies = []

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
''',
        "src/__init__.py": '"""{module_name} module"""',
        "src/main.py": '''"""Main module"""

def main():
    print("Hello from {project_name}!")


if __name__ == "__main__":
    main()
''',
        "tests/test_main.py": '''"""Tests for main module"""

def test_main():
    assert True
''',
        "README.md": '''# {project_name}

{description}

## Quick Start

```bash
pip install -e .
python -m {module_name}
```
''',
    },
    "javascript": {
        "package.json": '''{{
  "name": "{project_name}",
  "version": "0.1.0",
  "description": "{description}",
  "main": "src/index.js",
  "scripts": {{
    "start": "node src/index.js"
  }}
}}
''',
        "src/index.js": '''console.log("Hello from {project_name}!");
''',
    },
}


class CodingAgent(BaseAgent):
    """代码执行 Agent"""
    
    def __init__(self, config_path: str = "config.yaml"):
        super().__init__("CodingAgent", config_path)
        self._llm_available = self._check_llm()
    
    def _check_llm(self) -> bool:
        """检查 LLM 是否可用"""
        try:
            # 简单测试 LLM 是否可用
            self.invoke("Say 'LLM OK' in exactly those words")
            return True
        except Exception:
            return False
    
    def execute(self, state: TeamState) -> TeamState:
        """执行代码开发"""
        plan = state.get("execution_plan", [])
        project_name = state.get("project_name", "project")
        requirements = state.get("raw_requirement", "") or state.get("clarified_requirements", [])
        base_path = state.get("project_path", "./output")
        
        self.log_decision(
            state=state,
            action="开始代码执行",
            reasoning=f"将执行 {len(plan)} 个任务，LLM 可用: {self._llm_available}",
        )
        
        code_artifacts = {}
        
        # 如果有实施计划，按计划执行
        if plan:
            for task in plan:
                if task.get("phase") in ["init", "execute"]:
                    code = self._generate_code_from_task(task, state)
                    for filepath, content in code.items():
                        code_artifacts[filepath] = content
                        self.save_file(filepath, content)
        else:
            # 没有计划，根据需求直接生成
            code_artifacts = self._generate_from_requirements(
                project_name, requirements, base_path, state
            )
        
        state["code_artifacts"] = code_artifacts
        
        # 保存产物信息到 state
        state["code_artifacts_info"] = {
            "type": "code_files",
            "title": "代码文件",
            "files": list(code_artifacts.keys()),
            "file_count": len(code_artifacts),
            "generated_at": datetime.now().isoformat(),
        }
        
        self.log_decision(
            state=state,
            action="代码生成完成",
            reasoning=f"生成了 {len(code_artifacts)} 个文件",
            artifacts=list(code_artifacts.keys()),
        )
        
        # 标记阶段完成
        state["completed_phases"].append("execute")
        state["current_phase"] = "review"
        
        return state
    
    def _generate_code_from_task(self, task: dict, state: TeamState) -> dict[str, str]:
        """根据任务生成代码"""
        task_name = task.get("task", "")
        base_path = state.get("project_path", "./output")
        
        if self._llm_available:
            return self._generate_with_llm(task_name, base_path, state)
        else:
            return self._generate_with_template(task_name, base_path, state)
    
    def _generate_with_llm(self, task_name: str, base_path: str, state: TeamState) -> dict[str, str]:
        """使用 LLM 生成代码"""
        project_name = state.get("project_name", "project")
        requirements = state.get("raw_requirement", "")
        
        prompt = f"""你是一个 Python 专家。根据以下任务生成代码文件。

项目: {project_name}
任务: {task_name}
需求: {requirements}

请生成完整的、可运行的 Python 代码文件。

要求:
1. 文件路径格式: 相对于项目根目录，如 "src/main.py"
2. 代码必须完整可运行
3. 包含必要的文档字符串
4. 遵循 PEP 8 规范

输出格式:
每个文件格式如下:
---FILE: src/main.py---
文件内容
---END---

请生成所有必要的文件:"""

        try:
            response = self.invoke(prompt)
            
            # 解析 LLM 输出
            files = self._parse_llm_output(response)
            
            # 添加项目路径前缀
            result = {}
            for filepath, content in files.items():
                result[f"{base_path}/{filepath}"] = content
            
            return result
        except Exception as e:
            self.log_decision(
                state=state,
                action="LLM 生成失败，回退到模板生成",
                reasoning=str(e),
            )
            return self._generate_with_template(task_name, base_path, state)
    
    def _parse_llm_output(self, output: str) -> dict[str, str]:
        """解析 LLM 输出，提取文件内容"""
        files = {}
        
        current_file = None
        current_content = []
        in_content = False
        
        for line in output.split("\n"):
            if line.startswith("---FILE:"):
                # 保存上一个文件
                if current_file and current_content:
                    files[current_file] = "\n".join(current_content).strip()
                
                # 开始新文件
                current_file = line.replace("---FILE:", "").strip()
                current_content = []
                in_content = True
            elif line.startswith("---END---"):
                # 结束当前文件
                if current_file and current_content:
                    files[current_file] = "\n".join(current_content).strip()
                current_file = None
                current_content = []
                in_content = False
            elif in_content and current_file:
                current_content.append(line)
        
        # 保存最后一个文件
        if current_file and current_content:
            files[current_file] = "\n".join(current_content).strip()
        
        return files
    
    def _generate_with_template(self, task_name: str, base_path: str, state: TeamState) -> dict[str, str]:
        """使用模板生成代码（无 LLM 时）"""
        project_name = state.get("project_name", "project")
        module_name = project_name.replace("-", "_")
        
        files = {}
        
        # 使用 Python 模板
        template = DEFAULT_TEMPLATE.get("python", {})
        
        for filepath, template_content in template.items():
            content = template_content.format(
                project_name=project_name,
                module_name=module_name,
                description=f"Generated by AI-NATIVE-TEAM for task: {task_name}",
            )
            files[f"{base_path}/{filepath}"] = content
        
        return files
    
    def _generate_from_requirements(
        self, project_name: str, requirements, base_path: str, state: TeamState
    ) -> dict[str, str]:
        """根据需求直接生成代码"""
        requirements_text = requirements if isinstance(requirements, str) else str(requirements)
        
        if self._llm_available:
            prompt = f"""你是一个全栈开发者。根据以下需求生成完整的项目代码。

项目名称: {project_name}
需求描述: {requirements_text}

请生成完整的、可运行的项目文件。

输出格式:
每个文件格式如下:
---FILE: 相对于项目根目录的路径---
文件内容
---END---

必须包含:
1. pyproject.toml - 项目配置
2. src/__init__.py
3. src/main.py - 主入口
4. tests/test_main.py - 测试文件
5. README.md - 说明文档

请生成所有必要的文件:"""
            
            try:
                response = self.invoke(prompt)
                files = self._parse_llm_output(response)
                
                # 添加项目路径前缀
                result = {}
                for filepath, content in files.items():
                    result[f"{base_path}/{filepath}"] = content
                
                return result
            except Exception as e:
                self.log_decision(state=state, action="LLM 调用失败", reasoning=str(e))
        
        # 回退到模板
        module_name = project_name.replace("-", "_")
        template = DEFAULT_TEMPLATE.get("python", {})
        
        files = {}
        for filepath, template_content in template.items():
            content = template_content.format(
                project_name=project_name,
                module_name=module_name,
                description=requirements_text[:200],
            )
            files[f"{base_path}/{filepath}"] = content
        
        return files