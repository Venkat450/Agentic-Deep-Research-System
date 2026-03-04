from agents.writter_agent import writer_agent

writer_tool = writer_agent.tool(
    name="write_report",
    description="Write a report based on the given research",
)