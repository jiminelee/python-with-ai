"""Give the model a tool and see what it sends back."""

from library_tools import TOOLS
from settings import AI_MODEL, client

response = client.responses.create(
    model=AI_MODEL,
    input="Is the library open on Sunday?",
    tools=TOOLS,
    reasoning={"effort": "none"},
)

for item in response.output:
    print(item.type)
    if item.type == "function_call":
        print("  name:", item.name)
        print("  arguments:", item.arguments)
        print("  call_id:", item.call_id)
print("output_text:", repr(response.output_text))
