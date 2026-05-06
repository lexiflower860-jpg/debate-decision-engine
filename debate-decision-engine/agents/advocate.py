"""
Advocate Agent - Argues for a specific stance (PRO / CON / SKEPTIC).
"""

import anthropic
from enum import Enum
from engine.message_bus import Message


class Stance(Enum):
    PRO = "pro"
    CON = "con"
    SKEPTIC = "skeptic"


STANCE_PERSONAS = {
    Stance.PRO: (
        "You are a Pro Advocate. Your role is to build the strongest possible case "
        "IN FAVOR of the proposition. Use evidence, analogies, and logical reasoning. "
        "Be rigorous but advocate clearly for your position."
    ),
    Stance.CON: (
        "You are a Con Advocate. Your role is to build the strongest possible case "
        "AGAINST the proposition. Identify risks, counterexamples, and flawed assumptions. "
        "Be rigorous but advocate clearly for your position."
    ),
    Stance.SKEPTIC: (
        "You are a Skeptic. You neither fully support nor fully oppose the proposition. "
        "Your role is to probe the hidden assumptions in BOTH sides, question what is "
        "unknowable, and highlight where evidence is weak or ambiguous."
    ),
}


class AdvocateAgent:
    def __init__(self, stance: Stance, model: str = "claude-sonnet-4-20250514"):
        self.stance = stance
        self.model = model
        self.client = anthropic.Anthropic()
        self.last_usage: dict | None = None

    # ------------------------------------------------------------------
    def argue(
        self,
        question: str,
        sub_propositions: list[str],
        history: list[Message],
    ) -> str:
        """Build initial argument chain for the question."""
        props_text = "\n".join(f"  {i+1}. {p}" for i, p in enumerate(sub_propositions))
        user_prompt = (
            f"The main question is:\n{question}\n\n"
            f"The moderator has broken it into these sub-propositions:\n{props_text}\n\n"
            "Build a structured argument chain. For each sub-proposition, state:\n"
            "  • Your position\n"
            "  • Key evidence or reasoning\n"
            "  • The strongest objection you anticipate\n\n"
            "Be specific. Avoid vague generalities."
        )
        return self._call(user_prompt)

    def rebut(
        self,
        question: str,
        gaps: str,
        history: list[Message],
    ) -> str:
        """Rebut other advocates' arguments, addressing identified gaps."""
        history_text = self._format_history(history)
        user_prompt = (
            f"The main question is:\n{question}\n\n"
            f"The debate so far:\n{history_text}\n\n"
            f"The moderator identified these logical gaps and weaknesses:\n{gaps}\n\n"
            "Write a rebuttal that:\n"
            "  1. Directly challenges the weakest argument from an opposing advocate\n"
            "  2. Defends your own position against the sharpest criticism raised\n"
            "  3. Addresses at least one of the moderator's identified gaps\n\n"
            "Be concise and precise."
        )
        return self._call(user_prompt)

    # ------------------------------------------------------------------
    def _call(self, user_prompt: str) -> str:
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1000,
            system=STANCE_PERSONAS[self.stance],
            messages=[{"role": "user", "content": user_prompt}],
        )
        self.last_usage = {
            "input_tokens": response.usage.input_tokens,
            "output_tokens": response.usage.output_tokens,
        }
        return response.content[0].text

    @staticmethod
    def _format_history(history: list[Message]) -> str:
        if not history:
            return "(No prior messages)"
        return "\n\n".join(
            f"[Round {m.round_num}] {m.sender.upper()}:\n{m.content}"
            for m in history
        )
