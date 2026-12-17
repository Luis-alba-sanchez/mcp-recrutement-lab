import json

import streamlit as st
from app import (
    LlmApiClient,
    LlmApiServiceError,
    append_assistant_message,
    append_user_message,
    build_api_messages,
    clear_active_conversation,
    create_conversation,
    get_active_conversation,
    init_chat_state,
    select_conversation,
)


def _render_tool_calls(tool_calls: list[dict]) -> None:
    if not tool_calls:
        return
    with st.expander(f"Appels d'outils MCP ({len(tool_calls)})", expanded=False):
        for idx, tc in enumerate(tool_calls, start=1):
            st.markdown(f"**{idx}. `{tc.get('tool', '')}`**")
            st.caption("Arguments")
            st.code(str(tc.get("arguments", "{}")), language="json")
            st.caption("Resultat")
            raw_res = tc.get("result", "")
            try:
                parsed = json.loads(raw_res) if isinstance(raw_res, str) else raw_res
                st.json(parsed)
            except ValueError:
                st.code(str(raw_res), language="text")


def run_app() -> None:
    st.set_page_config(page_title="Assistant Recrutement MCP", layout="wide")
    init_chat_state()
    client = LlmApiClient()

    with st.sidebar:
        st.title("Conversations")
        if st.button("Nouvelle conversation", use_container_width=True):
            create_conversation()
            st.rerun()

        if st.button("Reinitialiser la memoire", use_container_width=True):
            clear_active_conversation()
            st.rerun()

        st.divider()
        active_conv = get_active_conversation()
        for conv in st.session_state.conversations:
            is_active = conv["id"] == active_conv["id"]
            label = f"> {conv['title']}" if is_active else conv["title"]
            if st.button(label, key=f"conv_{conv['id']}", use_container_width=True):
                select_conversation(conv["id"])
                st.rerun()

        st.divider()
        try:
            health_info = client.check_health()
            st.success(f"API LLM OK ({health_info.get('model', 'actif')})")
        except LlmApiServiceError as exc:
            st.error(str(exc))

    active_conv = get_active_conversation()
    st.header(active_conv["title"])

    for msg in active_conv["messages"]:
        role = msg["role"]
        with st.chat_message(role):
            st.markdown(msg["content"])
            if role == "assistant":
                _render_tool_calls(msg.get("tool_calls") or [])

    user_input = st.chat_input("Pose une question ou demande une action sur tes entretiens...")
    if user_input:
        append_user_message(active_conv, user_input)
        with st.chat_message("user"):
            st.markdown(user_input)

        api_messages = build_api_messages(active_conv)
        with st.chat_message("assistant"):
            with st.spinner("Reflexion et appel des outils MCP..."):
                try:
                    response = client.send_messages(api_messages)
                    reply_text = response.get("reply") or ""
                    tool_calls = response.get("tool_calls") or []
                    append_assistant_message(active_conv, reply_text, tool_calls)
                    st.markdown(reply_text)
                    _render_tool_calls(tool_calls)
                except LlmApiServiceError as exc:
                    err_msg = f"Erreur : {exc}"
                    append_assistant_message(active_conv, err_msg, [])
                    st.error(err_msg)


if __name__ == "__main__":
    run_app()
