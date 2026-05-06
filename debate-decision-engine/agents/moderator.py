"""
Moderator Agent - Decomposes questions and surfaces logical gaps between rounds.
"""

import anthropic
import json
import re
from engine.message_bus import Message

SYSTEM_PROMPT = """You are a rigorous debate moderator trained in formal logic and critical thinking.
Your responsibilities:
1. Decompose complex questions into precise, testable sub-propositions.
2. After each debate round, identify logical fallacies, unsupported claims, and missing evidence.
Be neutral. Do not take sides. Be concise and surgical in your analysis."""


class ModeratorAgent:
    def __init__(self, model: str = "claude-sonnet-4-20250514"):
        self.model = model
        self.client = anthropic.Anthropic()
        self.last_usage: dict | None = None

    # ------------------------------------------------------------------
    def decompose(self, question: str) -> list[str]:
        """Break the question into 3–5 debatable sub-propositions."""
        response = self._call(
            f"Decompose this question into 3 to 5 precise, debatable sub-propositions.\n"
            f"Return ONLY a JSON array of strings. No explanation.\n\n"
            f"Question: {question}"
        )
        text = response.strip()
        # Strip markdown code fences if present
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
        try:
            propositions = json.loads(text)
            if isinstance(propositions, list):
                return [str(p) for p in propositions]
        except json.JSONDecodeError:
            pass
        # Fallback: split on newlines
        return [line.strip("- •1234567890. ") for line in text.splitlines() if line.strip()]

    def identify_gaps(self, history: list[Message]) -> str:
        """Identify logical gaps and weaknesses across all advocate arguments."""
        history_text = "\n\n".join(
            f"[Round {m.round_num}] {m.sender.upper()}:\n{m.content}"
            for m in history
        )
        return self._call(
            f"Review the following debate transcript and identify:\n"
            f"  1. Logical fallacies or unsupported claims (cite the speaker)\n"
            f"  2. Key evidence that is missing from ALL sides\n"
            f"  3. Assumptions that have not been questioned\n\n"
            f"Be specific. Max 250 words.\n\n"
            f"Transcript:\n{history_text}"
        )

    # ------------------------------------------------------------------
    def _call(self, user_prompt: str) -> str:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )
        self.last_usage = {
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        }
        return response.content[0].text
