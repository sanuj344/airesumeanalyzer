from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.models.models import Resume, JobDescription, AnalysisResult
from app.schemas.schemas import AnalysisResultResponse
from app.services.parser_service import extract_text_from_pdf, extract_text_from_docx, parse_sections
from app.services.scoring_service import analyze_resume_against_jd
from app.services.skill_service import extract_skills
from app.utils.logger import setup_logger
import os

logger = setup_logger("analyze_router")
router = APIRouter(prefix="/api/analyze", tags=["Analysis"])

# Allowed constraints
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
ALLOWED_EXTENSIONS = {".pdf", ".docx"}

def validate_file(file: UploadFile):
    """Validates file type and size constraints."""
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        logger.warning(f"File validation failed: Unsupported extension {ext}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type. Only PDF and DOCX files are allowed."
        )

async def read_file_with_size_limit(file: UploadFile) -> bytes:
    """Reads file asynchronously while strictly enforcing size limit."""
    file_bytes = b""
    chunk_size = 8192
    
    while True:
        chunk = await file.read(chunk_size)
        if not chunk:
            break
        file_bytes += chunk
        if len(file_bytes) > MAX_FILE_SIZE:
            logger.warning(f"File validation failed: Upload exceeds max size")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File is too large. Maximum size allowed is 5MB."
            )
            
    return file_bytes

@router.post("", response_model=AnalysisResultResponse)
async def analyze_resume(
    file: UploadFile = File(..., description="Resume PDF or DOCX file"),
    jd_title: str = Form(..., description="Job Title"),
    jd_text: str = Form(..., description="Job Description Raw Text"),
    db: Session = Depends(get_db)
):
    """
    Accepts an uploaded resume file and Job Description.
    Extracts text, parses sections, computes comprehensive scoring,
    saves structured results to the database, and returns the analysis.
    """
    logger.info(f"Received analysis request for file: {file.filename}")
    
    # 1. Validate file extension
    validate_file(file)
    
    # 2. Read file with size check
    file_bytes = await read_file_with_size_limit(file)
    
    # 3. Text Extraction
    ext = os.path.splitext(file.filename)[1].lower()
    try:
        if ext == ".pdf":
            raw_text = extract_text_from_pdf(file_bytes)
        else:
            raw_text = extract_text_from_docx(file_bytes)
    except ValueError as e:
        logger.error(f"Text extraction error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected parsing error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while parsing the resume."
        )

    # 4. Section Parsing
    parsed_sections = parse_sections(raw_text)
    
    # 5. Save Resume to DB
    db_resume = Resume(
        filename=file.filename,
        raw_text=raw_text,
        parsed_sections=parsed_sections
    )
    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)
    
    # 6. Extract JD Skills & Save JD to DB
    jd_skills = extract_skills(jd_text)
    db_jd = JobDescription(
        title=jd_title,
        raw_text=jd_text,
        extracted_skills=jd_skills
    )
    db.add(db_jd)
    db.commit()
    db.refresh(db_jd)
    
    # 7. Run Comprehensive Scoring
    try:
        report = analyze_resume_against_jd(raw_text, parsed_sections, jd_text)
    except Exception as e:
        logger.error(f"Scoring algorithm failure: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to complete scoring analysis."
        )
        
    # 8. Save Analysis Result to DB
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
    
    # 9. Return structured API schema
    response_payload = {
        "id": db_result.id,
        "resume_id": db_resume.id,
        "jd_id": db_jd.id,
        "filename": db_resume.filename,
        "overall_score": db_result.overall_score,
        "score_breakdown": {
            "semantic": db_result.semantic_score,
            "skills": db_result.skills_score,
            "experience": db_result.experience_score,
            "impact": db_result.impact_score
        },
        "matched_skills": db_result.matched_skills,
        "missing_skills": db_result.missing_skills,
        "keyword_density": db_result.keyword_density,
        "recommendations": db_result.recommendations,
        "ai_summary": db_result.ai_summary,
        "parsed_sections": db_resume.parsed_sections,
        "created_at": db_result.created_at
    }
    
    logger.info(f"Successfully analyzed resume {file.filename} with score {db_result.overall_score}")
    return response_payload
