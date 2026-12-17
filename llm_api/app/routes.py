from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from .agent import RecruitmentAgent
from .config import LlmApiConfig
from .llm_client import LlmClientError

router = APIRouter()


class ChatRequest(BaseModel):
    prompt: str = Field(..., min_length=1)


class MessageItem(BaseModel):
    role: str = Field(..., min_length=1)
    content: str = Field(..., min_length=1)


class MessagesChatRequest(BaseModel):
    messages: list[MessageItem] = Field(..., min_length=1)


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "model": LlmApiConfig.ANTHROPIC_MODEL}


@router.post("/chat")
async def chat(payload: ChatRequest) -> dict:
    agent = RecruitmentAgent()
    try:
        return await agent.run(payload.prompt)
    except LlmClientError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/chat/messages")
async def chat_messages(payload: MessagesChatRequest) -> dict:
    agent = RecruitmentAgent()
    raw_messages = [{"role": m.role, "content": m.content} for m in payload.messages]
    try:
        return await agent.run_messages(raw_messages)
    except LlmClientError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
