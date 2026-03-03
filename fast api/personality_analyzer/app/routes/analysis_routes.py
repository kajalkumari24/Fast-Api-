"""
Analysis Routes
Resume upload and personality analysis endpoints
"""
import os
import hashlib
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import User, Resume, AnalysisReport
from app.schemas import (
    AnalysisRequest, AnalysisResponse, AnalysisResult,
    ResumeResponse, MessageResponse, FeatureScores
)
from app.auth import get_current_user
from app.personality_engine.scoring import calculate_personality_scores
from app.personality_engine.text_cleaner import clean_text
from app.utils.pdf_parser import extract_text_from_pdf
from app.config import settings

router = APIRouter(prefix="/api", tags=["Analysis"])


def get_cache_key(text: str) -> str:
    """Generate cache key from text hash"""
    text_hash = hashlib.md5(text.encode()).hexdigest()
    return f"analysis:{text_hash}"


async def run_analysis(
    text: str,
    user_id: int,
    db: AsyncSession,
    resume_id: Optional[int] = None
) -> AnalysisReport:
    """
    Run personality analysis on text
    
    This runs as a background task
    """
    # Clean text
    cleaned_text = clean_text(text)
    
    # Calculate personality scores
    scores = calculate_personality_scores(cleaned_text)
    
    # Create analysis report
    report = AnalysisReport(
        user_id=user_id,
        resume_id=resume_id,
        input_text=text[:5000],  # Store first 5000 chars
        openness=scores['openness'],
        conscientiousness=scores['conscientiousness'],
        extraversion=scores['extraversion'],
        agreeableness=scores['agreeableness'],
        neuroticism=scores['neuroticism'],
        communication_style=scores['communication_style'],
        recommended_roles=scores['recommended_roles'],
        model_version=scores['model_version'],
        leadership_score=scores['feature_scores']['leadership_score'],
        analytical_score=scores['feature_scores']['analytical_score'],
        social_score=scores['feature_scores']['social_score'],
        creativity_score=scores['feature_scores']['creativity_score']
    )
    
    db.add(report)
    await db.commit()
    await db.refresh(report)
    
    return report


@router.post("/upload-resume", response_model=ResumeResponse)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload and parse a resume PDF
    
    Extracts text from PDF and stores it
    
    Requires JWT authentication
    """
    # Validate file
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )
    
    # Create upload directory if not exists
    upload_dir = os.path.join(settings.UPLOAD_DIR, str(current_user.id))
    os.makedirs(upload_dir, exist_ok=True)
    
    # Save file
    file_path = os.path.join(upload_dir, file.filename)
    
    # Handle duplicate filenames
    counter = 1
    base_name, ext = os.path.splitext(file.filename)
    while os.path.exists(file_path):
        file_path = os.path.join(upload_dir, f"{base_name}_{counter}{ext}")
        counter += 1
    
    # Write file
    contents = await file.read()
    with open(file_path, 'wb') as f:
        f.write(contents)
    
    file_size = len(contents)
    
    # Extract text
    # Re-open file for PDF parsing
    from io import BytesIO
    from fastapi import UploadFile
    
    extracted_text = ""
    try:
        # Create a new UploadFile from the bytes
        pdf_file = UploadFile(filename=file.filename, file=BytesIO(contents))
        extracted_text = await extract_text_from_pdf(pdf_file)
    except Exception as e:
        # If extraction fails, still save the file but with empty text
        extracted_text = ""
    
    # Create resume record
    resume = Resume(
        user_id=current_user.id,
        filename=os.path.basename(file_path),
        file_path=file_path,
        extracted_text=extracted_text,
        file_size=file_size
    )
    
    db.add(resume)
    await db.commit()
    await db.refresh(resume)
    
    return resume


@router.post("/analyze", response_model=AnalysisResult)
async def analyze_text(
    request: AnalysisRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Analyze text for personality traits
    
    Takes text input and returns Big Five personality scores
    
    Requires JWT authentication
    """
    # Validate text length
    if len(request.text) < 50:
        raise HTTPException(
            status_code=400,
            detail="Text must be at least 50 characters"
        )
    
    # Clean text
    cleaned_text = clean_text(request.text)
    
    # Calculate scores directly (for faster response)
    scores = calculate_personality_scores(cleaned_text)
    
    # Optionally run in background and save to DB
    if request.resume_id:
        # Verify resume belongs to user
        result = await db.execute(
            select(Resume).where(
                Resume.id == request.resume_id,
                Resume.user_id == current_user.id
            )
        )
        resume = result.scalar_one_or_none()
        
        if not resume:
            raise HTTPException(
                status_code=404,
                detail="Resume not found"
            )
        
        # Run analysis in background and save
        background_tasks.add_task(
            run_analysis,
            request.text,
            current_user.id,
            db,
            request.resume_id
        )
    
    return AnalysisResult(
        openness=scores['openness'],
        conscientiousness=scores['conscientiousness'],
        extraversion=scores['extraversion'],
        agreeableness=scores['agreeableness'],
        neuroticism=scores['neuroticism'],
        communication_style=scores['communication_style'],
        recommended_roles=scores['recommended_roles'],
        model_version=scores['model_version'],
        feature_scores=FeatureScores(**scores['feature_scores'])
    )


@router.get("/analyze/{report_id}", response_model=AnalysisResponse)
async def get_analysis_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific analysis report by ID
    
    Requires JWT authentication
    """
    result = await db.execute(
        select(AnalysisReport).where(
            AnalysisReport.id == report_id,
            AnalysisReport.user_id == current_user.id
        )
    )
    report = result.scalar_one_or_none()
    
    if not report:
        raise HTTPException(
            status_code=404,
            detail="Analysis report not found"
        )
    
    return report


@router.get("/resumes", response_model=list[ResumeResponse])
async def get_user_resumes(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all resumes for current user
    
    Requires JWT authentication
    """
    result = await db.execute(
        select(Resume).where(Resume.user_id == current_user.id)
    )
    resumes = result.scalars().all()
    
    return resumes


@router.get("/analysis-history", response_model=list[AnalysisResponse])
async def get_analysis_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = 10
):
    """
    Get analysis history for current user
    
    Requires JWT authentication
    """
    result = await db.execute(
        select(AnalysisReport)
        .where(AnalysisReport.user_id == current_user.id)
        .order_by(AnalysisReport.created_at.desc())
        .limit(limit)
    )
    reports = result.scalars().all()
    
    return reports
