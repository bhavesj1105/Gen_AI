"""
API Routes for AI Rule Engine
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List, Optional
import os
import uuid
from pathlib import Path
from ..ai.ai_engine import ai_engine

router = APIRouter(prefix="/api/ai", tags=["AI Rule Engine"])


@router.post("/analyze")
async def analyze_application(
    application_id: str,
    visa_type: str,
    full_name: str,
    bank_statement: UploadFile = File(...),
    salary_slip: Optional[UploadFile] = File(None),
    employment_letter: Optional[UploadFile] = File(None),
    passport: Optional[UploadFile] = File(None),
    travel_itinerary: Optional[UploadFile] = File(None)
):
    """
    Analyze visa application with AI Rule Engine
    Upload documents and receive comprehensive analysis
    """
    try:
        # Create upload directory
        upload_dir = Path("uploads") / application_id
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        # Save uploaded files
        document_paths = {}
        
        if bank_statement:
            path = upload_dir / f"bank_statement_{uuid.uuid4()}.pdf"
            with open(path, "wb") as f:
                f.write(await bank_statement.read())
            document_paths["bank_statement"] = str(path)
        
        if salary_slip:
            path = upload_dir / f"salary_slip_{uuid.uuid4()}.pdf"
            with open(path, "wb") as f:
                f.write(await salary_slip.read())
            document_paths["salary_slip"] = str(path)
        
        if employment_letter:
            path = upload_dir / f"employment_letter_{uuid.uuid4()}.pdf"
            with open(path, "wb") as f:
                f.write(await employment_letter.read())
            document_paths["employment_letter"] = str(path)
        
        if passport:
            path = upload_dir / f"passport_{uuid.uuid4()}.pdf"
            with open(path, "wb") as f:
                f.write(await passport.read())
            document_paths["passport"] = str(path)
        
        if travel_itinerary:
            path = upload_dir / f"itinerary_{uuid.uuid4()}.pdf"
            with open(path, "wb") as f:
                f.write(await travel_itinerary.read())
            document_paths["travel_itinerary"] = str(path)
        
        # Prepare application data
        application_data = {
            "id": application_id,
            "visa_type": visa_type,
            "full_name": full_name
        }
        
        # Run AI analysis
        result = await ai_engine.analyze_application(
            application_data=application_data,
            document_paths=document_paths
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest/guidance")
async def ingest_guidance_document(
    document_name: str,
    pdf_file: UploadFile = File(...)
):
    """
    Ingest caseworker guidance document into knowledge base
    Admin only endpoint
    """
    try:
        # Save uploaded file temporarily
        temp_dir = Path("temp")
        temp_dir.mkdir(exist_ok=True)
        temp_path = temp_dir / f"{uuid.uuid4()}.pdf"
        
        with open(temp_path, "wb") as f:
            f.write(await pdf_file.read())
        
        # Ingest into knowledge base
        result = ai_engine.ingest_policy_document(
            pdf_path=str(temp_path),
            document_name=document_name
        )
        
        # Clean up temp file
        os.remove(temp_path)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest/rejection")
async def ingest_rejection_letter(
    letter_id: str,
    rejection_reason: Optional[str] = None,
    pdf_file: UploadFile = File(...)
):
    """
    Ingest rejection letter sample
    Admin only endpoint
    """
    try:
        temp_dir = Path("temp")
        temp_dir.mkdir(exist_ok=True)
        temp_path = temp_dir / f"{uuid.uuid4()}.pdf"
        
        with open(temp_path, "wb") as f:
            f.write(await pdf_file.read())
        
        result = ai_engine.ingest_rejection_letter(
            pdf_path=str(temp_path),
            letter_id=letter_id,
            reason=rejection_reason
        )
        
        os.remove(temp_path)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def get_ai_status():
    """
    Get AI system status and statistics
    """
    return ai_engine.get_system_status()


@router.get("/knowledge-base/stats")
async def get_knowledge_base_stats():
    """
    Get knowledge base statistics
    """
    return ai_engine.get_knowledge_base_status()
