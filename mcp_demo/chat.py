
from pathlib import Path

from langchain.agents import create_agent
from langchain.mcp import MCPAdapter
import asyncio
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file


async def main():

    # Math MCP server: STDIO
    stdio = MCPAdapter(
        Path("D:\\GenAI\\Batch-4\\generative_ai\\mcp_demo\\local_mcp.py").resolve()
    )

    # Weather MCP server: HTTP
    http = MCPAdapter(
        "http://127.0.0.1:8000/mcp"
    )

    # Connect to both MCP servers
    async with stdio, http:

        # Discover tools from both servers
        math_tools = await stdio.list_tools()
        weather_tools = await http.list_tools()

        tools = math_tools + weather_tools

        print("Available MCP tools:")
        for tool in tools:
            print(tool.name)

        # Create LangChain agent
        agent = create_agent(
            model="gpt-4o-mini",
            tools=tools
        )

        # Execute query
        result = await agent.ainvoke(
            {
                "messages": [

                    {
                        "role":"system",
                        "content": (
                            "You are a helpful assistant that can perform math calculations "
                            "and provide weather forecasts. Use the available tools to answer "
                            "user queries. do not make up answers; if you cannot answer, say so."
                        )
                    },
                    {
                        "role": "user",
                        "content": (
                            "What is 3 + 4, times 2? "
                            "Then check the weather in Oslo."
                        )
                    }
                ]
            }
        )

        print("\nAgent Response:")
        print(result["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
