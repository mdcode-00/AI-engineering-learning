from fastapi import FastAPI, HTTPException

from openai import OpenAIError

from app.schemas.resume import RedumeRequest
from app.services.ai_service import analyzer_resume

app = FastAPI(
  title="AI Resume Analyzer Api",
  version="1.0.0"
)

@app.get("/")
async def home():
  return {
    "message": "Ai Resume Analyzer API is running" 
  }

@app.post("/resume/analyzer")
async def resume_analyzer(request: RedumeRequest):
  try:
    result = await analyzer_resume(
      resume_text = request.resume_text,
      target_job=request.target_job
    )
    return result
  except ValueError as error:
    raise HTTPException(
      status_code=422,
      detail=str(error)
    )

  
  except OpenAIError as error:

    print("GROQ API ERROR:", repr(error))

    raise HTTPException(
        status_code=502,
        detail="Groq AI service failed. Check server logs."
    )

  
  except RuntimeError:
    raise HTTPException(
      status_code=500,
      detail="AI service configuration error."
    )