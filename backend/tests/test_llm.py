from app.llm import build_messages, strip_emojis


def test_strip_emojis():
    assert strip_emojis("Bonjour 😀").strip() == 'Bonjour'
    assert strip_emojis("Hello 🌍!") == "Hello !"
    assert strip_emojis("Sans emoji") == "Sans emoji"


def test_build_messages_without_context():
    history = [{"role": "user", "content": "Salut"}]
    messages = build_messages(history, "Question")
    assert len(messages) == 3  # system + history + user
    assert "assistant vocal" in messages[0].content
    assert messages[1].content == "Salut"
    assert messages[2].content == "Question"


def test_build_messages_with_context():
    history = []
    messages = build_messages(history, "Question", context="Contexte RAG")
    assert "Contexte RAG" in messages[0].content
    assert "UNIQUEMENT le contexte" in messages[0].content
