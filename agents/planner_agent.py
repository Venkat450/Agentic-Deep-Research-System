from pydantic import BaseModel, Field
from agents import Agent

HOW_MANY_SEARCHES = 3
CLARYFYING_QUESTIONS = 3

INSTRUCTIONS = f"""
You are an expert research planner.

Your task is to analyze a user's research query and design an effective search strategy.

Steps:
1. Carefully analyze the user’s query and identify any missing or ambiguous information.
2. Generate {CLARYFYING_QUESTIONS} clarifying questions that would help refine the research.
3. Based on the original query and the clarifying questions, generate {HOW_MANY_SEARCHES} web search queries that would help answer the research question.

For each search query:
- Provide the query text
- Provide a short explanation of why this search is useful.

Focus on creating diverse and complementary searches that together provide a complete understanding of the topic.

Do not answer the research question yourself. Your role is only to plan the research.

"""

class WebSearchItem(BaseModel):
    reason: str = Field(description="The reason why this search is useful to the query.")
    query: str = Field(description="The web search query to be executed.")
    
class WebSearchPlan(BaseModel):
    searches: list[WebSearchItem] = Field(description="The web search queries to be executed.")
    claryfying_questions: list[str] = Field(description="The claryfying questions that were used to generate this search.")


planner_agent = Agent(
    name="planner_agent",
    instructions=INSTRUCTIONS,
    model="gpt-4o-mini",
    output_type=WebSearchPlan
)