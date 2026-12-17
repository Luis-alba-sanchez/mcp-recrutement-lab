import os


class McpConfig:
    FLASK_API_URL = os.getenv("FLASK_API_URL", "http://localhost:5000/api").rstrip("/")
    MCP_HOST = os.getenv("MCP_HOST", "0.0.0.0")
    MCP_PORT = int(os.getenv("MCP_PORT", "8000"))
    REQUEST_TIMEOUT = float(os.getenv("FLASK_API_TIMEOUT", "10.0"))
