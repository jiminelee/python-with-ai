"""A tool that changes something must ask the person first."""

import json

from settings import AI_MODEL, client

LOANS = {
    "dune": {"renewals_used": 1, "has_hold": False},
    "matilda": {"renewals_used": 2, "has_hold": False},
    "kindred": {"renewals_used": 0, "has_hold": True},
}

RENEW_TOOL = {
    "type": "function",
    "name": "renew_book",
    "description": "Renew one of the member's borrowed books.",
    "parameters": {
        "type": "object",
        "properties": {"title": {"type": "string"}},
        "required": ["title"],
        "additionalProperties": False,
    },
}


def renew_book(title: str) -> str:
    loan = LOANS.get(title.strip().lower())
    if loan is None:
        return f"{title} isn't on this member's account."
    if loan["has_hold"]:
        return f"Can't renew {title}: someone has placed a hold on it."
    if loan["renewals_used"] >= 2:
        return f"Can't renew {title}: it has already been renewed twice."

    answer = input(f"Renew '{title}' now? (y/n) ").strip().lower()
    if answer not in ("y", "yes"):
        return "The member decided not to renew."
    loan["renewals_used"] += 1
    return f"Renewed {title}. Renewals used: {loan['renewals_used']} of 2."


def answer_renewal_request(question: str) -> str:
    instructions = "You help members renew books. Be brief."
    items = [{"role": "user", "content": question}]
    response = client.responses.create(
        model=AI_MODEL,
        instructions=instructions,
        input=items,
        tools=[RENEW_TOOL],
        reasoning={"effort": "none"},
    )
    items += response.output
    calls = [item for item in response.output
             if item.type == "function_call"]
    if not calls:
        return response.output_text

    for call in calls:
        if call.name != "renew_book":
            result = f"Unknown tool: {call.name}"
        else:
            try:
                title = json.loads(call.arguments)["title"]
                result = renew_book(title)
            except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
                result = "Bad arguments for renew_book."
        items.append({
            "type": "function_call_output",
            "call_id": call.call_id,
            "output": result,
        })
    final = client.responses.create(
        model=AI_MODEL,
        instructions=instructions,
        input=items,
        reasoning={"effort": "none"},
    )
    return final.output_text


if __name__ == "__main__":
    questions = [
        "Please renew Dune.",
        "Renew Kindred for me.",
        "Can you renew Dune again?",
    ]
    for question in questions:
        print("Member:", question)
        print("AI:", answer_renewal_request(question), "\n")
