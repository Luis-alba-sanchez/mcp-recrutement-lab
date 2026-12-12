import uuid
from typing import Any

import streamlit as st


def _new_conversation(index: int) -> dict[str, Any]:
    return {
        "id": str(uuid.uuid4())[:8],
        "title": f"Conversation {index}",
        "messages": [],
    }


def init_chat_state() -> None:
    if "conversations" not in st.session_state or not st.session_state.conversations:
        first = _new_conversation(1)
        st.session_state.conversations = [first]
        st.session_state.active_conv_id = first["id"]
        st.session_state.conv_counter = 1

    if "active_conv_id" not in st.session_state:
        st.session_state.active_conv_id = st.session_state.conversations[0]["id"]


def get_active_conversation() -> dict[str, Any]:
    init_chat_state()
    for conv in st.session_state.conversations:
        if conv["id"] == st.session_state.active_conv_id:
            return conv
    st.session_state.active_conv_id = st.session_state.conversations[0]["id"]
    return st.session_state.conversations[0]


def create_conversation() -> None:
    init_chat_state()
    st.session_state.conv_counter += 1
    conv = _new_conversation(st.session_state.conv_counter)
    st.session_state.conversations.append(conv)
    st.session_state.active_conv_id = conv["id"]


def select_conversation(conv_id: str) -> None:
    st.session_state.active_conv_id = conv_id


def clear_active_conversation() -> None:
    conv = get_active_conversation()
    conv["messages"] = []


def append_user_message(conv: dict[str, Any], content: str) -> None:
    conv["messages"].append(
        {
            "role": "user",
            "content": content,
            "tool_calls": [],
        }
    )
    if len(conv["messages"]) == 1:
        cleaned = " ".join(content.split())
        conv["title"] = cleaned[:32] + ("..." if len(cleaned) > 32 else "")


def append_assistant_message(
    conv: dict[str, Any], content: str, tool_calls: list[dict[str, Any]]
) -> None:
    conv["messages"].append(
        {
            "role": "assistant",
            "content": content,
            "tool_calls": tool_calls,
        }
    )


def build_api_messages(conv: dict[str, Any]) -> list[dict[str, str]]:
    result: list[dict[str, str]] = []
    for msg in conv["messages"]:
        role = msg.get("role")
        content = msg.get("content")
        if role in ("user", "assistant") and isinstance(content, str) and content.strip():
            result.append({"role": role, "content": content})
    return result