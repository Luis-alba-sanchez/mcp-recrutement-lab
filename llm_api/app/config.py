import os


class LlmApiConfig:
    VLLM_BASE_URL = os.getenv("VLLM_BASE_URL", "http://localhost:8001/v1").rstrip("/")
    VLLM_MODEL = os.getenv("VLLM_MODEL", "google/gemma-4-E2B-it")
    VLLM_API_KEY = os.getenv("VLLM_API_KEY", "EMPTY")
    VLLM_TIMEOUT = float(os.getenv("VLLM_TIMEOUT", "120.0"))
    MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000/mcp")
    MAX_TOOL_ROUNDS = int(os.getenv("MAX_TOOL_ROUNDS", "8"))
    LLM_API_HOST = os.getenv("LLM_API_HOST", "0.0.0.0")
    LLM_API_PORT = int(os.getenv("LLM_API_PORT", "8002"))