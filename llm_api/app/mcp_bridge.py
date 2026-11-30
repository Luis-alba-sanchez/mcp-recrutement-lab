import json
from typing import Any
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from .config import LlmApiConfig


class McpBridge:
    def __init__(self, server_url: str | None = None):
        self.server_url = server_url or LlmApiConfig.MCP_SERVER_URL

    async def list_openai_tools(self) -> list[dict[str, Any]]:
        async with streamable_http_client(self.server_url) as (read_stream, write_stream, _):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                tools_result = await session.list_tools()

        openai_tools: list[dict[str, Any]] = []
        for tool in tools_result.tools:
            schema = tool.inputSchema if isinstance(tool.inputSchema, dict) else {"type": "object", "properties": {}}
            openai_tools.append(
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": schema,
                    },
                }
            )
        return openai_tools

    async def call_tool(self, name: str, raw_arguments: Any) -> str:
        if isinstance(raw_arguments, str):
            try:
                arguments = json.loads(raw_arguments) if raw_arguments.strip() else {}
            except json.JSONDecodeError:
                return json.dumps({"error": f"Arguments JSON invalides pour {name}: {raw_arguments}"}, ensure_ascii=False)
        elif isinstance(raw_arguments, dict):
            arguments = raw_arguments
        else:
            arguments = {}

        async with streamable_http_client(self.server_url) as (read_stream, write_stream, _):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                result = await session.call_tool(name, arguments=arguments)

        texts = [item.text for item in result.content if hasattr(item, "text")]
        output = "\n".join(texts).strip()
        if result.isError:
            return json.dumps({"error": output or f"Erreur MCP sur {name}"}, ensure_ascii=False)
        return output if output else json.dumps({"status": "ok"}, ensure_ascii=False)