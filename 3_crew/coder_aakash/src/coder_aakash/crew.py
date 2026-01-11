from crewai import Agent, Crew, Process, Task,LLM
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import SerperDevTool  # optional tool for web search
from crewai_tools import CodeInterpreterTool


import os           
from dotenv import load_dotenv


# Load Grok API key
load_dotenv(override=True)
grok_api_key = os.getenv("GROK_API_KEY")

# Initialize the tool
code_interpreter = CodeInterpreterTool()

# Define your LLM (using Grok instead of OpenAI)
llm = LLM(
    model="grok-code-fast-1",
    temperature=0.7,
    base_url="https://api.x.ai/v1/",
    api_key=grok_api_key
)



@CrewBase
class Coder():
    """Coder crew"""

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    # One click install for Docker Desktop:
    #https://docs.docker.com/desktop/

    @agent
    def coder(self) -> Agent:
        return Agent(
            config=self.agents_config['coder'],
            verbose=True,
            llm = llm,
            allow_code_execution=True,
            code_execution_mode="safe",  # Uses Docker for safety
            max_execution_time=100, 
            max_retry_limit=3 ,
            tools=[code_interpreter]
    )


    @task
    def coding_task(self) -> Task:
        return Task(
            config=self.tasks_config['coding_task'],
        )


    @crew
    def crew(self) -> Crew:
        """Creates the Coder crew"""


        return Crew(
            agents=self.agents, 
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
            memory=False,                # Disable OpenAI-based memory (avoids embedding error)
        )
