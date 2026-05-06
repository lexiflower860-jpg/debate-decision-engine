"""
Debate Engine - Orchestrates the full multi-agent debate pipeline.
"""

from dataclasses import dataclass, field
from typing import Optional
from agents.advocate import AdvocateAgent, Stance
from agents.moderator import ModeratorAgent
from agents.synthesis import SynthesisAgent
from engine.message_bus import MessageBus, Message


@dataclass
class DebateConfig:
    max_rounds: int = 3
    advocates: list[Stance] = field(
        default_factory=lambda: [Stance.PRO, Stance.CON, Stance.SKEPTIC]
    )
    model: str = "claude-sonnet-4-20250514"
    verbose: bool = True


@dataclass
class DebateResult:
    question: str
    conclusion: str
    confidence: float          # 0–1
    risk_flags: list[str]
    round_transcripts: list[dict]
    token_usage: dict


class DebateEngine:
    """
    Multi-agent debate framework for complex decisions.

    Flow:
        1. Decompose question into sub-propositions  (Moderator)
        2. Each Advocate builds an independent argument chain
        3. Cross-examination rounds: Advocates challenge each other
        4. Moderator identifies logical gaps after each round
        5. Synthesis Agent produces weighted conclusion
    """

    def __init__(self, config: Optional[DebateConfig] = None):
        self.config = config or DebateConfig()
        self.bus = MessageBus()
        self.moderator = ModeratorAgent(self.config.model)
        self.advocates = [
            AdvocateAgent(stance, self.config.model)
            for stance in self.config.advocates
        ]
        self.synthesis = SynthesisAgent(self.config.model)
        self.total_tokens = {"input": 0, "output": 0}

    # ------------------------------------------------------------------
    def run(self, question: str) -> DebateResult:
        self._log(f"\n{'='*60}")
        self._log(f"  DEBATE QUESTION: {question}")
        self._log(f"{'='*60}\n")

        # Phase 1 – Decompose
        sub_propositions = self.moderator.decompose(question)
        self._track(self.moderator)
        self._log(f"[Moderator] Decomposed into {len(sub_propositions)} sub-propositions:")
        for i, p in enumerate(sub_propositions, 1):
            self._log(f"  {i}. {p}")

        transcripts: list[dict] = []

        # Phase 2 – Initial arguments
        self._log("\n[Round 0] Initial Arguments")
        initial_args: dict[str, str] = {}
        for advocate in self.advocates:
            arg = advocate.argue(question, sub_propositions, history=[])
            self._track(advocate)
            initial_args[advocate.stance.value] = arg
            self._log(f"\n  [{advocate.stance.value.upper()}]\n  {arg[:300]}...")
            self.bus.publish(Message(
                sender=advocate.stance.value,
                content=arg,
                round_num=0,
            ))

        transcripts.append({"round": 0, "arguments": dict(initial_args)})

        # Phase 3 – Cross-examination rounds
        for round_num in range(1, self.config.max_rounds + 1):
            self._log(f"\n[Round {round_num}] Cross-Examination")
            history = self.bus.get_history()

            # Moderator identifies gaps
            gaps = self.moderator.identify_gaps(history)
            self._track(self.moderator)
            self._log(f"\n  [Moderator] Gaps identified: {gaps[:200]}...")

            round_args: dict[str, str] = {}
            for advocate in self.advocates:
                rebuttal = advocate.rebut(
                    question=question,
                    gaps=gaps,
                    history=history,
                )
                self._track(advocate)
                round_args[advocate.stance.value] = rebuttal
                self._log(f"\n  [{advocate.stance.value.upper()} rebuttal]\n  {rebuttal[:250]}...")
                self.bus.publish(Message(
                    sender=advocate.stance.value,
                    content=rebuttal,
                    round_num=round_num,
                ))

            transcripts.append({
                "round": round_num,
                "gaps": gaps,
                "arguments": round_args,
            })

        # Phase 4 – Synthesis
        self._log("\n[Synthesis Agent] Generating final conclusion...")
        result = self.synthesis.synthesize(
            question=question,
            transcript=self.bus.get_history(),
        )
        self._track(self.synthesis)

        self._log(f"\n{'='*60}")
        self._log(f"  CONCLUSION (confidence={result['confidence']:.0%})")
        self._log(f"  {result['conclusion']}")
        self._log(f"\n  RISK FLAGS:")
        for flag in result["risk_flags"]:
            self._log(f"    ⚠ {flag}")
        self._log(f"{'='*60}\n")
        self._log(f"Total tokens — input: {self.total_tokens['input']:,}  output: {self.total_tokens['output']:,}")

        return DebateResult(
            question=question,
            conclusion=result["conclusion"],
            confidence=result["confidence"],
            risk_flags=result["risk_flags"],
            round_transcripts=transcripts,
            token_usage=dict(self.total_tokens),
        )

    # ------------------------------------------------------------------
    def _track(self, agent):
        u = agent.last_usage
        if u:
            self.total_tokens["input"] += u.get("input_tokens", 0)
            self.total_tokens["output"] += u.get("output_tokens", 0)

    def _log(self, msg: str):
        if self.config.verbose:
            print(msg)
