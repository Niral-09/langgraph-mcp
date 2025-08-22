from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()
import asyncio

llm = ChatGroq(model="llama3-8b-8192")


async def main():
    client = MultiServerMCPClient(
        {
            "Math": {
                "command": "python",
                "args": ["mathserver.py"],
                "transport": "stdio",
            },
            "Weather": {
                "url": "http://localhost:8000/mcp",
                "transport": "streamable_http",
            },
        }
    )

    tools = await client.get_tools()
    agent = create_react_agent(llm, tools)
    response = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "Use the add_then_multiply tool to compute (5 + 6) * 4."}]}
    )
    print(response["messages"][-1].content)


asyncio.run(main())
