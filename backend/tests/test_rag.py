from unittest.mock import MagicMock
from app import rag


def test_ingest_games_builds_texts(monkeypatch):
    fake_games = [
        {
            "id": 1,
            "title": "Game A",
            "genre": "Shooter",
            "platform": "PC",
            "publisher": "Pub",
            "developer": "Dev",
            "release_date": "2024-01-01",
            "short_description": "Desc A",
        }
    ]
    fake_response = MagicMock()
    fake_response.json.return_value = fake_games
    fake_response.raise_for_status.return_value = None

    monkeypatch.setattr(rag.requests, "get", lambda *a, **k: fake_response)

    mock_store = MagicMock()
    monkeypatch.setattr(rag, "get_vector_store", lambda: mock_store)

    result = rag.ingest_games()

    assert result == {"indexed": 1}
    mock_store.add_texts.assert_called_once()
    texts = mock_store.add_texts.call_args.kwargs["texts"]
    assert "Titre : Game A" in texts[0]
    assert "Genre : Shooter" in texts[0]
    assert "Description : Desc A" in texts[0]


def test_search_games_returns_joined_context(monkeypatch):
    doc = MagicMock()
    doc.page_content = "Titre : Game A\nGenre : Shooter"
    mock_store = MagicMock()
    mock_store.similarity_search.return_value = [doc]
    monkeypatch.setattr(rag, "get_vector_store", lambda: mock_store)

    result = rag.search_games("shooter", k=1)

    assert "Titre : Game A" in result
    mock_store.similarity_search.assert_called_once_with("shooter", k=1)
