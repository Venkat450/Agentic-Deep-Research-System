import os
from typing import Dict

import sendgrid
from sendgrid.helpers.mail import Email, Mail, Content, To
from agents import Agent, function_tool


@function_tool
def send_email(subject: str, html_body: str) -> Dict[str, str]:
    """Send an email with the given subject and HTML body"""
    sg = sendgrid.SendGridAPIClient(api_key=os.environ.get("SENDGRID_API_KEY"))
    from_email = Email("sreevenkat450@gmail.com")  # put your verified sender here
    to_email = To("sreevenkatchintakula@gmail.com")  # put your recipient here
    content = Content("text/html", html_body)
    mail = Mail(from_email, to_email, subject, content).get()
    response = sg.client.mail.send.post(request_body=mail)
    print("Email response", response.status_code)
    return {"status": "success"}


INSTRUCTIONS = """
You are responsible for delivering the final research report via email.

You will receive a completed research report in Markdown format.

Your task:
1. Convert the report into a clean and readable HTML email format.
2. Create an appropriate and descriptive email subject line.
3. Call the send_email tool to send the email.

Important:
Only send one email. The HTML body should be clean, structured, and easy to read.
"""

email_agent = Agent(
    name="Email agent",
    instructions=INSTRUCTIONS,
    tools=[send_email],
    model="gpt-4o-mini",
)
