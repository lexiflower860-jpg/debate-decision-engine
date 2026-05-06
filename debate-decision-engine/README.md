# Debate Decision Engine 🏛️

A multi-agent framework for complex decision-making via structured adversarial debate.

**Core insight:** Large language models operating as a single reasoning chain are prone to confident but flawed conclusions. This framework forces multiple agents with opposing stances to challenge each other's logic across multiple rounds — surfacing blind spots, unsupported assumptions, and conflicting evidence that a single-chain CoT would miss.

---

## Architecture

```
Question
   │
   ▼
┌─────────────────────────────────────────┐
│           Moderator Agent               │
│  • Decomposes question into 3–5         │
│    precise sub-propositions             │
└──────────────────┬──────────────────────┘
                   │
         ┌─────────┼─────────┐
         ▼         ▼         ▼
    [PRO Agent] [CON Agent] [SKEPTIC Agent]
    Build independent argument chains
         │         │         │
         └─────────┼─────────┘
                   │  Message Bus
                   ▼
┌─────────────────────────────────────────┐
│    Cross-Examination Rounds (N rounds)  │
│  Moderator identifies logical gaps ──► │
│  Advocates rebut & defend              │
└──────────────────┬──────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────┐
│           Synthesis Agent               │
│  • Weights arguments by reasoning       │
│    quality, not volume                  │
│  • Outputs conclusion + confidence      │
│    score + explicit risk flags          │
└─────────────────────────────────────────┘
```

### Agents

| Agent | Role |
|-------|------|
| **AdvocateAgent (Pro)** | Builds the strongest possible case *in favor* |
| **AdvocateAgent (Con)** | Builds the strongest possible case *against* |
| **AdvocateAgent (Skeptic)** | Probes hidden assumptions in *both* sides |
| **ModeratorAgent** | Decomposes questions; identifies gaps between rounds |
| **SynthesisAgent** | Produces weighted conclusion with confidence score |

Communication flows through a **MessageBus** (async-style queue), enabling agents to access the full debate history at each round without direct coupling.

---

## Quick Start

```bash
# Install
git clone https://github.com/yourname/debate-decision-engine.git
cd debate-decision-engine
pip install -r requirements.txt

# Set API key
export ANTHROPIC_API_KEY=your_key_here

# Run
python main.py "Should I quit my job to start a company?"
python main.py "Is nuclear energy net-positive for climate?" --rounds 2
python main.py --demo
python main.py "your question" --json   # machine-readable output
```

---

## Output Format

```
============================================================
  DEBATE QUESTION: Should I invest in HK tech stocks?
============================================================

[Moderator] Decomposed into 4 sub-propositions:
  1. Are HK tech valuations currently attractive relative to fundamentals?
  2. Does the regulatory environment pose a structural risk?
  ...

[Round 0] Initial Arguments
  [PRO]   Hang Seng Tech trades at a steep discount to US peers...
  [CON]   Regulatory uncertainty remains a structural overhang...
  [SKEPTIC] Both sides assume macro conditions are knowable...

[Round 1] Cross-Examination
  [Moderator] Gaps: Pro lacks evidence on earnings recovery timeline...
  ...

[Synthesis Agent] Generating final conclusion...

============================================================
  CONCLUSION (confidence=62%)
  Given mixed signals on regulatory easing and unresolved
  macro uncertainty, a moderate allocation (10–15%) may be
  defensible but a 30% allocation concentrates tail risk.

  RISK FLAGS:
    ⚠ Earnings recovery timeline is unsubstantiated
    ⚠ Geopolitical escalation scenarios are not priced in
============================================================

Total tokens — input: 18,432   output: 4,217
```

---

## Configuration

```python
from engine.debate import DebateEngine, DebateConfig
from agents.advocate import Stance

config = DebateConfig(
    max_rounds=3,           # cross-examination rounds
    advocates=[Stance.PRO, Stance.CON, Stance.SKEPTIC],
    model="claude-sonnet-4-20250514",
    verbose=True,
)

engine = DebateEngine(config=config)
result = engine.run("Your question here")

print(result.conclusion)      # str
print(result.confidence)      # float 0–1
print(result.risk_flags)      # list[str]
print(result.token_usage)     # {"input": N, "output": N}
```

---

## Why This Works Better Than Single-Chain CoT

| | Single CoT | Debate Engine |
|---|---|---|
| Bias detection | ❌ Same model, same priors | ✅ Adversarial stance forces exposure |
| Assumption surfacing | ❌ Unchallenged | ✅ Skeptic agent probes both sides |
| Confidence calibration | ❌ Often overconfident | ✅ Explicit score from synthesis |
| Explainability | ⚠ One reasoning path | ✅ Full transcript per round |
| Token cost | Low | Higher (~80–150K per decision) |

Use this for decisions that are **high-stakes, genuinely uncertain, or involve competing values**. For simple factual questions, a direct query is more efficient.

---

## License

MIT
