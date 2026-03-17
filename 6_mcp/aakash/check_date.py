import asyncio
import sys
from agents import Agent, Runner
from agents.mcp import MCPServerStdio
from agents.extensions.models.litellm_model import LitellmModel
from dotenv import load_dotenv
import os

load_dotenv(override=True)
grok_api_key = os.getenv("GROK_API_KEY")

asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

async def main():
    date_server_params = {
        "command": sys.executable,
        "args": ["date_mcp.py"]
    }

    async with MCPServerStdio(params=date_server_params) as server:
        agent = Agent(
            name="DateAgent",
            instructions="If the user asks for today's date, use the get_current_date tool.",
            model=LitellmModel(model="xai/grok-4-fast", api_key=grok_api_key),
            mcp_servers=[server],
        )

        result = await Runner.run(
            agent,
            "What is today's date?"
        )

        print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
