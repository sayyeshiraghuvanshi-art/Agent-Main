"""
Core OpenEnv environment: EmailTriageEnvironment.

Public interface:
  reset(task_name, seed) → Observation
  step(action)          → (Observation, Reward, done, info)
  state()               → dict
"""
from __future__ import annotations

import random
from typing import Any, Dict, Optional, Tuple

from app.config import settings
from app.env.reward import compute_reward
from app.env.state_manager import EpisodeState
from app.models.action import Action, ActionType
from app.models.observation import Category, Observation, Priority
from app.models.reward import Reward
from app.tasks.easy_task import build_easy_task
from app.tasks.hard_task import build_hard_task
from app.tasks.medium_task import build_medium_task
from app.utils.logger import get_logger

logger = get_logger(__name__)

_TASK_BUILDERS = {
    "easy_task": build_easy_task,
    "medium_task": build_medium_task,
    "hard_task": build_hard_task,
}

# Action types that conclusively end an episode
_TERMINAL_ACTIONS = {ActionType.ARCHIVE, ActionType.MARK_SPAM}


class EmailTriageEnvironment:
    """
    OpenEnv-compliant email triage environment.

    Each episode presents an email (or thread) and rewards an agent for
    correctly classifying, replying, scheduling, and/or escalating it.
    """

    def __init__(self) -> None:
        self._state: Optional[EpisodeState] = None

    # ------------------------------------------------------------------
    # OpenEnv interface
    # ------------------------------------------------------------------

    def reset(
        self,
        task_name: str = "easy_task",
        seed: Optional[int] = None,
    ) -> Observation:
        """
        Start a new episode.

        Parameters
        ----------
        task_name : str
            One of 'easy_task', 'medium_task', 'hard_task'.
        seed : int | None
            Random seed for reproducibility (defaults to settings.random_seed).

        Returns
        -------
        Observation
            Initial observation with the first email to process.
        """
        if task_name not in _TASK_BUILDERS:
            raise ValueError(
                f"Unknown task '{task_name}'. Choose from: {list(_TASK_BUILDERS)}"
            )

        effective_seed = seed if seed is not None else settings.random_seed
        rng = random.Random(effective_seed)

        build_fn = _TASK_BUILDERS[task_name]
        self._state = build_fn(rng, settings.max_steps_per_episode)

        logger.info(
            "Episode reset | task=%s seed=%s thread_id=%s",
            task_name,
            effective_seed,
            self._state.thread_id,
        )
        return self._state.to_observation()

    def step(self, action: Action) -> Tuple[Observation, Reward, bool, Dict[str, Any]]:
        """
        Execute *action* and advance the environment one step.

        Parameters
        ----------
        action : Action
            The agent's chosen action.

        Returns
        -------
        (Observation, Reward, done, info)
        """
        if self._state is None:
            raise RuntimeError("Call reset() before step().")
        if self._state.done:
            raise RuntimeError("Episode is done. Call reset() to start a new episode.")

        self._state.step_number += 1
        self._state.record_action(action.action_type, action.content)

        # Update classification state
        if action.action_type == ActionType.CLASSIFY:
            parts = action.content.lower().split(":")
            if len(parts) == 2:
                try:
                    self._state.category = Category(parts[0].strip())
                    self._state.priority = Priority(parts[1].strip())
                except ValueError:
                    pass  # Invalid enum value — reward function will penalise

        # Compute reward
        reward = compute_reward(action, self._state)
        self._state.cumulative_reward = round(
            self._state.cumulative_reward + reward.total, 4
        )

        # Determine done condition
        done = (
            action.action_type in _TERMINAL_ACTIONS
            or self._state.step_number >= self._state.max_steps
            or self._is_task_complete()
        )
        self._state.done = done

        info: Dict[str, Any] = {
            "step": self._state.step_number,
            "cumulative_reward": self._state.cumulative_reward,
            "done_reason": self._done_reason(action, done),
        }

        logger.info(
            "Step %d | action=%s | reward=%.4f | done=%s",
            self._state.step_number,
            action.action_type,
            reward.total,
            done,
        )
        return self._state.to_observation(), reward, done, info

    def state(self) -> Dict[str, Any]:
        """Return a full JSON-serialisable snapshot of the current episode state."""
        if self._state is None:
            return {"status": "not_initialised"}
        obs = self._state.to_observation()
        return {
            "observation": obs.model_dump(),
            "cumulative_reward": self._state.cumulative_reward,
            "step_number": self._state.step_number,
            "max_steps": self._state.max_steps,
            "done": self._state.done,
            "task_name": self._state.task_name,
            "actions_taken": self._state.actions_taken,
            "replied": self._state.replied,
            "scheduled": self._state.scheduled,
            "escalated": self._state.escalated,
            "archived": self._state.archived,
            "spam_marked": self._state.spam_marked,
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _is_task_complete(self) -> bool:
        """Return True when all required task sub-goals have been fulfilled."""
        if self._state is None:
            return False
        meta = self._state.task_metadata
        requires_reply = meta.get("requires_reply", False)
        requires_schedule = meta.get("requires_schedule", False)
        requires_escalation = meta.get("requires_escalation", False)

        classified = self._state.category is not None
        replied = (not requires_reply) or self._state.replied
        scheduled = (not requires_schedule) or self._state.scheduled
        escalated = (not requires_escalation) or self._state.escalated

        return classified and replied and scheduled and escalated

    def _done_reason(self, action: Action, done: bool) -> str:
        if not done:
            return "in_progress"
        if self._state and self._state.step_number >= self._state.max_steps:
            return "max_steps_reached"
        if action.action_type in _TERMINAL_ACTIONS:
            return f"terminal_action:{action.action_type}"
        return "task_complete"
