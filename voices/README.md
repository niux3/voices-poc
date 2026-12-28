Voix Piper utilisées par le backend (montées dans le conteneur sur /voices).

Il faut 2 fichiers par voix, par ex. pour la voix par défaut `fr_FR-siwis-medium` :
- fr_FR-siwis-medium.onnx
- fr_FR-siwis-medium.onnx.json

Téléchargement (si le réseau le permet) :

    docker compose run --rm backend python -m piper.download_voices --download-dir /voices fr_FR-siwis-medium

Voix françaises disponibles : fr_FR-siwis-medium, fr_FR-upmc-medium, fr_FR-tom-medium, fr_FR-mls-medium, fr_FR-gilles-low
(https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR). Changer de voix : PIPER_VOICE=... dans .env
