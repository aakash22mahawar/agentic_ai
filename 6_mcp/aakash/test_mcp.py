import asyncio
import sys

asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from agents import Agent, Runner
from agents.mcp import MCPServerStdio
from agents.extensions.models.litellm_model import LitellmModel
from dotenv import load_dotenv
import os

load_dotenv(override=True)
grok_api_key = os.getenv("GROK_API_KEY")

async def main():
    fetch_params = {
        "command": sys.executable,
        "args": ["-m", "mcp_server_fetch"]
    }

    async with MCPServerStdio(params=fetch_params) as server:
        agent = Agent(
            name="WebAgent",
            instructions="You can fetch URLs using available tools.",
            model=LitellmModel(model="xai/grok-4-fast", api_key=grok_api_key),
            mcp_servers=[server],
        )

        result = await Runner.run(
            agent,
            "Fetch https://www.imdb.com and summarize it maximum 150 words please."
        )

        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
