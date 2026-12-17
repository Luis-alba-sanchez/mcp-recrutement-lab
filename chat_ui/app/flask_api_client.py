from typing import Any

import httpx

from .config import ChatUiConfig


class FlaskApiServiceError(Exception):
    pass


class FlaskDataClient:
    def __init__(self, base_url: str | None = None, timeout: float = 15.0):
        self.base_url = (base_url or ChatUiConfig.FLASK_API_URL).rstrip("/")
        self.timeout = timeout

    def _get_list(self, path: str) -> list[dict[str, Any]]:
        try:
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.get(f"{self.base_url}{path}")
        except httpx.HTTPError as exc:
            raise FlaskApiServiceError(f"API Flask inaccessible : {exc}") from exc

        if not resp.is_success:
            raise FlaskApiServiceError(f"Erreur API Flask ({resp.status_code}) : {resp.text}")

        data = resp.json()
        return data if isinstance(data, list) else []

    def get_all_data(self) -> dict[str, list[dict[str, Any]]]:
        return {
            "companies": self._get_list("/companies"),
            "job_offers": self._get_list("/job-offers"),
            "interviews": self._get_list("/interviews"),
        }
