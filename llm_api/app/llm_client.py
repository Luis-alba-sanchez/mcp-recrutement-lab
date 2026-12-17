from typing import Any

import anthropic

from .config import LlmApiConfig


class LlmClientError(Exception):
    pass


class ClaudeClient:
    def __init__(
        self,
        model: str | None = None,
        effort: str | None = None,
        max_tokens: int | None = None,
        timeout: float | None = None,
    ):
        self.model = model or LlmApiConfig.ANTHROPIC_MODEL
        self.effort = effort or LlmApiConfig.ANTHROPIC_EFFORT
        self.max_tokens = max_tokens or LlmApiConfig.ANTHROPIC_MAX_TOKENS
        self.client = anthropic.AsyncAnthropic(
            timeout=timeout if timeout is not None else LlmApiConfig.ANTHROPIC_TIMEOUT
        )

    async def create_message(
        self,
        system: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        tool_choice: dict[str, str] | None = None,
    ):
        params: dict[str, Any] = {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "system": system,
            "messages": messages,
            "tools": tools,
            "output_config": {"effort": self.effort},
        }
        if tool_choice:
            params["tool_choice"] = tool_choice
        if LlmApiConfig.ANTHROPIC_REFUSAL_FALLBACK:
            params["betas"] = ["server-side-fallback-2026-07-01"]
            params["fallbacks"] = "default"

        try:
            return await self.client.beta.messages.create(**params)
        except anthropic.AuthenticationError as exc:
            raise LlmClientError("Clé API Anthropic absente ou invalide (ANTHROPIC_API_KEY)") from exc
        except anthropic.RateLimitError as exc:
            raise LlmClientError("Limite de débit Anthropic atteinte, réessaie dans un instant") from exc
        except anthropic.APIStatusError as exc:
            raise LlmClientError(f"Erreur API Claude ({exc.status_code}) : {exc.message}") from exc
        except anthropic.APIConnectionError as exc:
            raise LlmClientError(f"API Claude injoignable : {exc}") from exc
