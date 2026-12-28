# Voices — Assistant vocal RAG (POC)

Assistant vocal de bout en bout : **STT → RAG → LLM streaming → TTS**.

- **Backend** : FastAPI, SQLite, LangChain, NVIDIA AI Endpoints, faster-whisper, Piper.
- **Frontend** : Svelte 5 + Vite.
- **Infra** : Docker Compose (backend + frontend), volume `./data`.

## Démarrage

```bash
cp .env.example .env   # renseigner NVIDIA_API_KEY
docker compose up --build
```

- Backend : http://localhost:8000 (docs : /docs)
- Frontend : http://localhost:5173 (Chrome ou Edge — la Web Speech API n'existe pas dans Firefox)

## Fonctionnement

- Texte : tapez un message, ou cliquez sur pour dicter (la transcription s'écrit dans la zone de texte, corrigeable avant envoi).
- Streaming : la réponse du LLM arrive progressivement dans un phylactère.
- Audio : sur chaque réponse (ou « Lecture auto ») → synthèse Piper côté serveur. Si la voix Piper est absente, le navigateur prend le relais (speechSynthesis).
- Persistance : conversations dans SQLite (./data/voices.db), RAG dans ./data/games.db.
- Hot reload : code monté en volume (uvicorn --reload, Vite).

## Architecture


```texte
Micro (WebM) → Whisper (STT) → RAG (SQLiteVec + embeddings NVIDIA) → LLM streaming (Nemotron) → Piper (TTS) → Audio (WAV)
```


```texte
backend/
├── app/
│   ├── db.py      # conversations, messages (SQLite)
│   ├── llm.py     # ChatNVIDIA, build_messages, strip_emojis
│   ├── main.py    # FastAPI, routes, streaming
│   ├── rag.py     # ingestion FreeToGame, SQLiteVec, recherche
│   └── tts.py     # Piper, clean_for_speech, synthesize
├── tests/         # pytest (db, llm, rag, tts, main)
├── Dockerfile
└── requirements.txt
frontend/
├── src/
│   ├── App.svelte
│   ├── lib/api.js
│   ├── lib/Bubble.svelte
│   ├── lib/player.svelte.js
│   └── lib/speech-recorder.svelte.js
├── Dockerfile
└── package.json
data/              # voices.db, games.db (bind mount)
voices/            # modèles Piper (.onnx + .onnx.json)
docker-compose.yml
```


## API 

| Méthode | Route | Rôle |
|---|---|---|
| GET | `/api/health` | health check |
| POST | `/api/conversations` | crée une conversation |
| GET | `/api/conversations/{id}/messages` | historique |
| POST | `/api/chat` | `{conversation_id, message}` → réponse en streaming (text/plain) |
| POST | `/api/tts` | `{text, speed?}` → audio/wav (503 si voix Piper absente) |
| POST | `/api/transcribe` | audio WebM → texte (Whisper) |
| POST | `/api/ingest` | ingère les jeux FreeToGame dans le RAG |


## Tests


```bash
# backend
docker compose exec backend pytest -v

# frontend 
docker compose exec frontend npm test
```

## License 

CC BY-NC-SA 4.0 — voir [LICENSE](./LICENSE).
