from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database.connection import get_db
from app.models.models import Resume, JobDescription, AnalysisResult
from app.schemas.schemas import RankingResponse, RankingItem
from app.services.parser_service import extract_text_from_pdf, extract_text_from_docx, parse_sections
from app.services.scoring_service import analyze_resume_against_jd
from app.services.skill_service import extract_skills
from app.utils.logger import setup_logger
import os

logger = setup_logger("rank_router")
router = APIRouter(prefix="/api/analyze/rank", tags=["Ranking"])

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
ALLOWED_EXTENSIONS = {".pdf", ".docx"}

@router.post("", response_model=RankingResponse)
async def rank_resumes(
    files: List[UploadFile] = File(..., description="List of resumes to upload & rank"),
    jd_title: str = Form(..., description="Job Title"),
    jd_text: str = Form(..., description="Job Description Raw Text"),
    db: Session = Depends(get_db)
):
    """
    Uploads multiple resumes, parses and analyzes each of them against
    a single Job Description, and returns a sorted ranked list of candidates.
    """
    logger.info(f"Received batch ranking request for {len(files)} files against job: {jd_title}")
    
    # 1. Create and save the single Job Description
    jd_skills = extract_skills(jd_text)
    db_jd = JobDescription(
        title=jd_title,
        raw_text=jd_text,
        extracted_skills=jd_skills
    )
    db.add(db_jd)
    db.commit()
    db.refresh(db_jd)
    
    rankings: List[RankingItem] = []
    
    # 2. Iterate and process each file safely
    for file in files:
        # Validate filename
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            logger.warning(f"File {file.filename} skipped: Unsupported format '{ext}'")
            continue
            
        try:
            # Read file with size check
            file_bytes = b""
            chunk_size = 8192
            is_oversized = False
            while True:
                chunk = await file.read(chunk_size)
                if not chunk:
                    break
                file_bytes += chunk
                if len(file_bytes) > MAX_FILE_SIZE:
                    is_oversized = True
                    break
                    
            if is_oversized:
                logger.warning(f"File {file.filename} skipped: Size exceeds 5MB limit")
                continue
                
            # Parse text
            if ext == ".pdf":
                raw_text = extract_text_from_pdf(file_bytes)
            else:
                raw_text = extract_text_from_docx(file_bytes)
                
            parsed_sections = parse_sections(raw_text)
            
            # Save Resume record
            db_resume = Resume(
                filename=file.filename,
                raw_text=raw_text,
                parsed_sections=parsed_sections
            )
            db.add(db_resume)
            db.commit()
            db.refresh(db_resume)
            
            # Analyze resume
            report = analyze_resume_against_jd(raw_text, parsed_sections, jd_text)
            
            # Save analysis result
            db_result = AnalysisResult(
                resume_id=db_resume.id,
                jd_id=db_jd.id,
                overall_score=report["overall_score"],
                semantic_score=report["score_breakdown"]["semantic"],
                skills_score=report["score_breakdown"]["skills"],
                experience_score=report["score_breakdown"]["experience"],
                impact_score=report["score_breakdown"]["impact"],
                matched_skills=report["matched_skills"],
                missing_skills=report["missing_skills"],
                keyword_density=report["keyword_density"],
                recommendations=report["recommendations"],
                ai_summary=report["ai_summary"]
            )
            db.add(db_result)
            db.commit()
            db.refresh(db_result)
            
            # Add to temporary ranking collection
            rankings.append(
                RankingItem(
                    resume_id=db_resume.id,
                    filename=db_resume.filename,
                    overall_score=db_result.overall_score,
                    score_breakdown={
                        "semantic": db_result.semantic_score,
                        "skills": db_result.skills_score,
                        "experience": db_result.experience_score,
                        "impact": db_result.impact_score
                    },
                    matched_skills=db_result.matched_skills,
                    missing_skills=db_result.missing_skills,
                    ai_summary=db_result.ai_summary
                )
            )
            
        except Exception as e:
            # Gracefully log error for this file and continue processing the rest
            logger.error(f"Failed to process file '{file.filename}' in rank batch: {e}")
            continue
            
    if not rankings:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="None of the uploaded files were successfully parsed or processed."
        )
        
    # Sort rankings in descending order of overall score
    rankings.sort(key=lambda x: x.overall_score, reverse=True)
    
    return RankingResponse(
        job_title=jd_title,
        rankings=rankings
    )
