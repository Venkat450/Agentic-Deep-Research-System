from agents.email_agent import email_agent

email_tool = email_agent.tool(
    name="send_email",
    description="Send an email with the given subject and HTML body",
    
)

    