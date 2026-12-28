from app import db


def test_create_conversation():
    conv_id = db.create_conversation()
    assert conv_id > 0
    assert db.conversation_exists(conv_id)


def test_conversation_not_exists():
    assert not db.conversation_exists(999999)


def test_add_and_list_messages():
    conv_id = db.create_conversation()
    db.add_message(conv_id, "user", "Bonjour")
    db.add_message(conv_id, "assistant", "Salut")
    msgs = db.list_messages(conv_id)
    assert len(msgs) == 2
    assert msgs[0]["role"] == "user"
    assert msgs[0]["content"] == "Bonjour"
    assert msgs[1]["role"] == "assistant"
    assert msgs[1]["content"] == "Salut"


def test_messages_isolated_by_conversation():
    c1 = db.create_conversation()
    c2 = db.create_conversation()
    db.add_message(c1, "user", "msg1")
    db.add_message(c2, "user", "msg2")
    assert len(db.list_messages(c1)) == 1
    assert db.list_messages(c1)[0]["content"] == "msg1"
    assert len(db.list_messages(c2)) == 1
    assert db.list_messages(c2)[0]["content"] == "msg2"
