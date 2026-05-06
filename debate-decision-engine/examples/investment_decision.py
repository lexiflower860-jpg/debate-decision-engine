"""
Example: Investment Decision Debate

Run:
    python examples/investment_decision.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.debate import DebateEngine, DebateConfig

if __name__ == "__main__":
    question = (
        "Should a retail investor with a 5-year horizon allocate 30% of their portfolio "
        "to Hong Kong tech stocks (e.g., Hang Seng Tech ETF) given current macro conditions?"
    )

    config = DebateConfig(max_rounds=2, verbose=True)
    engine = DebateEngine(config=config)
    result = engine.run(question)

    print("\n\n=== FINAL RESULT ===")
    print(f"Conclusion : {result.conclusion}")
    print(f"Confidence : {result.confidence:.0%}")
    print(f"Risk Flags : {result.risk_flags}")
    print(f"Token Usage: {result.token_usage}")
