"""
Local AI Agent — uses the local AI API server (port 8001).

No external LLM services (OpenAI, Gemini, etc.) are used.
All decisions are made by our local_api/engine.py running on http://localhost:8001
"""
from __future__ import annotations

from typing import Optional

import requests

from app.env.environment import EmailTriageEnvironment
from app.models.action import Action, ActionType
from app.models.observation import Observation
from app.tasks.grader import grade_episode, GradeResult
from app.utils.logger import get_logger

logger = get_logger(__name__)

LOCAL_AI_URL = "http://localhost:8001"


class BaselineAgent:
    """
    Email triage agent powered by the local AI API.

    Calls http://localhost:8001/decide for each step — no external APIs needed.
    """

    def __init__(self, api_key: Optional[str] = None) -> None:
        # api_key is ignored — kept for interface compatibility
        self._base_url = LOCAL_AI_URL
        self._check_local_api()

    def _check_local_api(self) -> None:
        """Verify local AI API is reachable."""
        try:
            resp = requests.get(f"{self._base_url}/health", timeout=3)
            resp.raise_for_status()
            logger.info("Local AI API connected at %s", self._base_url)
        except Exception as exc:
            raise RuntimeError(
                f"Local AI API is not running at {self._base_url}. "
                f"Start it first with:\n"
                f"  python -m local_api.server\n"
                f"Error: {exc}"
            )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def run_episode(
        self,
        env: EmailTriageEnvironment,
        task_name: str = "easy_task",
        seed: Optional[int] = None,
    ) -> dict:
        """
        Run a full episode on *env* for *task_name*.

        Returns a dict with per-step details and the final grade.
        """
        obs = env.reset(task_name=task_name, seed=seed)

        episode_log = []
        done = False
        info: dict = {}

        while not done:
            action = self._choose_action(obs, task_name)
            logger.info(
                "Agent action: %s | content: %.80s",
                action.action_type,
                action.content,
            )

            obs, reward, done, info = env.step(action)

            episode_log.append({
                "step": info["step"],
                "action_type": str(action.action_type),
                "content": action.content[:120],
                "reward": reward.total,
                "reward_reason": reward.reason,
                "cumulative_reward": info["cumulative_reward"],
                "done": done,
            })

        grade: GradeResult = grade_episode(env._state)  # type: ignore[arg-type]

        return {
            "task_name": task_name,
            "seed": seed,
            "steps": episode_log,
            "total_steps": len(episode_log),
            "cumulative_reward": info.get("cumulative_reward", 0.0),
            "grade": {
                "score": grade.score,
                "max_score": grade.max_score,
                "details": grade.details,
            },
            "agent": "local-ai (no external API)",
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _choose_action(self, obs: Observation, task_name: str) -> Action:
        """Call local AI API /decide endpoint to get the next action."""
        payload = {
            "subject": obs.email.subject,
            "body": obs.email.body,
            "sender": obs.email.sender,
            "step_number": obs.step_number,
            "category": obs.category.value if obs.category else None,
            "priority": obs.priority.value if obs.priority else None,
            "task_name": task_name,
        }

        try:
            resp = requests.post(
                f"{self._base_url}/decide",
                json=payload,
                timeout=5,
            )
            resp.raise_for_status()
            data = resp.json()
            return Action(
                action_type=ActionType(data["action_type"]),
                content=str(data["content"]),
            )
        except Exception as exc:
            logger.warning("Local AI API call failed (%s), using heuristic fallback", exc)
            return self._heuristic_fallback(obs)

    @staticmethod
    def _heuristic_fallback(obs: Observation) -> Action:
        """Simple keyword fallback if local API is temporarily unreachable."""
        subject = obs.email.subject.lower()
        body = obs.email.body.lower()
        text = subject + " " + body

        if any(kw in text for kw in ["won", "gift card", "click", "claim"]):
            return Action(action_type=ActionType.CLASSIFY, content="spam:low")
        if any(kw in text for kw in ["production", "p0", "outage", "sev1"]):
            return Action(action_type=ActionType.CLASSIFY, content="production_issue:critical")
        if any(kw in text for kw in ["bug", "exception", "stacktrace", "error"]):
            return Action(action_type=ActionType.CLASSIFY, content="bug_report:high")
        if any(kw in text for kw in ["meeting", "call", "schedule", "agenda"]):
            return Action(action_type=ActionType.CLASSIFY, content="meeting:medium")
        if any(kw in text for kw in ["complaint", "refund", "wrong item"]):
            return Action(action_type=ActionType.CLASSIFY, content="customer_complaint:high")
        return Action(action_type=ActionType.CLASSIFY, content="general:medium")
