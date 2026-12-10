import logging


from fastapi import APIRouter, Request, HTTPException
from openai import (
  AuthenticationError,
  RateLimitError,
  APITimeoutError,
  APIConnectionError,
  APIStatusError,
)

from app.schemas.chat_schema import (
  ChatRequest,
  ChatResponse,
)

from app.services.ai_service import genrate_response

router = APIRouter()

logger = logging.getLogger(__name__)

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(
  request: ChatRequest,
  http_request: Request
):
  request_id = http_request.state.request_id

  try: 
    logger.info(
      "Processing chat request: %s",
      request_id
    )

    result = await genrate_response(
      request.message
    )

    return ChatResponse(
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

    logger.exception("AI rate limit exceeded")

    raise HTTPException(
      status_code=429,
      detail="AI provider rate limit exceeded"
    )
  except APIConnectionError:

    logger.exception("AI connection failed")

    raise HTTPException(
      status_code=503,
      detail="Unable to connect to AI provider"
    )

  except APIStatusError as e:

    logger.error("Groq status code: %s", e.status_code)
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