from pydantic import BaseModel, Field
from agents import Agent
from agents.extensions.models.litellm_model import LitellmModel
from dotenv import load_dotenv
import os



load_dotenv(override=True)
grok_api_key = os.getenv("GROK_API_KEY")

INSTRUCTIONS = (
    "You are a senior researcher tasked with writing a cohesive report for a research query. "
    "You will be provided with the original query, and some initial research done by a research assistant.\n"
    "You should first come up with an outline for the report that describes the structure and "
    "flow of the report. Then, generate the report and return that as your final output.\n"
    "The final output should be in markdown format, and it should not be lengthy and detailed. Aim "
    "for 3-5 pages of content, at least 300 words."
)


class ReportData(BaseModel):
    short_summary: str = Field(description="A short 2-3 sentence summary of the findings.")

    markdown_report: str = Field(description="The final report")

    follow_up_questions: list[str] = Field(description="Suggested topics to research further")


writer_agent = Agent(
    name="Writer agent",
    instructions=INSTRUCTIONS,
    model=LitellmModel(model="xai/grok-4-fast", api_key=grok_api_key),
    output_type=ReportData,
)