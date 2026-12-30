# Voices — Assistant vocal RAG (POC)

## Démo

[![Démo Voices POC](https://img.youtube.com/vi/8l9-ps7G5Wg/maxresdefault.jpg)](https://youtu.be/8l9-ps7G5Wg)

## Contexte et cas d'usage

Ce POC est un **assistant vocal RAG** : il transcrit une question, cherche le contexte pertinent dans une base (RAG), génère une réponse en streaming (LLM) et la restitue à voix haute.

Le domaine choisi — les jeux vidéo FreeToGame — est **un prétexte** pour valider le pipeline. Le même pipeline se transpose à n'importe quel domaine métier :

- **Prise de rendez-vous** : « Je voudrais un rendez-vous mardi prochain » → RAG sur les disponibilités → LLM → confirmation vocale.
- **Rédaction de devis** : « Fais-moi un devis pour 3 jours de dev » → RAG sur les tarifs → LLM → devis généré → TTS.
- **Facture** : « Génère la facture du client X » → RAG sur les données client → LLM → facture → TTS.
- **Répondeur téléphonique** : « Je suis absent, pouvez-vous rappeler ? » → STT → RAG sur les contacts → LLM → TTS.
- **Support client** : « Comment réinitialiser mon mot de passe ? » → RAG sur la base de connaissances → LLM → réponse vocale.
- **Assistant e-learning** : « Explique-moi les moments de vie » → RAG sur le cours → LLM → réponse vocale.

## Questions à poser (exemples)

Le POC est conçu pour répondre à des questions **en langage naturel**, sur le domaine ingéré :

- « Je cherche un jeu de tir sur PC. »
- « Quels jeux de stratégie sont disponibles ? »
- « Un jeu gratuit sur navigateur avec des Romains ? »
- « Je cherche un jeu de tank. »
- « Quels jeux sont sortis en 2024 ? »
- « Un jeu multijoueur en ligne ? »

Le RAG (fallback mots-clés) cherche dans les descriptions des jeux ingérés. Le LLM répond **à partir du contexte** — pas d'invention.

## Évolutions possibles

- **RAG vectoriel** : réactiver l'embedding NVIDIA ou passer à un modèle local (`multilingual-e5-large`, `bge-m3`).
- **Authentification** : JWT, multi-tenant, rôles.
- **Limite d'historique** : N derniers messages, résumé automatique.
- **Pagination** des messages.
- **Bufferisation du streaming** par mot (mots collés).
- **Modes** : texte seul, voix seule, mixte.
- **Intégrations** : calendrier (prise de RV), CRM (devis, factures), téléphonie (répondeur).
- **Observabilité** : logs structurés, métriques, traces.
- **CI/CD** : GitHub Actions (lint, tests, build).
- **Déploiement** : Render, Fly.io, Railway.
- **Sécurité** : rate limiting, validation des entrées, OWASP.


Assistant vocal de bout en bout : **STT → RAG → LLM streaming → TTS**.

- **Backend** : FastAPI, SQLite, LangChain, NVIDIA AI Endpoints, faster-whisper, Piper.
- **Frontend** : Svelte 5 + Vite.
- **Infra** : Docker Compose (backend + frontend), volume `./data`.

## Démarrage

```bash
cp .env.example .env   # renseigner NVIDIA_API_KEY
docker compose up -d --build --wait
```

- Backend : http://localhost:8000 (docs : /docs)
- Frontend : http://localhost:5173 (Chrome ou Edge ou Firefox)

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
