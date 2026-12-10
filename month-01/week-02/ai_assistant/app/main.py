import logging
import uuid

from fastapi import FastAPI, Request

from app.routers.chat_routes import router as chat_router

# Configure logging
logging.basicConfig(
  level=logging.INFO,
  format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# Create FastAPI application 
app = FastAPI(
  title="AI Assistant API",
  description="AI-powered chatbot backend using FastAPI and" \
  "OpenAI",
  version="1.0.0"
)

# Request ID middleware
@app.middleware("http")
async def request_id_middleware(
  request: Request,
  call_next
):
  request_id  = str(uuid.uuid4())

  # Attach a unique request ID to the request state for traceability and logging
  request.state.request_id = request_id

  response = await call_next(request)

  response.headers["X-Request-ID"] = request_id

  logger.info(
    "%s %s - Request ID: %s - Status Code: %s",
    request.method,
    request.url.path,
    request_id,
    response.status_code
  )

  return response



# Health check endpoint
@app.get("/health")
async def health():

    return {
        "status": "healthy",
        "message": "AI Assistant API is running"
    }


# Register chat routes
app.include_router(
    chat_router,
    tags=["AI Chat"]
)