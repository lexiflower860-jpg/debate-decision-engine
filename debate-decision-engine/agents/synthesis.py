"""
Synthesis Agent - Reads the full debate transcript and produces a
weighted conclusion with confidence score and risk flags.
"""

import anthropic
import json
import re
from engine.message_bus import Message

SYSTEM_PROMPT = """You are a synthesis analyst. Given a full debate transcript between
Pro, Con, and Skeptic advocates, you produce a calibrated, evidence-weighted conclusion.

You must:
- Weigh arguments by the quality of reasoning, not the volume of words
- Explicitly state which arguments were persuasive and why
- Assign a confidence score (0.0 to 1.0) to your conclusion
- List concrete risk flags that could invalidate your conclusion

Return your response as a JSON object with these fields:
{
  "conclusion": "Your nuanced conclusion in 2-4 sentences",
  "confidence": 0.0-1.0,
  "key_factors": ["factor 1", "factor 2", ...],
  "risk_flags": ["flag 1", "flag 2", ...]
}
Return ONLY the JSON. No preamble."""


class SynthesisAgent:
    def __init__(self, model: str = "claude-sonnet-4-20250514"):
        self.model = model
        self.client = anthropic.Anthropic()
        self.last_usage: dict | None = None

    def synthesize(self, question: str, transcript: list[Message]) -> dict:
        transcript_text = "\n\n".join(
            f"[Round {m.round_num}] {m.sender.upper()}:\n{m.content}"
            for m in transcript
        )
        user_prompt = (
            f"Original question: {question}\n\n"
            f"Full debate transcript:\n{transcript_text}"
        )
        raw = self._call(user_prompt)

        # Strip markdown fences
        clean = re.sub(r"^```(?:json)?\s*", "", raw.strip())
        clean = re.sub(r"\s*```$", "", clean)

        try:
            result = json.loads(clean)
            return {
                "conclusion": result.get("conclusion", raw),
                "confidence": float(result.get("confidence", 0.5)),
                "key_factors": result.get("key_factors", []),
                "risk_flags": result.get("risk_flags", []),
            }
        except (json.JSONDecodeError, ValueError):
            return {
                "conclusion": raw,
                "confidence": 0.5,
                "key_factors": [],
                "risk_flags": ["Could not parse structured output from synthesis agent"],
            }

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
