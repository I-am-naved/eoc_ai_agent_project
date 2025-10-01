from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, field_validator
from typing import Optional
from fastapi.responses import StreamingResponse
from io import BytesIO

from ..services.ai import generate_ai_response
from ..storage import conversations
from ..utils.auth import get_current_user
from ..services.pdf_response import render_response_pdf


CLARIFICATION_PROMPT = (
    "I'm sorry, I couldn't understand that. Could you please rephrase your question?"
)


class ChatRequest(BaseModel):
    message: str

    @field_validator("message")
    @classmethod
    def validate_length(cls, v: str) -> str:
        if len(v) > 60:
            raise ValueError("Input must be 60 characters or fewer.")
        return v


class ChatResponse(BaseModel):
    message: str
    clarification_required: bool = False


router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, user_id: str = Depends(get_current_user)):
    try:
        message = req.message.strip()
        if not message:
            return ChatResponse(message=CLARIFICATION_PROMPT, clarification_required=True)

        # Persist user message
        conversations.add_message(user_id, role="user", content=message)

        # Generate response (bridge to Python rule-based for now)
        reply = await generate_ai_response(message)

        # Persist assistant message
        conversations.add_message(user_id, role="assistant", content=reply)

        # Archive beyond 5 conversations
        conversations.archive_old_conversations(user_id, keep_last=5)

        return ChatResponse(message=reply)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class HistoryResponse(BaseModel):
    messages: list


@router.get("/chat/history", response_model=HistoryResponse)
async def history(user_id: str = Depends(get_current_user)):
    return HistoryResponse(messages=conversations.get_history(user_id))


class PdfRequest(BaseModel):
    text: str


@router.post("/chat/response-pdf")
async def response_pdf(req: PdfRequest, user_id: str = Depends(get_current_user)):
    try:
        pdf_bytes = render_response_pdf(req.text)
        return StreamingResponse(BytesIO(pdf_bytes), media_type="application/pdf", headers={
            "Content-Disposition": "attachment; filename=assistant_response.pdf"
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

