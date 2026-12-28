# Voix Piper

Voix utilisées par le backend pour la synthèse vocale (`/api/tts`), montées dans le conteneur sur `/voices` (variable `PIPER_VOICES_DIR`).

## Fichiers requis

Deux fichiers par voix, par exemple pour la voix par défaut `fr_FR-siwis-medium` :

- `fr_FR-siwis-medium.onnx` (le modèle)
- `fr_FR-siwis-medium.onnx.json` (la configuration)

## Téléchargement

```bash
docker compose run --rm backend python -m piper.download_voices --download-dir /voices fr_FR-siwis-medium
```


## Voix françaises disponibles

fr_FR-siwis-medium, fr_FR-upmc-medium, fr_FR-tom-medium, fr_FR-mls-medium, fr_FR-gilles-low
Source : https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR

## Changer de voix

Dans `.env` :

```bash
PIPER_VOICE=fr_FR-upmc-medium
```

## Si la voix est absente

Le backend démarre quand même : get_voice() lève VoiceNotAvailable, /api/tts renvoie 503, et le frontend bascule sur la synthèse vocale du navigateur (speechSynthesis). Aucune erreur bloquante — le POC reste utilisable sans Piper.

## Vérifier que la voix est chargée

```bash
docker compose exec backend ls -lh /voices
curl -X POST http://localhost:8000/api/tts \
  -H "Content-Type: application/json" \
  -d '{"text":"Bonjour"}'
```

- 200 + audio WAV → la voix est chargée.
- 503 → la voix est absente ou invalide (voir les logs backend).

## Limites

- Les modèles Piper sont lourds (~50–100 Mo par voix) : ne pas les commiter dans Git, les télécharger via la commande ci-dessus.
- La voix par défaut est fr_FR-siwis-medium ; PIPER_VOICE permet d'en changer sans modifier le code.
