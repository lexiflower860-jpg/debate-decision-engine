"""
Message Bus - Async-style message passing between agents.
"""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Message:
    sender: str
    content: str
    round_num: int
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class MessageBus:
    """Simple in-memory message queue for agent communication."""

    def __init__(self):
        self._messages: list[Message] = []

    def publish(self, message: Message):
        self._messages.append(message)

    def get_history(self, round_num: int | None = None) -> list[Message]:
        if round_num is None:
            return list(self._messages)
        return [m for m in self._messages if m.round_num == round_num]

    def format_for_prompt(self, messages: list[Message] | None = None) -> str:
        msgs = messages or self._messages
        lines = []
        for m in msgs:
            lines.append(f"[Round {m.round_num}] {m.sender.upper()}:\n{m.content}\n")
        return "\n".join(lines)
