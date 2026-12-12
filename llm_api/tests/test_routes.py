import unittest
from unittest.mock import AsyncMock, patch

from app import create_app
from app.llm_client import LlmClientError
from fastapi.testclient import TestClient


class TestRoutes(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app())

    def test_health(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_chat_messages_success(self):
        with patch("app.routes.RecruitmentAgent") as agent_class:
            agent_class.return_value.run_messages = AsyncMock(return_value={"reply": "ok", "tool_calls": []})

            response = self.client.post("/chat/messages", json={"messages": [{"role": "user", "content": "Salut"}]})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"reply": "ok", "tool_calls": []})
        agent_class.return_value.run_messages.assert_awaited_once_with([{"role": "user", "content": "Salut"}])

    def test_chat_messages_llm_error_returns_502(self):
        with patch("app.routes.RecruitmentAgent") as agent_class:
            agent_class.return_value.run_messages = AsyncMock(side_effect=LlmClientError("Clé invalide"))

            response = self.client.post("/chat/messages", json={"messages": [{"role": "user", "content": "Salut"}]})

        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.json()["detail"], "Clé invalide")

    def test_chat_messages_empty_list_returns_422(self):
        response = self.client.post("/chat/messages", json={"messages": []})

        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
