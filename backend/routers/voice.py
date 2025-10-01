from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional

from ..utils.auth import get_current_user
from ..services.speech import transcribe_audio, synthesize_speech


class VoiceChatResponse(BaseModel):
    transcript: str
    response_text: str
    audio_base64: Optional[str] = None


router = APIRouter()


@router.post("/transcribe", response_model=VoiceChatResponse)
async def transcribe(file: UploadFile = File(...), user_id: str = Depends(get_current_user)):
    try:
        audio_bytes = await file.read()
        transcript = transcribe_audio(audio_bytes)
        # For now, echo transcript as response text; chat pipeline can call AI here
        response_text = transcript
        audio_b64 = synthesize_speech(response_text)
        return VoiceChatResponse(transcript=transcript, response_text=response_text, audio_base64=audio_b64)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class SpeakRequest(BaseModel):
    text: str


class SpeakResponse(BaseModel):
    audio_base64: str


@router.post("/speak", response_model=SpeakResponse)
async def speak(req: SpeakRequest, user_id: str = Depends(get_current_user)):
    try:
        audio_b64 = synthesize_speech(req.text)
        return SpeakResponse(audio_base64=audio_b64)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

