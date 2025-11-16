from logging import Manager
from crewai import Agent, Crew, Process, Task,LLM
from crewai.project import CrewBase, agent, crew, task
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
class Debate():
    """Debate crew"""


    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def debater(self) -> Agent:
        return Agent(
            config=self.agents_config['debater'],
            verbose=True,
            llm=llm,
            max_execution_time=30,
            max_retry_limit=3
        )

    @agent
    def judge(self) -> Agent:
        return Agent(
            config=self.agents_config['judge'],
            verbose=True,
            llm=llm,
            max_execution_time=30,
            max_retry_limit=3
        )

    @task
    def propose(self) -> Task:
        return Task(
            config=self.tasks_config['propose'],
        )

    @task
    def oppose(self) -> Task:
        return Task(
            config=self.tasks_config['oppose'],
        )

    @task
    def decide(self) -> Task:
        return Task(
            config=self.tasks_config['decide'],
        )


    @crew
    def crew(self) -> Crew:
        """Creates the Debate crew"""

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
            memory=False,                # Disable OpenAI-based memory (avoids embedding error)
            manager_llm=llm,             # Use Grok as the crew manager
        )
