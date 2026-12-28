import asyncio
from pathlib import Path
from typing import Any, Literal, TypedDict

import streamlit as st
from dotenv import load_dotenv
from fastmcp import Client
from fastmcp.client.group import ClientGroup
from langchain.agents import create_agent
from langchain_core.messages import AIMessage, ToolMessage
from langchain.mcp import MCPAdapter

load_dotenv()


class ToolLog(TypedDict):
    name: str
    arguments: dict[str, Any]
    result: Any
    status: Literal["success", "error"]


STDIO_SERVERS = {
    "math": Path(__file__).with_name("local_mcp.py"),
    "NDTV": Path(__file__).with_name("ndtv_mcp.py"),
}
HTTP_SERVERS = {
    "weather": "http://127.0.0.1:8000/mcp",
}


async def get_assistant_reply(
    messages: list[dict[str, str]],
) -> tuple[str, list[ToolLog]]:
    clients = {
        name: Client(server_path)
        for name, server_path in STDIO_SERVERS.items()
    }
    clients.update(
        {
            name: Client(url)
            for name, url in HTTP_SERVERS.items()
        }
    )

    async with MCPAdapter(ClientGroup(clients)) as adapter:
        tools = await adapter.list_tools()
        agent = create_agent(model="gpt-4o-mini", tools=tools)
        result = await agent.ainvoke({"messages": messages})

        arguments_by_call_id = {
            call["id"]: call["args"]
            for message in result["messages"]
            if isinstance(message, AIMessage)
            for call in message.tool_calls
            if call["id"] is not None
        }
        tool_logs: list[ToolLog] = [
            {
                "name": message.name or "tool",
                "arguments": arguments_by_call_id.get(message.tool_call_id, {}),
                "result": message.content,
                "status": message.status,
            }
            for message in result["messages"]
            if isinstance(message, ToolMessage)
        ]
        return result["messages"][-1].content, tool_logs


st.set_page_config(
    page_title="MCP chat",
    page_icon=":material/forum:",
    layout="centered",
)

with st.sidebar:
    st.title("MCP chat")
    st.caption("A conversational assistant powered by math and weather tools.")
    if st.button(
        "New chat",
        icon=":material/add_comment:",
        width="stretch",
    ):
        st.session_state.messages = []
        st.rerun()

    st.subheader("Tools")
    st.caption("Math runs locally. Weather uses the MCP server at 127.0.0.1:8000.")

st.title("Chat with your assistant")
st.caption("Ask a question, or combine a calculation with a weather check.")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "async_runner" not in st.session_state:
    st.session_state.async_runner = asyncio.Runner()


def display_tool_logs(tool_logs: list[ToolLog]) -> None:
    if not tool_logs:
        return

    st.caption(f"Used {len(tool_logs)} tool call(s)")
    for tool_log in tool_logs:
        state: Literal["complete", "error"] = (
            "complete" if tool_log["status"] == "success" else "error"
        )
        with st.status(
            f"{tool_log['name']} · {tool_log['status']}",
            state=state,
            expanded=False,
            type="step",
        ):
            st.json(tool_log["arguments"])
            st.write(tool_log["result"])


for message in st.session_state.messages:
    avatar = ":material/person:" if message["role"] == "user" else ":material/auto_awesome:"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])
        if message["role"] == "assistant":
            display_tool_logs(message.get("tool_logs", []))

if prompt := st.chat_input("Message the assistant"):
    user_message = {"role": "user", "content": prompt}
    st.session_state.messages.append(user_message)

    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar=":material/auto_awesome:"):
        with st.spinner("Checking tools and preparing a reply..."):
            reply, tool_logs = st.session_state.async_runner.run(
                get_assistant_reply(st.session_state.messages)
            )
        display_tool_logs(tool_logs)
        st.markdown(reply)

    st.session_state.messages.append(
        {"role": "assistant", "content": reply, "tool_logs": tool_logs}
    )
