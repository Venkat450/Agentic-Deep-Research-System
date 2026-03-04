from agents.search_agent import search_agent

search_tool = search_agent.tool(
    name="search_web",
    description="Search the web for the given query",
)