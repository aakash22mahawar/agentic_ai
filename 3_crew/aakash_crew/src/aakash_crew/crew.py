from logging import Manager
from crewai import Agent, Crew, Process, Task,LLM
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import SerperDevTool  # optional tool for web search
import os           
from dotenv import load_dotenv


# Load Grok API key
load_dotenv(override=True)
grok_api_key = os.getenv("GROK_API_KEY")

# Define your LLM (using Grok instead of OpenAI)
llm = LLM(
    model="grok-4-fast",
    temperature=0.7,
    base_url="https://api.x.ai/v1/",
    api_key=grok_api_key
)


@CrewBase
class MyAwesomeCrew():
    """MyAwesomeCrew crew"""

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    # ===== AGENTS =====
    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config['researcher'],
            verbose=True,
            llm=llm,
            max_execution_time=30,
            max_retry_limit=3
        )

    @agent
    def decision_maker(self) -> Agent:
        return Agent(
            config=self.agents_config['decision_maker'],
            verbose=True,
            llm=llm,
            max_execution_time=30,
            max_retry_limit=3
        )

    # ===== TASKS =====
    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task'],
        )

    @task
    def decision_task(self) -> Task:
        return Task(
            config=self.tasks_config['decision_task'],
            output_file='output/report_aakash.md' # This is the file that will be contain the final report.
        )

    # ===== CREW =====
    @crew
    def crew(self) -> Crew:
        """Creates the MyAwesomeCrew crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,  # researcher → decision_maker
            verbose=True,
            memory=False,                # Disable OpenAI-based memory (avoids embedding error)
            manager_llm=llm,             # Use Grok as the crew manager
        )
