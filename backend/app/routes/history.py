from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database.connection import get_db
from app.models.models import AnalysisResult, Resume, JobDescription
from app.schemas.schemas import AnalysisResultResponse
from app.utils.logger import setup_logger

logger = setup_logger("history_router")
router = APIRouter(prefix="/api/history", tags=["History"])

@router.get("", response_model=List[AnalysisResultResponse])
def get_analysis_history(db: Session = Depends(get_db)):
    """Retrieves all past resume parsing and scoring results."""
    logger.info("Retrieving all analysis history records.")
    
    results = db.query(AnalysisResult).order_by(AnalysisResult.created_at.desc()).all()
    
    history = []
    for r in results:
        # Load related resume and job description
        resume = db.query(Resume).filter(Resume.id == r.resume_id).first()
        if not resume:
            continue
            
        history.append({
            "id": r.id,
            "resume_id": r.resume_id,
            "jd_id": r.jd_id,
            "filename": resume.filename,
            "overall_score": r.overall_score,
            "score_breakdown": {
                "semantic": r.semantic_score,
                "skills": r.skills_score,
                "experience": r.experience_score,
                "impact": r.impact_score
            },
            "matched_skills": r.matched_skills,
            "missing_skills": r.missing_skills,
            "keyword_density": r.keyword_density,
            "recommendations": r.recommendations,
            "ai_summary": r.ai_summary,
            "parsed_sections": resume.parsed_sections,
            "created_at": r.created_at
        })
        
    return history

@router.get("/{result_id}", response_model=AnalysisResultResponse)
def get_analysis_by_id(result_id: int, db: Session = Depends(get_db)):
    """Retrieves a single past analysis result details by ID."""
    logger.info(f"Retrieving analysis history record with ID: {result_id}")
    
    r = db.query(AnalysisResult).filter(AnalysisResult.id == result_id).first()
    if not r:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis record with ID {result_id} not found."
        )
        
    resume = db.query(Resume).filter(Resume.id == r.resume_id).first()
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Linked resume data has been deleted."
        )
        
    return {
        "id": r.id,
        "resume_id": r.resume_id,
        "jd_id": r.jd_id,
        "filename": resume.filename,
        "overall_score": r.overall_score,
        "score_breakdown": {
            "semantic": r.semantic_score,
            "skills": r.skills_score,
            "experience": r.experience_score,
            "impact": r.impact_score
        },
        "matched_skills": r.matched_skills,
        "missing_skills": r.missing_skills,
        "keyword_density": r.keyword_density,
        "recommendations": r.recommendations,
        "ai_summary": r.ai_summary,
        "parsed_sections": resume.parsed_sections,
        "created_at": r.created_at
    }

@router.delete("/{result_id}", status_code=status.HTTP_200_OK)
def delete_analysis_record(result_id: int, db: Session = Depends(get_db)):
    """Deletes an analysis result and its associated resume and JD data."""
    logger.info(f"Deleting analysis record with ID: {result_id}")
    
    r = db.query(AnalysisResult).filter(AnalysisResult.id == result_id).first()
    if not r:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis record with ID {result_id} not found."
        )
        
    # Delete analysis (foreign keys cascade delete resumes/JDs if configured, let's delete them explicitly to be safe)
    resume = db.query(Resume).filter(Resume.id == r.resume_id).first()
    jd = db.query(JobDescription).filter(JobDescription.id == r.jd_id).first()
    
    db.delete(r)
    if resume:
        db.delete(resume)
    if jd:
        db.delete(jd)
        
    db.commit()
    logger.info(f"Successfully deleted record {result_id} and its associated files.")
    return {"detail": "Record successfully deleted."}
