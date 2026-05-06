#!/usr/bin/env python3
"""
Debate Decision Engine — CLI entry point.

Usage:
    python main.py "Should I invest heavily in Chinese tech stocks in 2025?"
    python main.py "Should my startup prioritize growth over profitability?" --rounds 2
    python main.py --demo
"""

import argparse
import json
import sys
from engine.debate import DebateEngine, DebateConfig


DEMO_QUESTIONS = [
    "Should I invest heavily in Chinese tech stocks right now?",
    "Is pursuing a PhD worth it for a student interested in both academia and industry?",
    "Should a startup prioritize user growth over revenue in its first two years?",
]


def main():
    parser = argparse.ArgumentParser(
        description="Multi-Agent Debate Decision Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("question", nargs="?", help="The question to debate")
    parser.add_argument("--rounds", type=int, default=3, help="Number of cross-examination rounds (default: 3)")
    parser.add_argument("--quiet", action="store_true", help="Suppress verbose output")
    parser.add_argument("--json", action="store_true", help="Output final result as JSON")
    parser.add_argument("--demo", action="store_true", help="Run a demo question")
    args = parser.parse_args()

    if args.demo:
        import random
        question = random.choice(DEMO_QUESTIONS)
        print(f"[Demo mode] Selected question: {question}\n")
    elif args.question:
        question = args.question
    else:
        parser.print_help()
        sys.exit(1)

    config = DebateConfig(
        max_rounds=args.rounds,
        verbose=not args.quiet,
    )

    engine = DebateEngine(config=config)
    result = engine.run(question)

    if args.json:
        print(json.dumps({
            "question": result.question,
            "conclusion": result.conclusion,
            "confidence": result.confidence,
            "risk_flags": result.risk_flags,
            "token_usage": result.token_usage,
        }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
