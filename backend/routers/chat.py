from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, field_validator
from typing import Optional

from ..services.ai import generate_ai_response
from ..storage import conversations
from ..utils.auth import get_current_user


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

