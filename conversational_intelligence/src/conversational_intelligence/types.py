from dataclasses import dataclass
from enum import Enum
from typing import Protocol


@dataclass(frozen=True)
class Turn:
    role: str
    content: str


class LLMClient(Protocol):
    def generate_response(self, system_prompt: str, user_prompt: str) -> str:
        ...


class TurnType(Enum):
    SMALL_TALK = "small_talk"
    NEW_QUESTION = "new_question"
    FOLLOW_UP = "follow_up"


@dataclass
class RouteDecision:
    turn_type: TurnType
    needs_retrieval: bool
    confidence: float | None = None
