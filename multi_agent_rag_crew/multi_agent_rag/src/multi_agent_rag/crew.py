from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from dotenv import load_dotenv
from crewai.tools import tool
import os
from dotenv import load_dotenv
from litellm import completion

from multi_agent_rag.tools.weaviate_tool import MovieWeaviateTool
from crewai_tools import CodeInterpreterTool

from pydantic import BaseModel, Field
from typing import List, Optional
import json

# Initialize the tool
code_interpreter = CodeInterpreterTool()


# Load Grok API key early
load_dotenv(override=True)
grok_api_key = os.getenv("GROK_API_KEY")


class MovieInsights(BaseModel):
    title: str = Field(description="Movie title")
    cast: List[str] = Field(description="Top cast members")
    budget: Optional[int] = Field(None, description="Budget in USD")
    revenue: Optional[int] = Field(None, description="Box-office revenue in USD")
    critic_reviews: List[str] = Field([], description="Critic reviews for the movie")
    rotten_tomatoes: Optional[int] = Field(None, description="Rotten Tomatoes score")
    source_url: Optional[str] = Field(None, description="URL of source for verification")

@tool("litellm_web_search")
def litellm_web_search(query: str, context_size: str = "low") -> MovieInsights:
    """
    Perform a web search via LiteLLM and return structured JSON.
    """
    response = completion(
        model="xai/grok-4-fast",
        api_key=grok_api_key,
        temperature=0.7,
        messages=[{"role": "user", "content": query}],
        response_format=MovieInsights,  # forces JSON output
        extra_body={
            "web_search": {
                "enable": True,
                "context_size": context_size
            }
        }
    )

     # Extract raw JSON text from model output
    raw_json = response.choices[0].message.get("content", "No content returned.")
    return json.loads(raw_json)


# Main LLM used by CrewAI agents
llm = LLM(
    model="grok-4-fast",
    temperature=0.7,
    base_url="https://api.x.ai/v1/",
    api_key=grok_api_key
)

@CrewBase
class MovieRagCrew:
    """Movie Metadata RAG Crew"""

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    # --------------------------- AGENTS --------------------------- #

    @agent
    def doc_rag_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["doc_rag_agent"],     # movie metadata RAG agent
            tools=[MovieWeaviateTool()],                         # custom Weaviate tool
            verbose=True,
            llm=llm,
            max_execution_time=60,
            max_retry_limit=3,
        )

    @agent
    def web_search_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["web_search_agent"],   # external movie info agent
            tools=[litellm_web_search],                         # litellm for web search
            verbose=True,
            llm=llm,
            max_execution_time=300,
            max_retry_limit=3,
            respect_context_window= True
        )

    @agent
    def research_analysis_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["research_analysis_agent"],                     
            verbose=True,
            llm=llm,
            max_execution_time=200,
            respect_context_window= True
        )    

    @agent
    def coding_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["coding_agent"],       # python/code agent
            tools=[code_interpreter],  # code interpreter tool
            verbose=True,
            llm=llm,
            max_execution_time=100,
            code_execution_mode="safe",  # Uses Docker for safety
            allow_code_execution=True
        )

    # --------------------------- TASKS --------------------------- #

    @task
    def fetch_docs_task(self) -> Task:
        return Task(
            config=self.tasks_config["fetch_docs_task"],
        )

    @task
    def web_search_task(self) -> Task:
        return Task(
            config=self.tasks_config["web_search_task"],
        )

    @task
    def movie_summary_task(self) -> Task:
        return Task(
            config=self.tasks_config["movie_summary_task"],
            #output_file="output/movie_summary.md",
        )

    @task
    def visualization_task(self) -> Task:
        return Task(
            config=self.tasks_config["visualization_task"],
            #output_file="output/movie_viz.py",
        )

    # --------------------------- CREW --------------------------- #

    @crew
    def crew(self) -> Crew:
        """Creates the Movie Metadata Agentic RAG Crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,     # manager agent controls flow
            verbose=True,
            manager_llm=llm    # strong reasoning model for management
        )
