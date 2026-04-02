"""
Easy Task: Classify spam vs. important email.

The agent receives a single email and must classify it correctly.
Required actions: classify (mark_spam also accepted for spam emails)
"""
from __future__ import annotations

import random

from app.env.state_manager import EpisodeState
from app.models.observation import Category, Priority
from app.utils.email_generator import generate_email


def build_easy_task(rng: random.Random, max_steps: int) -> EpisodeState:
    """
    Build an easy-task episode.

    The episode contains exactly one email. The agent must:
      1. Classify it (category:priority).

    Expected score: 0.30 for correct classification.
    """
    # Randomly pick a category for this episode
    categories = [
        Category.SPAM,
        Category.MEETING,
        Category.BUG_REPORT,
        Category.CUSTOMER_COMPLAINT,
        Category.HR,
        Category.PRODUCTION_ISSUE,
        Category.MARKETING,
        Category.GENERAL,
    ]
    chosen_category = rng.choice(categories)

    email = generate_email(chosen_category, rng)

    # Derive expected priority from template
    from app.utils.email_generator import _TEMPLATES
    template = rng.choice(_TEMPLATES[chosen_category])
    expected_priority: Priority = template["priority"]

    import uuid as _uuid
    thread_id = str(_uuid.UUID(int=rng.getrandbits(128)))

    return EpisodeState(
        thread_id=thread_id,
        email=email,
        history=[],
        task_name="easy_task",
        max_steps=max_steps,
        expected_category=chosen_category,
        expected_priority=expected_priority,
        task_metadata={
            "requires_reply": False,
            "requires_schedule": False,
            "requires_escalation": False,
            "description": (
                "Classify the email by category and priority. "
                "Use action_type='classify' with content='<category>:<priority>'."
            ),
        },
    )
