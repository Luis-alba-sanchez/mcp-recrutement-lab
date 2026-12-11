import os


class LlmApiConfig:
    ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5")
    ANTHROPIC_EFFORT = os.getenv("ANTHROPIC_EFFORT", "low")
    ANTHROPIC_MAX_TOKENS = int(os.getenv("ANTHROPIC_MAX_TOKENS", "16000"))
    ANTHROPIC_TIMEOUT = float(os.getenv("ANTHROPIC_TIMEOUT", "120.0"))
    ANTHROPIC_REFUSAL_FALLBACK = os.getenv("ANTHROPIC_REFUSAL_FALLBACK", "true").lower() == "true"
    MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000/mcp")
    MAX_TOOL_ROUNDS = int(os.getenv("MAX_TOOL_ROUNDS", "8"))
    LLM_API_HOST = os.getenv("LLM_API_HOST", "0.0.0.0")
    LLM_API_PORT = int(os.getenv("LLM_API_PORT", "8002"))