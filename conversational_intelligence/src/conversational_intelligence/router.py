import re
import unicodedata

from .types import LLMClient, RouteDecision, Turn, TurnType

_SMALL_TALK_MESSAGES = {
    "hi",
    "hi there",
    "hello",
    "hello there",
    "hey",
    "hey there",
    "good morning",
    "good afternoon",
    "good evening",
    "thanks",
    "thank you",
    "thanks a lot",
    "thank you very much",
    "much appreciated",
    "ok",
    "okay",
    "ok thanks",
    "okay thanks",
    "got it",
    "understood",
    "sure",
    "yes",
    "no",
    "yep",
    "yeah",
    "great",
    "cool",
    "bye",
    "goodbye",
    "see you",
    "take care",
    "سلام",
    "سلام علیک",
    "سلام علیکم",
    "السلام علیکم",
    "ممنون",
    "مرسی",
    "سپاس",
    "خداحافظ",
    "باشه",
    "متشکرم",
    "صبح بخیر",
    "شب بخیر",
    "salam aleik",
    "salam alaik",
    "salam alaikum",
    "salaam alaikum",
}

_CLASSIFICATION_SYSTEM_PROMPT = """Classify the latest user message using its conversation history.
Choose exactly one label:
- small_talk: a greeting, thanks, or simple acknowledgment with no information request
- new_question: a new request or question
- follow_up: a request that refers to or continues prior conversation
Return only the label: small_talk, new_question, or follow_up.
If uncertain, return uncertain."""


def _normalize_short_message(message: str) -> str:
    normalized = unicodedata.normalize("NFKC", message).casefold()
    normalized = re.sub(r"[^\w\s]", " ", normalized, flags=re.UNICODE)
    return " ".join(normalized.split())


def rule_based_classify(message: str) -> TurnType | None:
    normalized = _normalize_short_message(message)
    if not normalized or len(normalized) > 48 or len(normalized.split()) > 5:
        return None

    if normalized in _SMALL_TALK_MESSAGES:
        return TurnType.SMALL_TALK
    return None


def llm_classify(
    message: str,
    history: list[Turn],
    llm_client: LLMClient,
) -> RouteDecision:
    formatted_history = "\n".join(
        f"{turn.role}: {turn.content}" for turn in history
    )
    user_prompt = (
        f"Conversation history:\n{formatted_history or '(none)'}\n\n"
        f"Latest user message:\n{message}"
    )

    output = llm_client.generate_response(
        system_prompt=_CLASSIFICATION_SYSTEM_PROMPT,
        user_prompt=user_prompt,
    )

    label = output.strip().casefold() if isinstance(output, str) else ""
    if label == TurnType.SMALL_TALK.value:
        return RouteDecision(TurnType.SMALL_TALK, needs_retrieval=False)
    if label == TurnType.NEW_QUESTION.value:
        return RouteDecision(TurnType.NEW_QUESTION, needs_retrieval=True)
    if label == TurnType.FOLLOW_UP.value:
        return RouteDecision(TurnType.FOLLOW_UP, needs_retrieval=True)

    return RouteDecision(
        turn_type=TurnType.NEW_QUESTION,
        needs_retrieval=True,
    )
