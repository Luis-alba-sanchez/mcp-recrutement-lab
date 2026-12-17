from typing import Any

import httpx

from .config import ChatUiConfig


class LlmApiServiceError(Exception):
    pass


class LlmApiClient:
    def __init__(self, base_url: str | None = None, timeout: float | None = None):
        self.base_url = (base_url or ChatUiConfig.LLM_API_URL).rstrip("/")
        self.timeout = timeout if timeout is not None else ChatUiConfig.REQUEST_TIMEOUT

    def check_health(self) -> dict[str, Any]:
        try:
            with httpx.Client(timeout=10.0) as client:
                resp = client.get(f"{self.base_url}/health")
        except httpx.HTTPError as exc:
            raise LlmApiServiceError(f"API LLM inaccessible : {exc}") from exc

        if not resp.is_success:
            raise LlmApiServiceError(f"Erreur /health ({resp.status_code}) : {resp.text}")
        return resp.json()

    def send_messages(self, messages: list[dict[str, str]]) -> dict[str, Any]:
        payload = {"messages": messages}
        try:
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post(f"{self.base_url}/chat/messages", json=payload)
        except httpx.HTTPError as exc:
            raise LlmApiServiceError(f"Erreur de communication avec l'API LLM : {exc}") from exc

        if not resp.is_success:
            detail = resp.text
            try:
                err_data = resp.json()
                if isinstance(err_data, dict) and "detail" in err_data:
                    detail = str(err_data["detail"])
            except ValueError:
                pass
            raise LlmApiServiceError(f"Erreur API LLM ({resp.status_code}) : {detail}")

        return resp.json()
