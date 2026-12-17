from mcp.server.fastmcp import FastMCP

from .api_client import FlaskApiClient
from .config import McpConfig
from .tools import register_tools


def build_mcp_server() -> FastMCP:
    mcp = FastMCP(
        name="RecrutementMCP",
        host=McpConfig.MCP_HOST,
        port=McpConfig.MCP_PORT,
    )
    client = FlaskApiClient()
    register_tools(mcp, client)
    return mcp
