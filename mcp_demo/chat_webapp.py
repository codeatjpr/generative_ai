import asyncio
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.mcp import MCPAdapter

load_dotenv()

MATH_SERVER = Path(__file__).with_name("local_mcp.py")
WEATHER_SERVER_URL = "http://127.0.0.1:8000/mcp"


async def get_assistant_reply(messages: list[dict[str, str]]) -> str:
    async with (
        MCPAdapter(MATH_SERVER) as math_adapter,
        MCPAdapter(WEATHER_SERVER_URL) as weather_adapter,
    ):
        tools = await math_adapter.list_tools() + await weather_adapter.list_tools()
        agent = create_agent(model="gpt-4o-mini", tools=tools)
        result = await agent.ainvoke({"messages": messages})
        return result["messages"][-1].content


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

for message in st.session_state.messages:
    avatar = ":material/person:" if message["role"] == "user" else ":material/auto_awesome:"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

if prompt := st.chat_input("Message the assistant"):
    user_message = {"role": "user", "content": prompt}
    st.session_state.messages.append(user_message)

    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar=":material/auto_awesome:"):
        with st.spinner("Checking tools and preparing a reply..."):
            reply = st.session_state.async_runner.run(
                get_assistant_reply(st.session_state.messages)
            )
        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})


