import asyncio
from dotenv import load_dotenv
from agents.mcp import MCPServerStdio


async def main():
    fetch_params = {
        "command": "python",
        "args": ["-m", "mcp_server_fetch"],
    }

    async with MCPServerStdio(
        params=fetch_params,
        client_session_timeout_seconds=60,
    ) as server:
        tools = await server.list_tools()
        print(tools)

if __name__ == "__main__":
    asyncio.run(main())
