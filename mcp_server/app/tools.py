import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from .api_client import ApiClientError, FlaskApiClient


def _to_json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


def register_tools(mcp: FastMCP, client: FlaskApiClient) -> None:
    def _run(fn, *args, **kwargs) -> str:
        try:
            result = fn(*args, **kwargs)
            return _to_json(result)
        except ApiClientError as exc:
            return _to_json({"error": str(exc)})

    @mcp.tool()
    def check_api_health() -> str:
        return _run(client.check_health)

    @mcp.tool()
    def list_companies() -> str:
        return _run(client.list_companies)

    @mcp.tool()
    def get_company(company_id: int) -> str:
        return _run(client.get_company, company_id)

    @mcp.tool()
    def create_company(title: str, description: str | None = None) -> str:
        return _run(client.create_company, title, description)

    @mcp.tool()
    def update_company_title(company_id: int, title: str) -> str:
        return _run(client.update_company_title, company_id, title)

    @mcp.tool()
    def update_company_description(company_id: int, description: str | None) -> str:
        return _run(client.update_company_description, company_id, description)

    @mcp.tool()
    def delete_company(company_id: int) -> str:
        return _run(client.delete_company, company_id)

    @mcp.tool()
    def list_job_offers(company_id: int | None = None) -> str:
        return _run(client.list_job_offers, company_id)

    @mcp.tool()
    def get_job_offer(job_offer_id: int) -> str:
        return _run(client.get_job_offer, job_offer_id)

    @mcp.tool()
    def create_job_offer(company_id: int, job_description: str) -> str:
        return _run(client.create_job_offer, company_id, job_description)

    @mcp.tool()
    def update_job_offer_description(job_offer_id: int, job_description: str) -> str:
        return _run(client.update_job_offer_description, job_offer_id, job_description)

    @mcp.tool()
    def reassign_job_offer_company(job_offer_id: int, company_id: int) -> str:
        return _run(client.reassign_job_offer_company, job_offer_id, company_id)

    @mcp.tool()
    def delete_job_offer(job_offer_id: int) -> str:
        return _run(client.delete_job_offer, job_offer_id)

    @mcp.tool()
    def list_interviews(job_offer_id: int | None = None) -> str:
        return _run(client.list_interviews, job_offer_id)

    @mcp.tool()
    def get_interview(interview_id: int) -> str:
        return _run(client.get_interview, interview_id)

    @mcp.tool()
    def create_interview(
        job_offer_id: int,
        interview_date: str,
        contacts: str,
        interview_type: str,
        conclusion: str | None = None,
    ) -> str:
        return _run(
            client.create_interview,
            job_offer_id,
            interview_date,
            contacts,
            interview_type,
            conclusion,
        )

    @mcp.tool()
    def update_interview_date(interview_id: int, interview_date: str) -> str:
        return _run(client.update_interview_date, interview_id, interview_date)

    @mcp.tool()
    def update_interview_contacts(interview_id: int, contacts: str) -> str:
        return _run(client.update_interview_contacts, interview_id, contacts)

    @mcp.tool()
    def update_interview_type(interview_id: int, interview_type: str) -> str:
        return _run(client.update_interview_type, interview_id, interview_type)

    @mcp.tool()
    def update_interview_conclusion(
        interview_id: int, conclusion: str | None
    ) -> str:
        return _run(client.update_interview_conclusion, interview_id, conclusion)

    @mcp.tool()
    def delete_interview(interview_id: int) -> str:
        return _run(client.delete_interview, interview_id)