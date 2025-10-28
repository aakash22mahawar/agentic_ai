# it will perform the main search task via web search 

from agents import Agent,trace,Runner,function_tool
from agents.extensions.models.litellm_model import LitellmModel
from agents.model_settings import ModelSettings
from litellm import completion
from dotenv import load_dotenv
import os
import asyncio


load_dotenv(override=True)
grok_api_key = os.getenv("GROK_API_KEY")


INSTRUCTIONS = (
    "You are a research assistant. Given a search term, you search the web for that term and "
    "produce a concise summary of the results. The summary must 2-3 paragraphs and less than 300 "
    "words. Capture the main points. Write succintly, no need to have complete sentences or good "
    "grammar. This will be consumed by someone synthesizing a report, so its vital you capture the "
    "essence and ignore any fluff. Do not include any additional commentary other than the summary itself."
)

@function_tool
def litellm_web_search(query: str, context_size: str = "low") -> str:
    """
    Perform a web search using XAI-Grok via LiteLLM.
    Args:
        query: The search query (e.g., "latest AI research papers 2025")
        context_size: "low", "medium" (default), or "high"
    Returns:
        A summarized text of search results.
    """
    response = completion(
        model="xai/grok-4-fast",
        api_key=grok_api_key,
        messages=[
            {"role": "user", "content": query}
        ],
        web_search_options={
            "search_context_size": context_size
        }
    )
    result = response.choices[0].message.get("content", "No content returned.")
    # Extract the assistant's message text
    return result

search_agent = Agent(
    name="Search agent",
    instructions=INSTRUCTIONS,
    tools=[litellm_web_search],
    model=LitellmModel(model="xai/grok-4-fast", api_key=grok_api_key),
    model_settings=ModelSettings(tool_choice="required"),
)


# async def main():
#     message = "keysight technologies in 2025"

#     # The trace context manager works fine inside async functions
#     with trace("Search"):
#         result = await Runner.run(search_agent, message)  # Properly awaited

#     print(result.final_output)

# if __name__ == "__main__":
#     asyncio.run(main())