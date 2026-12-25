import logging
import uuid
from fastapi import APIRouter, Request, HTTPException, Depends
from openai import AuthenticationError, RateLimitError,APITimeoutError,APIConnectionError,APIStatusError
from sqlalchemy.ext.asyncio import AsyncSession
from database.Session import get_db


from schema.chat_schema import (ChatRequest,ChatResponse,ChatHistoryResponse, DeleteConversationResponse)
from service.ai_service import genrate_response,get_conversation,delete_conversation

route = APIRouter()

logger = logging.getLogger(__name__)

@route.post("/chat", response_model=ChatResponse)
async def chat_endpoint(
  request: ChatRequest,
  http_request:Request,
  db:AsyncSession = Depends(get_db)
):
  request_id = http_request.state.request_id

  # Generate conversation ID automatically
  conversation_id = (
        request.conversation_id
        or str(uuid.uuid4())
    )


  try:
    logger.info(
      "Processing chat request: %s",
      request_id
    )

    result = await genrate_response(
      db=db,
     conversation_id=conversation_id,
      message=request.message
    )

    return ChatResponse(
      conversation_id=conversation_id,
      response=result["response"],
      input_token=result["input_tokens"],
      output_token=result["output_tokens"],
      request_id=request_id
    )

  except AuthenticationError:

    logger.exception("AI authentication failed")

    raise HTTPException(
      status_code=502,
      detail="AI provider authentication failed"
    )
  except RateLimitError:
    logger.exception("AI rate limit exceeded")

    raise HTTPException(
      status_code=429,
      detail="AI provider rate limit exceeded"
    )

  except APITimeoutError:
    logger.exception("AI request timed out")

    raise HTTPException(
      status_code=504,
      detail="AI provider request timed out"
    )
  except APIConnectionError:
    logger.exception("AI connection failed")

    raise HTTPException(
      status_code=503,
      detail="Unable to connect to Ai provider"
    )

  except APIStatusError as e:
    logger.error("Groq status code: %s" , e.status_code)
    logger.error("Groq error details: %s", e.message)
    logger.error("Groq response body: %s", e.body)

    raise HTTPException(
      status_code=502,
      detail="AI provider returned an error"
    )

  except RuntimeError:
    logger.exception("AI configuration error")

    raise HTTPException(
      status_code=500,
      detail="AI service is not configured correctly"
    )
  except Exception:
    logger.exception(
      "Unexpected error. Request ID: %s",
      request_id
    )
    raise HTTPException(
      status_code=500,
      detail="Internal server error"
    )

@route.get(
  "/chat/{conversation_id}/history",
  response_model=ChatHistoryResponse
)
async def chat_history_endpoint(
  conversation_id:str,
  db:AsyncSession = Depends(get_db)
):

# Important: await the async function

  history = await get_conversation(
    db=db,
    conversation_id=conversation_id
  )


  if history is None:
    raise HTTPException(
      status_code=404,
      detail="Coversation not found"
    )

  return ChatHistoryResponse(
    conversation_id=conversation_id,
    message=history,
    total_message=len(history)
  )


# Delete: Clear conversation history 

@route.delete(
  "/chat/{conversation_id}",
  response_model=DeleteConversationResponse
)
async def delete_chat_endpoint(
  conversation_id:str,
  db:AsyncSession = Depends(get_db)
):
  delete = await delete_conversation(
    db,
    conversation_id
  )

  if not delete:
    raise HTTPException(
      status_code=404,
      detail="Conversation not found"
    )

  return DeleteConversationResponse(
    conversation_id=conversation_id,
    message="Conversation delete successfully"
  )
