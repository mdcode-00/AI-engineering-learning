import json 
from openai import AsyncOpenAI


from app.services.config import (
  GROQ_API,
  GROQ_MODEL,
  MAX_OUTPUT_TOKENS
)

from app.services.prompt import get_system_prompt
from app.schemas.resume import ResumeAnalysis

# create resualbe asynchronouse AI cient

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

async def analyzer_resume(
    resume_text: str,
    target_job: str
):
  if client is None:
    raise RuntimeError(
      "Groq API key is not configured."
    )
  print("Using Groq model:", repr(GROQ_MODEL))

  message = f"""
Analyze the following resume.

Target Job:
{target_job}

Resume:
{resume_text}
"""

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
    max_completion_tokens=MAX_OUTPUT_TOKENS,
  )

  answer = result.choices[0].message.content or ""

  if not answer.strip():
    raise ValueError(
      "AI returned an empty response."
    )
  try:
    parsed_data = json.loads(answer)

    analysis = ResumeAnalysis.model_validate(parsed_data)
  except (json.JSONDecodeError, ValueError) as error:
    raise ValueError(
      f"Invalid Ai response: {error}"
    )from error
  usage = result.usage

  return {
    "analysis": analysis.model_dump(),
    "input_token": (usage.prompt_tokens if usage else 0),
    "output_token": (usage.completion_tokens if usage else 0)
  }
