# Voices — POC prompt vocal

- **backend** : FastAPI + LangChain (Claude) + SQLite → http://localhost:8000 (docs : `/docs`)
- **frontend** : Svelte 5 + Vite (sans SvelteKit) → http://localhost:5173

## Démarrage

```bash
cp .env.example .env   # puis renseigner ANTHROPIC_API_KEY
docker compose up --build
```

Ouvrir http://localhost:5173 dans **Chrome ou Edge** (la Web Speech API n'existe pas dans Firefox).

## Fonctionnement

- Tapez un message ou cliquez sur 🎤 : la transcription s'écrit en direct dans la zone de texte, vous pouvez la corriger avant d'envoyer.
- La réponse du modèle arrive en streaming dans un phylactère.
- 🔊 sur chaque réponse (ou « Lecture auto ») : synthèse vocale par **Piper** côté serveur.
  Si la voix Piper n'est pas installée (voir `voices/README.md`), le navigateur prend le relais (`speechSynthesis`).
- Les conversations sont stockées dans SQLite (volume Docker `sqlite-data`).
- Le code est monté en volume : hot reload côté backend (uvicorn) et frontend (Vite).

## API

| Méthode | Route | Rôle |
|---|---|---|
| POST | `/api/conversations` | crée une conversation |
| GET | `/api/conversations/{id}/messages` | historique |
| POST | `/api/tts` | `{text, speed?}` → audio/wav (503 si voix Piper absente) |
| POST | `/api/chat` | `{conversation_id, message}` → réponse en streaming (text/plain) |

## Réseau d'entreprise (Zscaler)

`certs/` contient le certificat racine Zscaler, ajouté au magasin de confiance de l'image backend.
Le téléchargement des voix Piper depuis Hugging Face est bloqué par la politique Zscaler
(catégorie « Generative AI and ML Applications ») : demander une exception à la DSI ou récupérer
les fichiers `.onnx` / `.onnx.json` par un canal autorisé, puis les déposer dans `voices/`.

Licence : `piper-tts` est sous GPL-3.0 (sans incidence pour un POC interne ; à valider si le produit est distribué).
