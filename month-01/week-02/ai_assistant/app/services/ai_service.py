
from openai import AsyncOpenAI

from app.services.config import (
    GROQ_API,
    GROQ_MODEL,
    MAX_OUTPUT_TOKENS
)

from app.services.prompt import get_system_prompt


# Create reusable asynchronous AI client
client = (
    AsyncOpenAI(
        api_key=GROQ_API,
        base_url="https://api.groq.com/openai/v1",
        timeout=30.0,
        max_retries=0
    )
    if GROQ_API
    else None
)


async def genrate_response(message: str):

    if client is None:
        raise RuntimeError(
            "Groq API key is not configured."
        )

    # Debugging information
    print("Using Groq model:", repr(GROQ_MODEL))

    result = await client.chat.completions.create(

        model=GROQ_MODEL,

        messages=[
            {
                "role": "system",
                "content": get_system_prompt()
            },
            {
                "role": "user",
                "content": message
            }
        ],

        max_completion_tokens=MAX_OUTPUT_TOKENS
    )

    answer = result.choices[0].message.content or ""

    usage = result.usage

    return {
        "response": answer,

        "input_tokens": (
            usage.prompt_tokens if usage else 0
        ),

        "output_tokens": (
            usage.completion_tokens if usage else 0
        )
    }
