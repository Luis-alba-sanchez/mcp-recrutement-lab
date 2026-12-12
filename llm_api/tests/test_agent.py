import json
import unittest

from app.agent import RecruitmentAgent
from fakes import FakeLlmClient, FakeMcpBridge, llm_response, text_block, tool_use_block


class TestRecruitmentAgent(unittest.IsolatedAsyncioTestCase):
    async def test_reply_without_tool(self):
        llm = FakeLlmClient([llm_response("end_turn", text_block("Bonjour !"))])
        mcp = FakeMcpBridge()
        agent = RecruitmentAgent(llm_client=llm, mcp_bridge=mcp, max_rounds=3)

        result = await agent.run("Salut")

        self.assertEqual(result, {"reply": "Bonjour !", "tool_calls": []})
        self.assertEqual(len(llm.calls), 1)
        self.assertEqual(llm.calls[0]["tools"], mcp.tools)
        self.assertEqual(mcp.calls, [])

    async def test_one_tool_round(self):
        llm = FakeLlmClient(
            [
                llm_response("tool_use", tool_use_block("toolu_1", "list_companies", {"limit": 5})),
                llm_response("end_turn", text_block("Tu as 2 entreprises.")),
            ]
        )
        mcp = FakeMcpBridge(results={"list_companies": '[{"id": 1}, {"id": 2}]'})
        agent = RecruitmentAgent(llm_client=llm, mcp_bridge=mcp, max_rounds=3)

        result = await agent.run("Combien d'entreprises ?")

        self.assertEqual(result["reply"], "Tu as 2 entreprises.")
        self.assertEqual(mcp.calls, [("list_companies", {"limit": 5})])
        self.assertEqual(
            result["tool_calls"],
            [
                {
                    "tool": "list_companies",
                    "arguments": json.dumps({"limit": 5}),
                    "result": '[{"id": 1}, {"id": 2}]',
                }
            ],
        )
        second_call_messages = llm.calls[1]["messages"]
        self.assertEqual(second_call_messages[-2]["role"], "assistant")
        self.assertEqual(
            second_call_messages[-1],
            {
                "role": "user",
                "content": [
                    {"type": "tool_result", "tool_use_id": "toolu_1", "content": '[{"id": 1}, {"id": 2}]'}
                ],
            },
        )

    async def test_refusal(self):
        llm = FakeLlmClient([llm_response("refusal")])
        agent = RecruitmentAgent(llm_client=llm, mcp_bridge=FakeMcpBridge(), max_rounds=3)

        result = await agent.run("Demande interdite")

        self.assertEqual(result["reply"], "Le modèle a refusé de traiter cette demande.")
        self.assertEqual(result["tool_calls"], [])

    async def test_max_rounds_forces_final_answer(self):
        llm = FakeLlmClient(
            [
                llm_response("tool_use", tool_use_block("toolu_1", "list_companies", {})),
                llm_response("tool_use", tool_use_block("toolu_2", "list_companies", {})),
                llm_response("end_turn", text_block("Réponse finale")),
            ]
        )
        mcp = FakeMcpBridge()
        agent = RecruitmentAgent(llm_client=llm, mcp_bridge=mcp, max_rounds=2)

        result = await agent.run("Boucle")

        self.assertEqual(result["reply"], "Réponse finale")
        self.assertEqual(len(mcp.calls), 2)
        self.assertEqual(len(llm.calls), 3)
        self.assertEqual(llm.calls[-1]["tool_choice"], {"type": "none"})

    async def test_conversation_is_cleaned(self):
        llm = FakeLlmClient([llm_response("end_turn", text_block("ok"))])
        agent = RecruitmentAgent(llm_client=llm, mcp_bridge=FakeMcpBridge(), max_rounds=3)

        await agent.run_messages(
            [
                {"role": "assistant", "content": "Bienvenue"},
                {"role": "system", "content": "ignoré"},
                {"role": "user", "content": "   "},
                {"role": "user", "content": "Question"},
                {"role": "assistant", "content": "Réponse"},
                {"role": "user", "content": "Suite"},
            ]
        )

        self.assertEqual(
            llm.calls[0]["messages"],
            [
                {"role": "user", "content": "Question"},
                {"role": "assistant", "content": "Réponse"},
                {"role": "user", "content": "Suite"},
            ],
        )


if __name__ == "__main__":
    unittest.main()
