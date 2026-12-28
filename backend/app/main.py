import os
import subprocess
import tempfile

from faster_whisper import WhisperModel
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel, Field

from . import db
from .llm import build_messages, chunk_text, get_llm
from .tts import VoiceNotAvailable, get_voice, synthesize
from .rag import ingest_games, search_games

logger = logging.getLogger("voices")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    db.init_db()
    try:
        await run_in_threadpool(get_voice)  # précharge la voix Piper
    except VoiceNotAvailable as e:
        logger.warning("%s — /api/tts renverra 503", e)
    yield


app = FastAPI(title="Voices POC", lifespan=lifespan)
origins = [
    "http://localhost:5173",   # Votre frontend Vite en dev
    "http://127.0.0.1:5173",   # Alternative localhost
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    conversation_id: int
    message: str = Field(min_length=1, max_length=8000)


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20000)
    speed: float = Field(default=1.0, ge=0.5, le=2.0)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/conversations")
def create_conversation():
    return {"id": db.create_conversation()}


@app.post("/api/ingest")
def ingest():
    try:
        return ingest_games()
    except Exception as e:
        logger.exception("Ingestion échouée")
        raise HTTPException(500, f"Ingestion échouée : {e}")


@app.get("/api/conversations/{conversation_id}/messages")
def get_messages(conversation_id: int):
    if not db.conversation_exists(conversation_id):
        raise HTTPException(404, "Conversation introuvable")
    return db.list_messages(conversation_id)


@app.post("/api/chat")
async def chat(req: ChatRequest):
    if not db.conversation_exists(req.conversation_id):
        raise HTTPException(404, "Conversation introuvable")

    text = req.message.strip()
    history = db.list_messages(req.conversation_id)
    db.add_message(req.conversation_id, "user", text)

    # --- RAG : récupération du contexte ---
    try:
        context = search_games(text, k=5)
    except Exception:
        logger.exception("Recherche RAG échouée")
        context = ""

    lc_messages = build_messages(history, text, context=context)

    async def stream():
        parts: list[str] = []
        try:
            async for chunk in get_llm().astream(lc_messages):
                piece = chunk_text(chunk)
                if piece:
                    parts.append(piece)
                    yield piece
        except Exception:
            logger.exception("Erreur lors de l'appel au LLM")
            # Affiché à l'utilisateur mais non enregistré dans l'historique
            yield "\n\nErreur lors de l'appel au modèle."
        finally:
            if parts:
                db.add_message(req.conversation_id,
                               "assistant", "".join(parts))

    return StreamingResponse(stream(), media_type="text/plain; charset=utf-8")


@app.post("/api/tts")
async def tts(req: TTSRequest):
    try:
        audio = await run_in_threadpool(synthesize, req.text, req.speed)
    except VoiceNotAvailable as e:
        raise HTTPException(503, str(e))
    return Response(content=audio, media_type="audio/wav")


model = WhisperModel("small", device="cpu", compute_type="int8")


@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...)):
    # 1. Sauvegarder le WebM envoyé par MediaRecorder
    with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as tmp:
        tmp.write(await audio.read())
        webm_path = tmp.name

    wav_path = webm_path.replace(".webm", ".wav")
    try:
        # 2. Convertir en WAV 16 kHz mono (format attendu par Whisper)
        subprocess.run(
            ["ffmpeg", "-i", webm_path, "-ar",
                "16000", "-ac", "1", "-y", wav_path],
            check=True, capture_output=True, timeout=60
        )
        # 3. Transcrire
        segments, _ = model.transcribe(wav_path,
                                       language="fr",
                                       vad_filter=True,
                                       vad_parameters=dict(min_silence_duration_ms=500))
        text = " ".join(seg.text for seg in segments)
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            500, f"Conversion audio échouée : {e.stderr.decode()}")
    finally:
        for p in (webm_path, wav_path):
            if os.path.exists(p):
                os.unlink(p)

    return {"text": text.strip()}
