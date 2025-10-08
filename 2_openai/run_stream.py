import asyncio
from dotenv import load_dotenv
from agents import Agent, Runner, trace
from agents.extensions.models.litellm_model import LitellmModel
from openai.types.responses import ResponseTextDeltaEvent
import os
# The usual starting point

load_dotenv(override=True)
grok_api_key = os.getenv("GROK_API_KEY")


history_tutor_agent = Agent(
    name="History Tutor",
    handoff_description="Specialist agent for historical questions",
    instructions="You provide assistance with historical queries. Explain important events and context clearly.",
    model=LitellmModel(model="xai/grok-4-fast", api_key=grok_api_key),
)

math_tutor_agent = Agent(
    name="Math Tutor",
    handoff_description="Specialist agent for math questions",
    instructions="You provide help with math problems. Explain your reasoning at each step and include examples",
    model=LitellmModel(model="xai/grok-4-fast", api_key=grok_api_key),
)

triage_agent = Agent(
    name="Triage Agent",
    instructions="You determine which agent to use based on the user's homework question",
    model=LitellmModel(model="xai/grok-4-fast", api_key=grok_api_key),
    handoffs=[history_tutor_agent, math_tutor_agent]
)


async def main():
    result = Runner.run_streamed(triage_agent, "I want to solve the following equation: '2x^2 -32 = 16'")
    async for event in result.stream_events():
        if event.type == "raw_response_event" and isinstance(event.data, ResponseTextDeltaEvent):
            print(event.data.delta, end="", flush=True)

if __name__ == "__main__":
    asyncio.run(main())