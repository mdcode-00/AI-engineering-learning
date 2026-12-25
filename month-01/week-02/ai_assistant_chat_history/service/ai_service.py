from openai import AsyncOpenAI
import logging

from service.config import (
  GROQ_API,
  GROQ_MODEL,
  MAX_OUTPUT_TOKENS,
  MAX_MESSAGE_HISTORY
)
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database.models import Conversation

from service.prompt import get_system_prompt


logger = logging.getLogger(__name__)

# create reusable asynchronous AI clint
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

# # conversation..
# conversations = {}

async def genrate_response(message: str,
conversation_id:str, db:AsyncSession):
  
  if client is None:
    raise RuntimeError(
      "Groq API key is not configured."
    )

  #1. find existing conversation
  result = await db.execute(
    select(Conversation).where(
    Conversation.id == conversation_id
    )
  )

  conversation = result.scalar_one_or_none()

  if conversation is None:

    conversation = Conversation(
      id=conversation_id,
      message=[]
    )

    db.add(conversation)
    await db.flush()

  #3 copy existing history
  history = list(conversation.message or [])

  # 4 Prepare input history
  input_history = history + [
    {
      "role":"user",
      "content": message
    }
  ]
  try:
    logger.info(
      "Using Groq model: %s",
      GROQ_MODEL
    )

    # 5. Call Responses API
    response = await client.responses.create(
      model=GROQ_MODEL,
      instructions=get_system_prompt(),
      input=input_history,
      max_output_tokens=MAX_OUTPUT_TOKENS
    )

    answer = response.output_text

    if not answer:
            raise ValueError(
                "AI returned an empty response."
            )

    history.extend([
      {
        "role":"user",
        "contant":message
      },
      {
        "role": "assistant",
        "contant": answer
      }
    ])

    # 7 Apply maximum history limit 

    if MAX_MESSAGE_HISTORY > 0:

      history = history[-MAX_MESSAGE_HISTORY:]

    # 8 Update database
    conversation.message = history
    await db.commit()

    # 9 Return response and token usage
    usage = response.usage

    return {
      "response": answer,
      "input_tokens": (
        usage.input_tokens if usage else 0
      ),
      "output_tokens": (
       usage.output_tokens if usage else 0
      )
    }
  except Exception:

    await db.rollback()

    logger.exception(
      "Failed to generate AI response"
    )
    raise


  # Retrive Conversatin history 
async def get_conversation(
    db:AsyncSession,
    conversation_id:str
):

  result = await db.execute(
    select(Conversation).where(
      Conversation.id == conversation_id
    )
  )

  conversation = result.scalar_one_or_none()

  if conversation is None:
    return None

  return conversation.message or []


# DELETE conversation 
async def delete_conversation(
    db: AsyncSession,
    conversation_id:str
):

  result = await db.execute(
    select(Conversation).where(
      Conversation.id == conversation_id
    )
  )

  conversation = result.scalar_one_or_none()

  if conversation is None:
   return False

  await db.delete(conversation)

  await db.commit()

  return True
