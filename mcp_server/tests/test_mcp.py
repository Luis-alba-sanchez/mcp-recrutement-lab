from contextlib import asynccontextmanager
import json
import unittest
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


MCP_URL = "http://localhost:8000/mcp"


def _parse_tool_result(result) -> dict | list | str:
    texts = [item.text for item in result.content if hasattr(item, "text")]
    combined = "\n".join(texts).strip()
    if not combined:
        return ""
    try:
        return json.loads(combined)
    except json.JSONDecodeError:
        return combined


@asynccontextmanager
async def open_mcp_session():
    async with streamable_http_client(MCP_URL) as (read_stream, write_stream, _):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            yield session


class TestMcpServer(unittest.IsolatedAsyncioTestCase):
    async def _call(self, session: ClientSession, name: str, arguments: dict | None = None):
        res = await session.call_tool(name, arguments=arguments or {})
        self.assertFalse(res.isError, f"Erreur protocole MCP sur {name}: {res.content}")
        return _parse_tool_result(res)

    async def test_01_list_expected_tools(self):
        async with open_mcp_session() as session:
            tools_response = await session.list_tools()
            tool_names = {t.name for t in tools_response.tools}
            expected = {
                "check_api_health",
                "list_companies",
                "get_company",
                "create_company",
                "update_company_title",
                "update_company_description",
                "delete_company",
                "list_job_offers",
                "get_job_offer",
                "create_job_offer",
                "update_job_offer_description",
                "reassign_job_offer_company",
                "delete_job_offer",
                "list_interviews",
                "get_interview",
                "create_interview",
                "update_interview_date",
                "update_interview_contacts",
                "update_interview_type",
                "update_interview_conclusion",
                "delete_interview",
            }
            self.assertTrue(
                expected.issubset(tool_names),
                f"Outils manquants: {expected - tool_names}",
            )

    async def test_02_health_and_crud_workflow(self):
        async with open_mcp_session() as session:
            health = await self._call(session, "check_api_health")
            self.assertEqual(health, {"status": "ok"})

            company = await self._call(
                session,
                "create_company",
                {"title": "MCP Test Corp", "description": "Initiale"},
            )
            company_id = company["id"]

            company = await self._call(
                session,
                "update_company_title",
                {"company_id": company_id, "title": "MCP Test Corp Updated"},
            )
            self.assertEqual(company["title"], "MCP Test Corp Updated")

            company = await self._call(
                session,
                "update_company_description",
                {"company_id": company_id, "description": "Description MCP"},
            )
            self.assertEqual(company["description"], "Description MCP")

            offer = await self._call(
                session,
                "create_job_offer",
                {"company_id": company_id, "job_description": "Ingenieur IA Local"},
            )
            offer_id = offer["id"]

            offer = await self._call(
                session,
                "update_job_offer_description",
                {"job_offer_id": offer_id, "job_description": "Ingenieur IA Local & MCP"},
            )
            self.assertEqual(offer["job_description"], "Ingenieur IA Local & MCP")

            iv1 = await self._call(
                session,
                "create_interview",
                {
                    "job_offer_id": offer_id,
                    "interview_date": "2026-12-03 10:00",
                    "contacts": "Sophie RH",
                    "interview_type": "RH",
                },
            )
            self.assertEqual(iv1["step_order"], 1)

            iv2 = await self._call(
                session,
                "create_interview",
                {
                    "job_offer_id": offer_id,
                    "interview_date": "2026-12-07 15:00",
                    "contacts": "Lucas Tech",
                    "interview_type": "Technique",
                },
            )
            self.assertEqual(iv2["step_order"], 2)

            iv2 = await self._call(
                session,
                "update_interview_date",
                {"interview_id": iv2["id"], "interview_date": "2026-12-08 16:30"},
            )
            iv2 = await self._call(
                session,
                "update_interview_contacts",
                {"interview_id": iv2["id"], "contacts": "Lucas Tech, Emma Lead"},
            )
            iv2 = await self._call(
                session,
                "update_interview_type",
                {"interview_id": iv2["id"], "interview_type": "Technique Avance"},
            )
            iv2 = await self._call(
                session,
                "update_interview_conclusion",
                {"interview_id": iv2["id"], "conclusion": "Tres bon echange"},
            )
            self.assertEqual(iv2["step_order"], 2)
            self.assertEqual(iv2["conclusion"], "Tres bon echange")

            blocked_company = await self._call(
                session, "delete_company", {"company_id": company_id}
            )
            self.assertIn("error", blocked_company)

            blocked_offer = await self._call(
                session, "delete_job_offer", {"job_offer_id": offer_id}
            )
            self.assertIn("error", blocked_offer)

            await self._call(session, "delete_interview", {"interview_id": iv1["id"]})
            await self._call(session, "delete_interview", {"interview_id": iv2["id"]})
            await self._call(session, "delete_job_offer", {"job_offer_id": offer_id})
            await self._call(session, "delete_company", {"company_id": company_id})

            companies = await self._call(session, "list_companies")
            self.assertFalse(any(c["id"] == company_id for c in companies))


if __name__ == "__main__":
    unittest.main(verbosity=2)