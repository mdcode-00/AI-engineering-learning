import logging
import uuid

from fastapi import FastAPI, Request

from routes.chat_routes import route as chat_router
from contextlib import asynccontextmanager
from database.Session import init_db, engine
from routes.chat_routes import route as chat_router


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format=(
        "%(asctime)s - %(levelname)s - "
        "%(name)s - %(message)s"
    )
)

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):

   logger.info("Initializing database...")

   await init_db()

   logger.info("Database initialized successfully")
   yield

   logger.info("Closing database connections")

   await engine.dispose()

   logger.info("Application shutdown completed")


app= FastAPI(
  title="AI ChatBot API",
  description="Conversation-based AI Chatbot using Groq and SQLAlchemy",
  version="1.0.0",
  lifespan=lifespan
)


# request Id middleware
@app.middleware("http")
async def request_id_middleware(
  request: Request,
  call_next
):
  request_id = str(uuid.uuid4())

  # Attach a unique request ID to the request state for tracebility and logging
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