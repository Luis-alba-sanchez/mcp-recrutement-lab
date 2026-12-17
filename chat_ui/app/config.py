import os


class ChatUiConfig:
    LLM_API_URL = os.getenv("LLM_API_URL", "http://localhost:8002").rstrip("/")
    FLASK_API_URL = os.getenv("FLASK_API_URL", "http://localhost:5000/api").rstrip("/")
    REQUEST_TIMEOUT = float(os.getenv("LLM_API_TIMEOUT", "180.0"))
