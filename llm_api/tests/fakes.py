from types import SimpleNamespace


def text_block(text):
    return SimpleNamespace(type="text", text=text)


def tool_use_block(block_id, name, tool_input):
    return SimpleNamespace(type="tool_use", id=block_id, name=name, input=tool_input)


def llm_response(stop_reason, *blocks):
    return SimpleNamespace(stop_reason=stop_reason, content=list(blocks))


class FakeLlmClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    async def create_message(self, system, messages, tools, tool_choice=None):
        self.calls.append({"messages": list(messages), "tools": tools, "tool_choice": tool_choice})
        return self.responses.pop(0)


class FakeMcpBridge:
    def __init__(self, tools=None, results=None):
        self.tools = tools if tools is not None else [{"name": "list_companies", "description": "", "input_schema": {}}]
        self.results = results or {}
        self.calls = []

    async def list_claude_tools(self):
        return self.tools

    async def call_tool(self, name, arguments):
        self.calls.append((name, arguments))
        return self.results.get(name, "{}")
