"""
Agent 基类

所有 Agent 的父类，提供通用功能：
- LLM 调用封装
- 决策日志记录
- Token 使用统计
- 文件操作辅助
"""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from core.llm_config import LLMWrapper, load_config
from core.state import TeamState, DecisionLogEntry


class BaseAgent:
    """Agent 基类"""
    
    def __init__(self, name: str, config_path: str = None):
        self.name = name
        # 使用项目根目录的绝对路径
        if config_path is None:
            project_root = Path(__file__).parent.parent
            config_path = str(project_root / "config.yaml")
        self.config = load_config(config_path)
        self.llm = LLMWrapper(self.config)
        self.config_path = config_path
    
    def log_decision(
        self,
        state: TeamState,
        action: str,
        reasoning: str,
        artifacts: list[str] = None,
    ):
        """记录决策日志"""
        entry = DecisionLogEntry(
            phase=state["current_phase"],
            action=action,
            reasoning=reasoning,
            timestamp=datetime.now().isoformat(),
            artifacts=artifacts or [],
        )
        state["decision_log"].append(entry.to_dict())
    
    def track_token(self, state: TeamState, tokens: int):
        """跟踪 Token 使用"""
        phase = state["current_phase"]
        if phase not in state["token_usage"]:
            state["token_usage"][phase] = 0
        state["token_usage"][phase] += tokens
    
    def ensure_dir(self, path: str):
        """确保目录存在"""
        Path(path).mkdir(parents=True, exist_ok=True)
    
    def save_file(self, path: str, content: str):
        """保存文件"""
        self.ensure_dir(os.path.dirname(path))
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    
    def read_file(self, path: str) -> str:
        """读取文件"""
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    
    def invoke(self, prompt: str) -> str:
        """调用 LLM"""
        return self.llm.invoke(prompt)
    
    def invoke_with_context(
        self,
        system_prompt: str,
        user_prompt: str,
        state: TeamState,
    ) -> str:
        """带上下文的 LLM 调用"""
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        response = self.llm.invoke_messages(messages)
        
        # 记录决策
        self.log_decision(
            state=state,
            action=f"{self.name} 处理请求",
            reasoning=f"输入长度: {len(user_prompt)} tokens",
        )
        
        return response
    
    def execute(self, state: TeamState) -> TeamState:
        """执行 Agent 逻辑，子类必须实现"""
        raise NotImplementedError(f"{self.name} must implement execute()")