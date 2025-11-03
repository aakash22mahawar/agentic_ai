from crewai import Agent, Crew, LLM
from crewai_tools import SerperDevTool

search_tool = SerperDevTool()
print(search_tool)



# researcher = Agent(
#     name="Researcher",
#     role="Finds web info",
#     tools=[search_tool],
# )

# crew = Crew(agents=[researcher])
# crew.run("Find the latest advancements in xai aka grok models")
