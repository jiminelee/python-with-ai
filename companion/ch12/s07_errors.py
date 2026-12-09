"""Turn every kind of API error into a message a person can act on."""

from openai import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    NotFoundError,
    RateLimitError,
)

from settings import AI_MODEL, client


def safe_ask(prompt: str, model: str = AI_MODEL, timeout: float = 600) -> str:
    # The same client, with a time limit for this call only.
    timed_client = client.with_options(timeout=timeout)
    try:
        response = timed_client.responses.create(
            model=model, input=prompt, reasoning={"effort": "none"}
        )
    except APITimeoutError:
        return "The AI took too long. Try a shorter question."
    except APIConnectionError:
        return "Can't reach the AI server. Is Ollama running?"
    except NotFoundError:
        return f"No model named '{model}'. Check AI_MODEL in .env."
    except AuthenticationError:
        return "The API key was rejected. Check AI_API_KEY in .env."
    except RateLimitError:
        return "Too many requests (or spend limit hit). Wait and try again."
    except BadRequestError as error:
        return f"The request was rejected: {error}"
    except APIError as error:
        return f"The AI server returned an error: {error}"
    return response.output_text


if __name__ == "__main__":
    print(safe_ask("What is a library? One sentence."))
    print(safe_ask("What is a library?", model="qwen9:99b"))
    print(safe_ask("Write a poem about libraries.", timeout=0.05))
