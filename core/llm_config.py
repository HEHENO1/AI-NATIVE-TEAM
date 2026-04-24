"""
LLM 配置管理

提供统一的 LLM 调用接口，支持多种后端配置
"""

import os
from pathlib import Path
from typing import Literal, Optional
from dataclasses import dataclass

import yaml


def _load_dotenv():
    """自动加载 .env 文件（如果存在）"""
    env_path = Path("config.yaml").parent / ".env"
    if not env_path.exists():
        env_path = Path(__file__).parent.parent / ".env"
    if not env_path.exists():
        return
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic


@dataclass
class LLMConfig:
    """LLM 配置"""
    provider: str = "openai"
    model: str = "gpt-4o"
    api_key_env: str = "OPENAI_API_KEY"
    base_url: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 4096
    
    # 降级配置
    fallback_enabled: bool = False
    fallback_provider: Optional[str] = None
    fallback_model: Optional[str] = None
    fallback_api_key_env: Optional[str] = None


def load_config(config_path: str = "config.yaml") -> LLMConfig:
    """从 YAML 文件加载配置"""
    _load_dotenv()  # 优先加载 .env
    with open(config_path, "r", encoding="utf-8") as f:
        config_data = yaml.safe_load(f)
    
    llm_config = config_data.get("llm", {})
    
    fallback = llm_config.get("fallback", {})
    
    return LLMConfig(
        provider=llm_config.get("provider", "openai"),
        model=llm_config.get("model", "gpt-4o"),
        api_key_env=llm_config.get("api_key_env", "OPENAI_API_KEY"),
        base_url=llm_config.get("base_url"),
        temperature=llm_config.get("temperature", 0.7),
        max_tokens=llm_config.get("max_tokens", 4096),
        fallback_enabled=fallback.get("enabled", False),
        fallback_provider=fallback.get("provider"),
        fallback_model=fallback.get("model"),
        fallback_api_key_env=fallback.get("api_key_env"),
    )


def create_llm(config: LLMConfig, use_fallback: bool = False):
    """创建 LLM 实例"""
    if use_fallback and config.fallback_enabled:
        provider = config.fallback_provider
        model = config.fallback_model
        api_key_env = config.fallback_api_key_env
    else:
        provider = config.provider
        model = config.model
        api_key_env = config.api_key_env
    
    api_key = os.environ.get(api_key_env, "")
    
    if provider in ("openai", "zhipu", "deepseek", "local"):
        return ChatOpenAI(
            model=model,
            api_key=api_key,
            base_url=config.base_url,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
        )
    elif provider == "anthropic":
        return ChatAnthropic(
            model=model,
            api_key=api_key,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
        )
    else:
        raise ValueError(f"Unsupported provider: {provider}")


def create_llm_from_path(config_path: str = "config.yaml", use_fallback: bool = False):
    """从配置文件路径创建 LLM"""
    config = load_config(config_path)
    return create_llm(config, use_fallback)


class LLMWrapper:
    """LLM 调用封装，提供统一接口"""
    
    def __init__(self, config: LLMConfig):
        self.config = config
        self._primary_llm = None
        self._fallback_llm = None
    
    @property
    def primary_llm(self):
        if self._primary_llm is None:
            self._primary_llm = create_llm(self.config, use_fallback=False)
        return self._primary_llm
    
    @property
    def fallback_llm(self):
        if self._fallback_llm is None and self.config.fallback_enabled:
            self._fallback_llm = create_llm(self.config, use_fallback=True)
        return self._fallback_llm
    
    def invoke(self, prompt: str, use_fallback: bool = False) -> str:
        """调用 LLM，返回文本响应"""
        try:
            llm = self.fallback_llm if use_fallback else self.primary_llm
            response = llm.invoke(prompt)
            return response.content
        except Exception as e:
            if not use_fallback and self.config.fallback_enabled:
                return self.invoke(prompt, use_fallback=True)
            raise e

    def invoke_stream(self, prompt: str, use_fallback: bool = False):
        """流式调用 LLM，yield 每个 token
        返回 generator，yield str 类型的 token 片段
        """
        try:
            llm = self.fallback_llm if use_fallback else self.primary_llm
        except Exception as e:
            if not use_fallback and self.config.fallback_enabled:
                yield from self.invoke_stream(prompt, use_fallback=True)
                return
            raise e

        try:
            # 尝试流式调用
            for chunk in llm.stream(prompt):
                content = getattr(chunk, "content", None) or ""
                if content:
                    yield content
        except Exception:
            # 流式不支持时降级为普通调用
            response = llm.invoke(prompt)
            yield response.content

    def invoke_messages(self, messages: list[dict], use_fallback: bool = False) -> str:
        """调用 LLM，传入消息列表"""
        try:
            from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

            langchain_messages = []
            for msg in messages:
                if msg["role"] == "system":
                    langchain_messages.append(SystemMessage(content=msg["content"]))
                elif msg["role"] == "user":
                    langchain_messages.append(HumanMessage(content=msg["content"]))
                elif msg["role"] == "assistant":
                    langchain_messages.append(AIMessage(content=msg["content"]))

            llm = self.fallback_llm if use_fallback else self.primary_llm
            response = llm.invoke(langchain_messages)
            return response.content
        except Exception as e:
            if not use_fallback and self.config.fallback_enabled:
                return self.invoke_messages(messages, use_fallback=True)
            raise e