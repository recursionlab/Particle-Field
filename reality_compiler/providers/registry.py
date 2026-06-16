"""
Provider Registry — Multi-LLM provider abstraction layer.
Based on ARCHON provider registry pattern (Claude, Codex, Pi, etc.)
with configurable model routing, telemetry opt-out, and deterministic defaults.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

logger = logging.getLogger("reality_compiler.providers.registry")


class ModelCapability(Enum):
    COMPLETION = "completion"
    CHAT = "chat"
    EMBEDDING = "embedding"
    FUNCTION_CALLING = "function_calling"
    CODE_EXECUTION = "code_execution"
    VISION = "vision"


@dataclass
class ProviderConfig:
    """Configuration for an LLM provider."""

    name: str
    api_base: str = ""
    api_key: str = ""
    model: str = ""
    max_tokens: int = 4096
    temperature: float = 0.7
    telemetry_opt_out: bool = True
    timeout_seconds: int = 60
    capabilities: list[ModelCapability] = field(default_factory=lambda: [ModelCapability.CHAT])


@dataclass
class CompletionResult:
    """Result from an LLM completion call."""

    content: str
    model: str
    provider: str
    usage: dict[str, int] = field(
        default_factory=lambda: {"prompt_tokens": 0, "completion_tokens": 0}
    )
    finish_reason: str = "stop"


class LLMProvider(ABC):
    """Abstract base class for LLM providers. Mirrors ARCHON provider abstraction."""

    def __init__(self, config: ProviderConfig):
        self.config = config

    @abstractmethod
    async def complete(self, prompt: str, **kwargs: Any) -> CompletionResult:
        """Send a completion request to the provider."""
        ...

    @abstractmethod
    async def chat(self, messages: list[dict[str, str]], **kwargs: Any) -> CompletionResult:
        """Send a chat request to the provider."""
        ...

    def name(self) -> str:
        return self.config.name


class DeterministicProvider(LLMProvider):
    """
    Deterministic fallback provider. No LLM required.
    Mirrors ARCHON deterministic mode + XiKernel deterministic wolf_call.
    """

    def __init__(self, name: str = "deterministic"):
        super().__init__(ProviderConfig(name=name, model="deterministic"))

    async def complete(self, prompt: str, **kwargs: Any) -> CompletionResult:
        return CompletionResult(
            content=f"[Deterministic response to: {prompt[:80]}...]",
            model="deterministic",
            provider=self.config.name,
        )

    async def chat(self, messages: list[dict[str, str]], **kwargs: Any) -> CompletionResult:
        last = messages[-1]["content"] if messages else ""
        return CompletionResult(
            content=f"[Deterministic response to: {last[:80]}...]",
            model="deterministic",
            provider=self.config.name,
        )


class ProviderRegistry:
    """
    Registry of LLM providers with routing logic.
    Mirrors ARCHON provider registry (Claude/Codex/Pi) pattern:
    - Register providers by name
    - Route by capability
    - Deterministic fallback

    Supports: completion, chat, embedding, function_calling, vision.
    Telemetry opt-out is default (privacy-first per ARCHON pattern).
    """

    def __init__(self) -> None:
        self._providers: dict[str, LLMProvider] = {}
        self._capability_index: dict[ModelCapability, list[str]] = {}
        self._default_provider: str = "deterministic"

    def register(self, provider: LLMProvider) -> None:
        """Register a provider. Mirrors ARCHON provider registry."""
        self._providers[provider.config.name] = provider
        for cap in provider.config.capabilities:
            self._capability_index.setdefault(cap, []).append(provider.config.name)
        logger.info(f"Registered provider: {provider.config.name}")

    def get(self, name: str) -> LLMProvider | None:
        return self._providers.get(name)

    def list_providers(self) -> list[str]:
        return list(self._providers.keys())

    def set_default(self, name: str) -> None:
        if name not in self._providers:
            raise ValueError(f"Unknown provider: {name}")
        self._default_provider = name

    def route(
        self, capability: ModelCapability = ModelCapability.CHAT, provider_name: str | None = None
    ) -> LLMProvider:
        """
        Route to a provider by capability or name.
        Mirrors ARCHON provider routing: capability-aware with fallback.
        """
        if provider_name and provider_name in self._providers:
            return self._providers[provider_name]

        # Route by capability
        candidates = self._capability_index.get(capability, [])
        for name in candidates:
            if name in self._providers:
                return self._providers[name]

        # Fallback to default
        if self._default_provider in self._providers:
            return self._providers[self._default_provider]

        # Ultimate fallback: deterministic
        return DeterministicProvider()

    async def complete(
        self,
        prompt: str,
        capability: ModelCapability = ModelCapability.COMPLETION,
        provider: str | None = None,
        **kwargs: Any,
    ) -> CompletionResult:
        p = self.route(capability, provider)
        return await p.complete(prompt, **kwargs)

    async def chat(
        self,
        messages: list[dict[str, str]],
        capability: ModelCapability = ModelCapability.CHAT,
        provider: str | None = None,
        **kwargs: Any,
    ) -> CompletionResult:
        p = self.route(capability, provider)
        return await p.chat(messages, **kwargs)


def create_default_registry() -> ProviderRegistry:
    """Create registry with deterministic fallback. Mirrors ARCHON provider init."""
    registry = ProviderRegistry()
    registry.register(DeterministicProvider())
    logger.info("Default provider registry initialized (deterministic mode)")
    return registry
