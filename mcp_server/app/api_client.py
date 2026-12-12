from typing import Any

import httpx

from .config import McpConfig


class ApiClientError(Exception):
    pass


class FlaskApiClient:
    def __init__(self, base_url: str | None = None, timeout: float | None = None):
        self.base_url = (base_url or McpConfig.FLASK_API_URL).rstrip("/")
        self.timeout = timeout if timeout is not None else McpConfig.REQUEST_TIMEOUT

    def _request(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
    ) -> Any:
        url = f"{self.base_url}{path}"
        cleaned_params = {k: v for k, v in (params or {}).items() if v is not None}
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.request(
                    method=method,
                    url=url,
                    json=payload,
                    params=cleaned_params,
                )
        except httpx.HTTPError as exc:
            raise ApiClientError(f"Erreur de communication avec l'API Flask : {exc}") from exc

        if response.is_success:
            if response.content:
                return response.json()
            return None

        detail = response.text
        try:
            err_json = response.json()
            if isinstance(err_json, dict) and "error" in err_json:
                detail = err_json["error"]
        except ValueError:
            pass
        raise ApiClientError(f"Erreur API ({response.status_code}) : {detail}")

    def check_health(self) -> Any:
        return self._request("GET", "/health")

    def list_companies(self) -> Any:
        return self._request("GET", "/companies")

    def get_company(self, company_id: int) -> Any:
        return self._request("GET", f"/companies/{company_id}")

    def create_company(self, title: str, description: str | None = None) -> Any:
        body: dict[str, Any] = {"title": title}
        if description is not None:
            body["description"] = description
        return self._request("POST", "/companies", payload=body)

    def update_company_title(self, company_id: int, title: str) -> Any:
        return self._request("PATCH", f"/companies/{company_id}", payload={"title": title})

    def update_company_description(self, company_id: int, description: str | None) -> Any:
        return self._request(
            "PATCH", f"/companies/{company_id}", payload={"description": description}
        )

    def delete_company(self, company_id: int) -> Any:
        return self._request("DELETE", f"/companies/{company_id}")

    def list_job_offers(self, company_id: int | None = None) -> Any:
        return self._request("GET", "/job-offers", params={"company_id": company_id})

    def get_job_offer(self, job_offer_id: int) -> Any:
        return self._request("GET", f"/job-offers/{job_offer_id}")

    def create_job_offer(self, company_id: int, job_description: str) -> Any:
        return self._request(
            "POST",
            "/job-offers",
            payload={"company_id": company_id, "job_description": job_description},
        )

    def update_job_offer_description(self, job_offer_id: int, job_description: str) -> Any:
        return self._request(
            "PATCH",
            f"/job-offers/{job_offer_id}",
            payload={"job_description": job_description},
        )

    def reassign_job_offer_company(self, job_offer_id: int, company_id: int) -> Any:
        return self._request(
            "PATCH",
            f"/job-offers/{job_offer_id}",
            payload={"company_id": company_id},
        )

    def delete_job_offer(self, job_offer_id: int) -> Any:
        return self._request("DELETE", f"/job-offers/{job_offer_id}")

    def list_interviews(self, job_offer_id: int | None = None) -> Any:
        return self._request("GET", "/interviews", params={"job_offer_id": job_offer_id})

    def get_interview(self, interview_id: int) -> Any:
        return self._request("GET", f"/interviews/{interview_id}")

    def create_interview(
        self,
        job_offer_id: int,
        interview_date: str,
        contacts: str,
        interview_type: str,
        conclusion: str | None = None,
    ) -> Any:
        body: dict[str, Any] = {
            "job_offer_id": job_offer_id,
            "interview_date": interview_date,
            "contacts": contacts,
            "interview_type": interview_type,
        }
        if conclusion is not None:
            body["conclusion"] = conclusion
        return self._request("POST", "/interviews", payload=body)

    def update_interview_date(self, interview_id: int, interview_date: str) -> Any:
        return self._request(
            "PATCH",
            f"/interviews/{interview_id}",
            payload={"interview_date": interview_date},
        )

    def update_interview_contacts(self, interview_id: int, contacts: str) -> Any:
        return self._request(
            "PATCH", f"/interviews/{interview_id}", payload={"contacts": contacts}
        )

    def update_interview_type(self, interview_id: int, interview_type: str) -> Any:
        return self._request(
            "PATCH",
            f"/interviews/{interview_id}",
            payload={"interview_type": interview_type},
        )

    def update_interview_conclusion(
        self, interview_id: int, conclusion: str | None
    ) -> Any:
        return self._request(
            "PATCH", f"/interviews/{interview_id}", payload={"conclusion": conclusion}
        )

    def delete_interview(self, interview_id: int) -> Any:
        return self._request("DELETE", f"/interviews/{interview_id}")