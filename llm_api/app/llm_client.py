from typing import Any
import httpx
from .config import LlmApiConfig


class LlmClientError(Exception):
    pass


class VllmClient:
    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
        api_key: str | None = None,
        timeout: float | None = None,
    ):
        self.base_url = (base_url or LlmApiConfig.VLLM_BASE_URL).rstrip("/")
        self.model = model or LlmApiConfig.VLLM_MODEL
        self.api_key = api_key if api_key is not None else LlmApiConfig.VLLM_API_KEY
        self.timeout = timeout if timeout is not None else LlmApiConfig.VLLM_TIMEOUT

    async def chat_completion(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        temperature: float = 0.2,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }
        if tools:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        url = f"{self.base_url}/chat/completions"
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload, headers=headers)
        except httpx.HTTPError as exc:
            raise LlmClientError(f"Erreur de connexion vers vLLM : {exc}") from exc

        if not response.is_success:
            raise LlmClientError(f"Erreur vLLM ({response.status_code}) : {response.text}")

        return response.json()