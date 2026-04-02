"""
Standalone baseline agent runner.

Usage:
  OPENAI_API_KEY=sk-... python scripts/run_baseline.py [--task easy_task] [--seed 42] [--all]
"""
from __future__ import annotations

import argparse
import json
import sys
import os

# Ensure the project root is on PYTHONPATH
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.agent.baseline_agent import BaselineAgent
from app.env.environment import EmailTriageEnvironment


def run_task(task_name: str, seed: int) -> dict:
    env = EmailTriageEnvironment()
    try:
        agent = BaselineAgent()
    except ValueError as exc:
        print(f"[ERROR] {exc}")
        sys.exit(1)

    result = agent.run_episode(env, task_name=task_name, seed=seed)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the baseline email triage agent.")
    parser.add_argument(
        "--task",
        choices=["easy_task", "medium_task", "hard_task"],
        default="easy_task",
        help="Task to run",
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run all three tasks in sequence",
    )
    args = parser.parse_args()

    tasks = (
        ["easy_task", "medium_task", "hard_task"] if args.all else [args.task]
    )

    all_scores = {}
    for task in tasks:
        print(f"\n{'='*60}")
        print(f"  Running: {task} (seed={args.seed})")
        print(f"{'='*60}")
        result = run_task(task, args.seed)

        print(f"\nSteps taken : {result['total_steps']}")
        print(f"Cumul. reward: {result['cumulative_reward']}")
        print(f"Final score  : {result['grade']['score']:.4f} / {result['grade']['max_score']:.2f}")
        print("\nStep log:")
        for step in result["steps"]:
            print(
                f"  [{step['step']:02d}] {step['action_type']:<12} "
                f"reward={step['reward']:+.4f}  {step['reward_reason'][:60]}"
            )

        all_scores[task] = result["grade"]["score"]

    print(f"\n{'='*60}")
    print("  Summary")
    print(f"{'='*60}")
    for task, score in all_scores.items():
        print(f"  {task:<20} score = {score:.4f}")

    # Output machine-readable JSON to stdout
    print("\n--- JSON OUTPUT ---")
    print(json.dumps({"scores": all_scores}, indent=2))


if __name__ == "__main__":
    main()
