from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from pydantic import BaseModel
from typing import List

from ..utils.auth import get_current_user
from ..services.pdf import extract_text_from_pdf, count_words
from ..storage import knowledge_base


class UploadResult(BaseModel):
    success: bool
    message: str
    words: int


router = APIRouter()


@router.post("/upload", response_model=UploadResult)
async def upload_pdf(file: UploadFile = File(...), user_id: str = Depends(get_current_user)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    try:
        content = await file.read()
        text = extract_text_from_pdf(content)
        words = count_words(text)
        if words > 1000:
            return UploadResult(success=False, message="PDF exceeds 1000 words", words=words)
        knowledge_base.ingest_document(user_id, file.filename, text)
        return UploadResult(success=True, message="Upload successful", words=words)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

