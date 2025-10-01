import base64
import tempfile
import os
import pyttsx3


def transcribe_audio(audio_bytes: bytes) -> str:
    # Placeholder: a real implementation would call SpeechRecognition or a cloud API
    # Here we just return a fixed transcript placeholder
    return "transcript placeholder"


def synthesize_speech(text: str) -> str:
    # Generate TTS audio using pyttsx3 and return base64-encoded WAV
    engine = pyttsx3.init()
    # Slightly slower, clearer voice for EM
    try:
        engine.setProperty('rate', 170)
        engine.setProperty('volume', 0.9)
    except Exception:
        pass
    with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp:
        out_path = tmp.name
    try:
        engine.save_to_file(text, out_path)
        engine.runAndWait()
        with open(out_path, 'rb') as f:
            audio_b64 = base64.b64encode(f.read()).decode('ascii')
        return audio_b64
    finally:
        try:
            os.remove(out_path)
        except Exception:
            pass

