
import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API = os.getenv("GROQ_API")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

MAX_OUTPUT_TOKENS = int(
    os.getenv(
        "MAX_OUTPUT_TOKENS",
        "500"
    )
)


MAX_MESSAGE_HISTORY = int(
  os.getenv("MAX_HISTORY_MESSAGE" , 20)
)


SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "You are a helpful AI assistant."
)

if not GROQ_API:
    raise ValueError(
        "GROQ_API is not set in the environment variables."
    )
