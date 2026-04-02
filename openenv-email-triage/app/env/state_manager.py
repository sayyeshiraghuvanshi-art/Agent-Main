"""
State manager – tracks episode state between steps.
"""
from __future__ import annotations

from typing import Dict, List, Optional

from app.models.observation import Category, EmailMessage, Observation, Priority
from app.utils.logger import get_logger

logger = get_logger(__name__)


class EpisodeState:
    """Mutable state for a single episode."""

    def __init__(
        self,
        thread_id: str,
        email: EmailMessage,
        history: List[EmailMessage],
        task_name: str,
        max_steps: int,
        expected_category: Category,
        expected_priority: Priority,
        task_metadata: dict,
    ) -> None:
        self.thread_id = thread_id
        self.email = email
        self.history: List[EmailMessage] = history
        self.task_name = task_name
        self.max_steps = max_steps
        self.expected_category = expected_category
        self.expected_priority = expected_priority
        self.task_metadata: dict = task_metadata

        # Mutable per-step fields
        self.step_number: int = 0
        self.category: Optional[Category] = None
        self.priority: Optional[Priority] = None
        self.done: bool = False

        # Action tracking
        self.actions_taken: List[dict] = []
        self.replied: bool = False
        self.scheduled: bool = False
        self.escalated: bool = False
        self.archived: bool = False
        self.spam_marked: bool = False

        # Reward accumulator
        self.cumulative_reward: float = 0.0
        self.action_type_counts: Dict[str, int] = {}

    def record_action(self, action_type: str, content: str) -> None:
        """Log an action and detect loops."""
        self.actions_taken.append({"action_type": action_type, "content": content})
        self.action_type_counts[action_type] = (
            self.action_type_counts.get(action_type, 0) + 1
        )

    def is_loop(self, action_type: str, threshold: int = 3) -> bool:
        """Return True if the same action type has been repeated >= threshold times."""
        return self.action_type_counts.get(action_type, 0) >= threshold

    def to_observation(self) -> Observation:
        """Construct an Observation snapshot from current state."""
        return Observation(
            thread_id=self.thread_id,
            email=self.email,
            sender=self.email.sender,
            history=self.history,
            category=self.category,
            priority=self.priority,
            step_number=self.step_number,
            max_steps=self.max_steps,
            task_name=self.task_name,
            metadata=self.task_metadata,
        )
