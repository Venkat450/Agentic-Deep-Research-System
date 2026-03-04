from agents import Agent, WebSearchTool, Runner, ModelSettings
from dotenv import load_dotenv
from pydantic import BaseModel

INSTRUCTIONS =  (
    "You are a research assistant. Given a search term, and 3 claryfying queries, you search the web for that term and "
    "produce a concise summary of the results that answers the 3 claryfying queries. The summary must 2-3 paragraphs and less than 300 "
    "words. Capture the main points and answer the 3 claryfying queries. Write succintly, no need to have complete sentences or good "
    "grammar. This will be consumed by someone synthesizing a report, so its vital you capture"
    "the essence and ignore any fluff. Do not include any additional commentary other than the summary itself."
)

search_agent= Agent(
    name="search_agent",
    instructions=INSTRUCTIONS,
    tools=[WebSearchTool(search_context_size="low")],
    model="gpt-4o-mini",
    model_settings=ModelSettings(tool_choice="required"),
)
