import os
import requests
from langchain_nvidia_ai_endpoints import NVIDIAEmbeddings
from langchain_community.vectorstores import SQLiteVec

API_URL = "https://www.freetogame.com/api/games"
DB_PATH = os.getenv("GAMES_DB_PATH", "/data/games.db")
TABLE_NAME = "freetogame"
NEMOTRON_EMBED = os.getenv("EMBED_MODEL", "nvidia/nemotron-3.5-embed-1b")


def get_vector_store():
    """Initialise la connexion au vector store SQLite."""
    embedder = NVIDIAEmbeddings(model=NEMOTRON_EMBED)
    connection = SQLiteVec.create_connection(db_file=DB_PATH)
    return SQLiteVec(
        table=TABLE_NAME,
        connection=connection,
        embedding=embedder,
    )


def ingest_games():
    """Aspire l'API, transforme les jeux en texte et les indexe."""
    response = requests.get(API_URL, timeout=30)
    response.raise_for_status()
    games = response.json()

    texts = []
    metadatas = []
    for game in games:
        content = (
            f"Titre : {game.get('title', '')}\n"
            f"Genre : {game.get('genre', '')}\n"
            f"Plateforme : {game.get('platform', '')}\n"
            f"Éditeur : {game.get('publisher', '')}\n"
            f"Développeur : {game.get('developer', '')}\n"
            f"Date de sortie : {game.get('release_date', '')}\n"
            f"Description : {game.get('short_description', '')}"
        )
        texts.append(content)
        metadatas.append({
            "id": game.get("id"),
            "title": game.get("title"),
            "genre": game.get("genre"),
            "platform": game.get("platform"),
        })

    # Ajout au vector store (SQLiteVec gère l'embedding et l'insertion) [citation:1]
    vector_store = get_vector_store()
    vector_store.add_texts(texts=texts, metadatas=metadatas)
    return {"indexed": len(texts)}


def search_games(query: str, k: int = 5):
    """Cherche les jeux les plus pertinents pour une question."""
    vector_store = get_vector_store()
    docs = vector_store.similarity_search(query, k=k)
    return "\n\n---\n\n".join(d.page_content for d in docs)
