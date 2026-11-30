from typing import Any
from .config import LlmApiConfig
from .llm_client import VllmClient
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
        llm_client: VllmClient | None = None,
        mcp_bridge: McpBridge | None = None,
        max_rounds: int | None = None,
    ):
        self.llm = llm_client or VllmClient()
        self.mcp = mcp_bridge or McpBridge()
        self.max_rounds = max_rounds if max_rounds is not None else LlmApiConfig.MAX_TOOL_ROUNDS

    async def run_messages(self, conversation_messages: list[dict[str, str]]) -> dict[str, Any]:
        tools = await self.mcp.list_openai_tools()
        sanitized: list[dict[str, Any]] = [{"role": "system", "content": SYSTEM_PROMPT}]
        for msg in conversation_messages:
            role = msg.get("role")
            content = msg.get("content")
            if role in ("user", "assistant") and isinstance(content, str) and content.strip():
                sanitized.append({"role": role, "content": content})

        executed_tools: list[dict[str, Any]] = []

        for _ in range(self.max_rounds):
            completion = await self.llm.chat_completion(messages=sanitized, tools=tools)
            choice = completion["choices"][0]
            message = choice["message"]
            tool_calls = message.get("tool_calls") or []

            if not tool_calls:
                return {
                    "reply": message.get("content") or "",
                    "tool_calls": executed_tools,
                }

            sanitized.append(
                {
                    "role": "assistant",
                    "content": message.get("content"),
                    "tool_calls": tool_calls,
                }
            )

            for call in tool_calls:
                call_id = call.get("id", "")
                fn = call.get("function") or {}
                fn_name = fn.get("name", "")
                fn_args = fn.get("arguments", "{}")

                tool_output = await self.mcp.call_tool(fn_name, fn_args)
                executed_tools.append(
                    {
                        "tool": fn_name,
                        "arguments": fn_args,
                        "result": tool_output,
                    }
                )
                sanitized.append(
                    {
                        "role": "tool",
                        "tool_call_id": call_id,
                        "content": tool_output,
                    }
                )

        final_completion = await self.llm.chat_completion(messages=sanitized, tools=None)
        final_msg = final_completion["choices"][0]["message"]
        return {
            "reply": final_msg.get("content") or "",
            "tool_calls": executed_tools,
        }

    async def run(self, prompt: str) -> dict[str, Any]:
        return await self.run_messages([{"role": "user", "content": prompt}])