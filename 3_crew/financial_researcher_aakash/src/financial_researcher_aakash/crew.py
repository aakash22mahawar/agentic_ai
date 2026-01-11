# src/financial_researcher/crew.py
from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from crewai.tools import tool

import os
from dotenv import load_dotenv

from litellm import completion


# Load Grok API key early
load_dotenv(override=True)
grok_api_key = os.getenv("GROK_API_KEY")


@tool("litellm_web_search")
def litellm_web_search(query: str, context_size: str = "low") -> str:
    """
    Perform a web search via LiteLLM.
    """
    response = completion(
        model="xai/grok-4-fast",
        api_key=grok_api_key,
        messages=[{"role": "user", "content": query}],
        extra_body={
            "web_search": {
                "enable": True,
                "context_size": context_size
            }
        }
    )

    result = response.choices[0].message.get("content", "No content returned.")
    return result


# Main LLM used by CrewAI agents
llm = LLM(
    model="grok-4-fast",
    temperature=0.7,
    base_url="https://api.x.ai/v1/",
    api_key=grok_api_key
)


@CrewBase
class ResearchCrew():
    """Research crew for comprehensive topic analysis and reporting"""

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['researcher'],
            verbose=True,
            tools=[litellm_web_search],
            llm=llm,
            max_execution_time=300,
            max_retry_limit=3,
            respect_context_window= False
        )

    @agent
    def analyst(self) -> Agent:
        return Agent(
            config=self.agents_config['analyst'],
            verbose=True,
            llm=llm,
            max_execution_time=30,
            max_retry_limit=3
        )

    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task']
        )

    @task
    def analysis_task(self) -> Task:
        return Task(
            config=self.tasks_config['analysis_task'],
            output_file='output/report.md'
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
            manager_llm=llm
        )
