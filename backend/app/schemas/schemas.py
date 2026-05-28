from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime

class ResumeBase(BaseModel):
    filename: str

class ResumeCreate(ResumeBase):
    raw_text: str
    parsed_sections: Optional[Dict[str, str]] = None

class ResumeResponse(ResumeBase):
    id: int
    parsed_sections: Optional[Dict[str, str]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class JobDescriptionCreate(BaseModel):
    title: str
    raw_text: str

class JobDescriptionResponse(BaseModel):
    id: int
    title: str
    raw_text: str
    extracted_skills: Optional[List[str]] = None
    created_at: datetime

    class Config:
        from_attributes = True

class ScoreBreakdown(BaseModel):
    semantic: float = Field(..., description="Semantic text similarity score using TF-IDF and Cosine Similarity (40%)")
    skills: float = Field(..., description="Weighted match score for required vs parsed skills (40%)")
    experience: float = Field(..., description="ATS structure / experience presence score (10%)")
    impact: float = Field(..., description="Strength scoring based on action verbs and metrics (10%)")

class KeywordDensityItem(BaseModel):
    keyword: str
    resume_count: int
    jd_count: int

class AISummarySchema(BaseModel):
    strengths: List[str]
    weaknesses: List[str]
    evaluation: str

class AnalysisResultResponse(BaseModel):
    id: int
    resume_id: int
    jd_id: int
    filename: str
    overall_score: float
    score_breakdown: ScoreBreakdown
    matched_skills: List[str]
    missing_skills: List[str]
    keyword_density: List[KeywordDensityItem]
    recommendations: List[str]
    ai_summary: Optional[AISummarySchema] = None
    parsed_sections: Optional[Dict[str, str]] = None
    created_at: datetime

    class Config:
        from_attributes = True

class RankingItem(BaseModel):
    resume_id: int
    filename: str
    overall_score: float
    score_breakdown: ScoreBreakdown
    matched_skills: List[str]
    missing_skills: List[str]
    ai_summary: Optional[AISummarySchema] = None

class RankingResponse(BaseModel):
    job_title: str
    rankings: List[RankingItem]
