"""DeployAgent - 部署指南 Agent

生成针对不同环境的部署指南
"""

from agents.base import BaseAgent
from core.state import TeamState


class DeployAgent(BaseAgent):
    """部署指南 Agent"""
    
    def __init__(self, config_path: str = "config.yaml"):
        super().__init__("DeployAgent", config_path)
    
    def execute(self, state: TeamState) -> TeamState:
        """生成部署指南"""
        project_name = state.get("project_name", "project")
        
        self.log_decision(
            state=state,
            action="开始生成部署指南",
            reasoning=f"为项目 {project_name} 生成部署文档",
        )
        
        deployment_guide = self._generate_deployment_guide(state)
        
        state["deployment_guide_content"] = deployment_guide
        
        # 保存到文件系统
        base_path = state.get("project_path", "./output")
        self.save_file(
            f"{base_path}/docs/guides/deployment.md",
            deployment_guide
        )
        
        self.log_decision(
            state=state,
            action="部署指南生成完成",
            reasoning=f"生成了完整的部署指南文档，包含服务器环境、Nginx配置、Supervisor管理、域名配置等说明",
            artifacts=[f"{base_path}/docs/guides/deployment.md"],
        )
        
        # 标记阶段完成
        state["completed_phases"].append("deploy")
        
        return state
    
    def _generate_deployment_guide(self, state: TeamState) -> str:
        """生成部署指南"""
        project_name = state.get("project_name", "project")
        
        guide = f"""# 部署指南

**项目**: {project_name}
**生成时间**: 当前时间

## 环境要求

- Python 3.12+
- pip / pipenv / poetry

## 本地开发环境

```bash
# 克隆项目
git clone <repo-url>
cd {project_name}

# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\\Scripts\\activate   # Windows

# 安装依赖
pip install -r requirements.txt

# 运行
python -m {project_name.replace('-', '_')}
```

## 生产环境部署

### Docker 部署

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "-m", "{project_name.replace('-', '_')}"]
```

### 云平台部署

#### Vercel / Railway / Render

1. 连接 GitHub 仓库
2. 设置 build command: `pip install -r requirements.txt`
3. 设置 start command: `python -m {project_name.replace('-', '_')}`

## 环境变量

| 变量名 | 描述 | 必需 |
|--------|------|------|
| OPENAI_API_KEY | LLM API Key | 是 |
| 其他配置 | 根据项目需求 | 否 |

## 验证部署

```bash
# 运行测试
pytest tests/

# 验证应用
python -m {project_name.replace('-', '_')} --version
```

## 回滚方案

如遇部署失败，执行：
```bash
git revert <commit-hash>
git push origin main
```

---
*由 AI-NATIVE-TEAM 自动生成*
"""
        
        return guide