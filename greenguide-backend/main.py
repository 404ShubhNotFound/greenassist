import os
import base64
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
from elevenlabs import ElevenLabs
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="GreenGuide Voice MCP Server")

# ---------- MODELS ----------
class AudioInput(BaseModel):
    audio_base64: str

class TextInput(BaseModel):
    text: str
    voice: str | None = "Alice"

# ---------- ROUTES ----------
@app.post("/voice/speech_to_text")
def speech_to_text(
    payload: AudioInput,
    elevenlabs_api_key: str = Header(None)
):
    if not elevenlabs_api_key:
        raise HTTPException(status_code=401, detail="Missing ELEVENLABS_API_KEY")

    audio_bytes = base64.b64decode(payload.audio_base64)
    client = ElevenLabs(api_key=elevenlabs_api_key)

    result = client.speech_to_text(audio=audio_bytes)
    return {"text": result["text"]}


@app.post("/voice/text_to_speech")
def text_to_speech(
    payload: TextInput,
    elevenlabs_api_key: str = Header(None)
):
    if not elevenlabs_api_key:
        raise HTTPException(status_code=401, detail="Missing ELEVENLABS_API_KEY")

    client = ElevenLabs(api_key=elevenlabs_api_key)

    audio = client.text_to_speech(
        text=payload.text,
        voice=payload.voice,
        model="eleven_multilingual_v2"
    )

    audio_b64 = base64.b64encode(audio).decode("utf-8")
    return {"audio_base64": audio_b64}
