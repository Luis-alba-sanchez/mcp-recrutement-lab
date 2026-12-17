import json
from typing import Any

from .config import LlmApiConfig
from .llm_client import ClaudeClient
from .mcp_bridge import McpBridge

SYSTEM_PROMPT = (
    "Tu es un assistant de suivi de candidatures et d'entretiens. "
    "Utilise les outils MCP disponibles pour consulter, ajouter, modifier ou supprimer "
    "les entreprises, fiches de poste et entretiens lorsque la demande l'exige. "
    "Reponds en francais de maniere claire et concise."
)


class RecruitmentAgent:
    def __init__(
        self,
        llm_client: ClaudeClient | None = None,
        mcp_bridge: McpBridge | None = None,
        max_rounds: int | None = None,
    ):
        self.llm = llm_client or ClaudeClient()
        self.mcp = mcp_bridge or McpBridge()
        self.max_rounds = max_rounds if max_rounds is not None else LlmApiConfig.MAX_TOOL_ROUNDS

    async def run_messages(self, conversation_messages: list[dict[str, str]]) -> dict[str, Any]:
        tools = await self.mcp.list_claude_tools()
        messages: list[dict[str, Any]] = [
            {"role": msg["role"], "content": msg["content"]}
            for msg in conversation_messages
            if msg.get("role") in ("user", "assistant")
            and isinstance(msg.get("content"), str)
            and msg["content"].strip()
        ]
        while messages and messages[0]["role"] != "user":
            messages.pop(0)

        executed_tools: list[dict[str, Any]] = []

        for _ in range(self.max_rounds):
            response = await self.llm.create_message(SYSTEM_PROMPT, messages, tools)

            if response.stop_reason == "refusal":
                return {"reply": "Le modèle a refusé de traiter cette demande.", "tool_calls": executed_tools}

            tool_uses = [block for block in response.content if block.type == "tool_use"]
            if response.stop_reason != "tool_use" or not tool_uses:
                return {"reply": self._text_of(response), "tool_calls": executed_tools}

            messages.append({"role": "assistant", "content": response.content})

            tool_results: list[dict[str, Any]] = []
            for block in tool_uses:
                tool_output = await self.mcp.call_tool(block.name, block.input)
                executed_tools.append(
                    {
                        "tool": block.name,
                        "arguments": json.dumps(block.input, ensure_ascii=False),
                        "result": tool_output,
                    }
                )
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": tool_output,
                    }
                )
            messages.append({"role": "user", "content": tool_results})

        final = await self.llm.create_message(SYSTEM_PROMPT, messages, tools, tool_choice={"type": "none"})
        return {"reply": self._text_of(final), "tool_calls": executed_tools}

    async def run(self, prompt: str) -> dict[str, Any]:
        return await self.run_messages([{"role": "user", "content": prompt}])

    @staticmethod
    def _text_of(response: Any) -> str:
        return "\n".join(block.text for block in response.content if block.type == "text").strip()
