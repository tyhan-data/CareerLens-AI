
import logging
from pathlib import Path

from fastapi import (
    Depends,
    FastAPI,
    File,
    Form,
    HTTPException,
    UploadFile,
)
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import (
    AnalysisReport,
    JobDescription,
    Resume,
)

from backend.services.summary_service import summarize_resume
from backend.services.recommendation_service import build_improvement_recommendations
from backend.services.pdf_service import extract_pdf_text
from backend.services.analysis_service import run_resume_analysis

from fastapi.middleware.cors import CORSMiddleware



# ==========================================
# Configuration
# ==========================================

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024
MAX_JD_LENGTH = 5000

logger = logging.getLogger(__name__)


# ==========================================
# Application
# ==========================================

app = FastAPI(
    title="Resume Analyzer AI",
    version="2.0.0",
    description="AI-powered Resume Analysis and Job Matching System",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "https://careerlens-ai-frontend.vercel.app",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)
# ==========================================
# Health Check
# ==========================================

@app.get("/api/v1/health")
def health_check():

    return {
        "status": "healthy",
        "application": "Resume Analyzer AI",
    }


# ==========================================
# Resume Analysis
# ==========================================

@app.post("/api/v1/resumes/analyze")
def analyze_resume_endpoint(

    file: UploadFile = File(...),
    job_description: str = Form(
        ...,
        min_length=20,
        max_length=MAX_JD_LENGTH,
    ),
    job_title: str | None = Form(default=None),
    db: Session = Depends(get_db),

):

    # ======================================
    # 1. Validate Filename
    # ======================================

    filename = (file.filename or "").replace("\\", "/")
    safe_filename = Path(filename).name

    if not safe_filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required",
        )

    if not safe_filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=415,
            detail="Only PDF files are supported",
        )

    # ======================================
    # 2. Read and Validate File
    # ======================================

    file_bytes = file.file.read(
        MAX_FILE_SIZE_BYTES + 1
    )

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty",
        )

    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB limit",
        )

    if not file_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file",
        )

    # ======================================
    # 3. Validate Job Description
    # ======================================

    cleaned_jd = job_description.strip()

    if len(cleaned_jd) < 20:
        raise HTTPException(
            status_code=400,
            detail="Job description is too short",
        )

    cleaned_title = (
        job_title.strip()
        if job_title and job_title.strip()
        else None
    )

    # ======================================
    # 4. Extract Resume Text
    # ======================================

    try:

        resume_text = extract_pdf_text(file_bytes)

        if not resume_text or not resume_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in the PDF",
            )

    except HTTPException:
        raise

    except ValueError as error:
        logger.warning("PDF extraction failed: %s", error)

        raise HTTPException(
            status_code=400,
            detail="Unable to extract text from the PDF",
        ) from error

    except Exception as error:
        logger.exception("Unexpected PDF extraction error")

        raise HTTPException(
            status_code=500,
            detail="PDF processing failed",
        ) from error

    # ======================================
    # 5. Run Resume Analysis
    # ======================================

    try:

        results = run_resume_analysis(
            resume_text=resume_text,
            job_description=cleaned_jd,
        )

        # ==================================
        # 6. Create Database Records
        # ==================================

        db_resume = Resume(
            filename=safe_filename,
            raw_text=resume_text,
            extracted_data=results["extracted_resume"],
        )

        db_job = JobDescription(
            title=cleaned_title,
            raw_description=cleaned_jd,
            structured_requirements=results["job_requirements"],
        )

        db.add_all([db_resume, db_job])

        # Generate IDs before creating the report.
        db.flush()

        # ==================================
        # 7. Create Analysis Report
        # ==================================

        db_report = AnalysisReport(
            resume_id=db_resume.id,
            job_description_id=db_job.id,
            matching_result=results["matching_result"],
            skill_gap=results["skill_gap"],
            
            # Generate later when it's require
            resume_summary=None,
            recommendations=None
        )

        db.add(db_report)

        # ==================================
        # 8. Commit Transaction
        # ==================================

        db.commit()
        db.refresh(db_report)

        # ==================================
        # 9. Return Response
        # ==================================

        return {
            "message": "Resume analysis completed successfully",
            "analysis_id": db_report.id,
            "resume_id": db_resume.id,
            "job_description_id": db_job.id,
            "filename": safe_filename,
            "data": {
                "matching_result": results["matching_result"],

        },
        }

    except Exception:

        db.rollback()

        logger.exception(
            "Resume analysis or database operation failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Resume processing and analysis failed",
        )



# ==========================================
# Resume Summary
# ==========================================

@app.post("/api/v1/analyses/{analysis_id}/summary")
def generate_resume_summary(

    analysis_id: int,
    preferred_model: str | None = None,
    db: Session = Depends(get_db),

):

    # 1. Retrieve analysis report

    report = db.get(
        AnalysisReport,
        analysis_id,
    )

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Analysis report not found",
        )

    # 2. Check whether summary already exists

    if report.resume_summary is not None:

        return {
            "message": "Resume summary retrieved successfully",
            "analysis_id": report.id,
            "data": {
                "resume_summary": report.resume_summary,
            },
        }

    # 3. Retrieve original resume

    resume = db.get(
        Resume,
        report.resume_id,
    )

    if resume is None:
        raise HTTPException(
            status_code=404,
            detail="Associated resume not found",
        )

    # 4. Generate summary

    try:

        summary = summarize_resume(
            resume_data=resume.extracted_data,
            preferred_model=preferred_model,
        )

        # 5. Convert Pydantic model into dictionary

        summary_data = summary.model_dump(
            mode="json"
        )

        # 6. Save summary

        report.resume_summary = summary_data

        db.commit()
        db.refresh(report)

        # 7. Return only summary

        return {
            "message": "Resume summary generated successfully",
            "analysis_id": report.id,
            "data": {
                "resume_summary": report.resume_summary,
            },
        }

    except Exception as error:

        db.rollback()

        logger.exception(
            "Resume summary generation failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to generate resume summary",
        ) from error



# ==========================================
# Resume Recommendations
# ==========================================

@app.post("/api/v1/analyses/{analysis_id}/recommendations")
def generate_resume_recommendations(

    analysis_id: int,
    db: Session = Depends(get_db),

):

    # 1. Retrieve analysis report

    report = db.get(
        AnalysisReport,
        analysis_id,
    )

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Analysis report not found",
        )

    # 2. Check whether recommendations already exist

    if report.recommendations is not None:

        return {
            "message": "Recommendations retrieved successfully",
            "analysis_id": report.id,
            "data": {
                "recommendations": report.recommendations,
            },
        }

    # 3. Retrieve resume

    resume = db.get(
        Resume,
        report.resume_id,
    )

    if resume is None:
        raise HTTPException(
            status_code=404,
            detail="Associated resume not found",
        )

    # 4. Retrieve job description

    job = db.get(
        JobDescription,
        report.job_description_id,
    )

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Associated job description not found",
        )

    # 5. Generate recommendations

    try:

        recommendations = build_improvement_recommendations(
            extracted_resume=resume.extracted_data,
            jd_requirements=job.structured_requirements,
            skill_gap_data=report.skill_gap,
        )

        # 6. Convert Pydantic model into dictionary

        recommendation_data = recommendations.model_dump(
            mode="json"
        )

        # 7. Save recommendations

        report.recommendations = recommendation_data

        db.commit()
        db.refresh(report)

        # 8. Return only recommendations

        return {
            "message": "Recommendations generated successfully",
            "analysis_id": report.id,
            "data": {
                "recommendations": report.recommendations,
            },
        }

    except Exception as error:

        db.rollback()

        logger.exception(
            "Resume recommendation generation failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to generate resume recommendations",
        ) from error


# ==========================================
# Retrieve Analysis Report
# ==========================================

@app.get("/api/v1/analyses/{analysis_id}")
def get_analysis_report(

    analysis_id: int,

    db: Session = Depends(get_db),

):

    report = db.get(
        AnalysisReport,
        analysis_id,
    )

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Analysis report not found",
        )

    return {
        "analysis_id": report.id,
        "resume_id": report.resume_id,
        "job_description_id": report.job_description_id,
        "created_at": report.created_at,

        "data": {
            "resume_summary": report.resume_summary,
            "matching_result": report.matching_result,
            "skill_gap": report.skill_gap,
            "recommendations": report.recommendations,
        },
    }


# ==========================================
# Retrieve Total Analysis Report
# ==========================================

@app.get("/api/v1/stats")
def get_stats(db: Session = Depends(get_db)):
    rows = db.query(AnalysisReport.matching_result, AnalysisReport.resume_summary).all()
    scores = [m["matching_score"] for m, _ in rows if m and m.get("matching_score") is not None]
    return {
        "total_analyses": len(rows),
        "average_score": round(sum(scores) / len(scores), 2) if scores else None,
        "summaries_generated": sum(1 for _, s in rows if s),
    }