"""
Medium Task: Classify email then generate a professional reply.

Required actions (in order):
  1. classify
  2. reply
"""
from __future__ import annotations

import random
import uuid

from app.env.state_manager import EpisodeState
from app.models.observation import Category, Priority
from app.utils.email_generator import _TEMPLATES, generate_email


# Categories suitable for a thoughtful reply (exclude spam/marketing)
_REPLY_CATEGORIES = [
    Category.MEETING,
    Category.BUG_REPORT,
    Category.CUSTOMER_COMPLAINT,
    Category.HR,
    Category.PRODUCTION_ISSUE,
    Category.GENERAL,
]


def build_medium_task(rng: random.Random, max_steps: int) -> EpisodeState:
    """
    Build a medium-task episode.

    The agent must:
      1. Classify the email (category:priority).
      2. Write a professional reply.

    Maximum score: 0.30 (classify) + 0.40 (reply) = 0.70
    """
    chosen_category = rng.choice(_REPLY_CATEGORIES)
    email = generate_email(chosen_category, rng)

    template = rng.choice(_TEMPLATES[chosen_category])
    expected_priority: Priority = template["priority"]

    thread_id = str(uuid.UUID(int=rng.getrandbits(128)))

    return EpisodeState(
        thread_id=thread_id,
        email=email,
        history=[],
        task_name="medium_task",
        max_steps=max_steps,
        expected_category=chosen_category,
        expected_priority=expected_priority,
        task_metadata={
            "requires_reply": True,
            "requires_schedule": False,
            "requires_escalation": False,
            "description": (
                "Classify the email, then write a professional reply using "
                "action_type='reply' with the reply text in 'content'."
            ),
        },
    )
