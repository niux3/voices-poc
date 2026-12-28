import os
import re
from functools import lru_cache

from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage

EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F9FF"  # symboles et pictogrammes
    "\U0001FA00-\U0001FAFF"  # symboles étendus
    "\U00002600-\U000027BF"  # divers symboles
    "\U0001F000-\U0001F02F"  # mahjong, dominos, cartes
    "]+",
    flags=re.UNICODE,
)
LLM_MODEL = os.getenv("LLM_MODEL", "nvidia/nemotron-3.5-super-vl-120b-a12b")
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "Tu es un assistant vocal sympathique. Réponds en français, de façon concise "
    "et naturelle, comme dans une conversation orale. Tu ne dois pas insérer "
    "d'emoticon ou emoji !",
)


def strip_emojis(text: str) -> str:
    return " ".join(EMOJI_RE.sub("", text).split())


@lru_cache
def get_llm() -> ChatNVIDIA:
    # La clé est lue depuis la variable d'environnement ANTHROPIC_API_KEY
    model = ChatNVIDIA(
        model=LLM_MODEL,
        temperature=0.2,
        max_tokens=int(os.getenv("LLM_MAX_TOKENS", "1000")),
    )
    return model


def build_messages(history: list[dict], user_text: str, context: str = "") -> list[BaseMessage]:
    system_content = SYSTEM_PROMPT
    if context:
        system_content += (
            "\n\nUtilise UNIQUEMENT le contexte ci-dessous pour répondre. "
            "Si l'information n'y est pas, dis-le clairement.\n\n"
            f"Contexte:\n{context}"
        )

    messages: list[BaseMessage] = [SystemMessage(system_content)]
    for m in history:
        cls = HumanMessage if m["role"] == "user" else AIMessage
        messages.append(cls(m["content"]))
    messages.append(HumanMessage(user_text))
    return messages


def chunk_text(chunk) -> str:
    content = chunk.content
    if isinstance(content, str):
        text = content
    elif not content:
        return ""
    else:
        text = "".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )
    return strip_emojis(text)
