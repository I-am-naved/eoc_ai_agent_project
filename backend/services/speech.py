import base64


def transcribe_audio(audio_bytes: bytes) -> str:
    # Placeholder: a real implementation would call SpeechRecognition or a cloud API
    # Here we just return a fixed transcript placeholder
    return "transcript placeholder"


def synthesize_speech(text: str) -> str:
    # Placeholder that returns empty audio (base64 of empty bytes)
    return base64.b64encode(b"").decode("ascii")

