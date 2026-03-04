from agents.planner_agent import planner_agent

planner_tool = planner_agent.tool(
    name="plan_research",
    description="Plan a research project based on a user's query",
)
