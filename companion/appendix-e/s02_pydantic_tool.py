"""Make a tool definition from a Pydantic model."""

from openai import pydantic_responses_function_tool
from pydantic import BaseModel, Field

from settings import AI_MODEL, client


class GetHours(BaseModel):
    """Get Willow Creek Library's opening hours for a day."""

    day: str = Field(description="e.g. Monday")


hours_tool = pydantic_responses_function_tool(GetHours, name="get_hours")

response = client.responses.parse(
    model=AI_MODEL,
    input="Is the library open on Sunday?",
    tools=[hours_tool],
    reasoning={"effort": "none"},
)
for item in response.output:
    if item.type == "function_call":
        print(item.name, item.parsed_arguments)
        print("day:", item.parsed_arguments.day)
