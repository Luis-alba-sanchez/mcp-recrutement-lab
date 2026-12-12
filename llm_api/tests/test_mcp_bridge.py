import json
import unittest

from app.mcp_bridge import McpBridge


class TestMcpBridge(unittest.IsolatedAsyncioTestCase):
    async def test_invalid_json_arguments_return_error_without_network(self):
        bridge = McpBridge(server_url="http://serveur-inexistant:9999/mcp")

        output = await bridge.call_tool("list_companies", "{pas du json")

        self.assertIn("error", json.loads(output))
        self.assertIn("list_companies", json.loads(output)["error"])


if __name__ == "__main__":
    unittest.main()
