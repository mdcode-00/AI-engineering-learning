from pydantic import BaseModel, Field
from typing import List

class RedumeRequest(BaseModel):
  resume_text: str = Field(
    min_length=50,
    max_length=20000,
  )

  target_job: str = Field(
    min_length=2,
    max_length=200,
  )

class ResumeAnalysis(BaseModel):
    
    candidate_name: str

    professional_summary: str

    skills: List[str]

    experience: List[str]

    education: List[str]

    strengths: List[str]

    improvements: List[str]

    match_score: int = Field(
        ge=0,
        le=100
    )

    missing_skills: List[str]
    