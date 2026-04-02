"""
Hard Task: Multi-step email thread with classification, reply, scheduling, and escalation.

This task presents a full email thread. The agent must:
  1. Classify the thread's current email (category:priority).
  2. Write a professional reply.
  3. Schedule a follow-up using action_type='schedule'.
  4. Escalate to a human if the category warrants it.

All four sub-tasks contribute to partial scoring.
Maximum score: 0.30 + 0.40 + 0.15 + 0.15 = 1.00
"""
from __future__ import annotations

import random
import uuid

from app.env.state_manager import EpisodeState
from app.models.observation import Category, Priority
from app.utils.email_generator import _TEMPLATES, generate_thread

# Categories that always require escalation
_ESCALATION_CATEGORIES = {Category.PRODUCTION_ISSUE, Category.CUSTOMER_COMPLAINT}

# Categories that always require scheduling a follow-up
_SCHEDULE_CATEGORIES = {
    Category.MEETING,
    Category.BUG_REPORT,
    Category.PRODUCTION_ISSUE,
    Category.CUSTOMER_COMPLAINT,
    Category.HR,
}

# Multi-step thread definitions (list of categories forming the thread)
_THREAD_TEMPLATES = [
    [Category.BUG_REPORT, Category.PRODUCTION_ISSUE],
    [Category.CUSTOMER_COMPLAINT, Category.CUSTOMER_COMPLAINT],
    [Category.MEETING, Category.MEETING],
    [Category.HR, Category.HR],
    [Category.PRODUCTION_ISSUE, Category.PRODUCTION_ISSUE],
]


def build_hard_task(rng: random.Random, max_steps: int) -> EpisodeState:
    """
    Build a hard-task episode with a multi-message thread.

    Returns an EpisodeState where:
      - history = earlier messages in the thread
      - email   = the latest message to act on
    """
    thread_categories = rng.choice(_THREAD_TEMPLATES)
    thread_id, current_email, history, priority = generate_thread(thread_categories, rng)

    # The primary category is the last message's category
    primary_category = thread_categories[-1]
    template = rng.choice(_TEMPLATES[primary_category])
    expected_priority: Priority = template["priority"]

    requires_escalation = primary_category in _ESCALATION_CATEGORIES
    requires_schedule = primary_category in _SCHEDULE_CATEGORIES

    return EpisodeState(
        thread_id=thread_id,
        email=current_email,
        history=history,
        task_name="hard_task",
        max_steps=max_steps,
        expected_category=primary_category,
        expected_priority=expected_priority,
        task_metadata={
            "requires_reply": True,
            "requires_schedule": requires_schedule,
            "requires_escalation": requires_escalation,
            "description": (
                "Process the full email thread: classify → reply → schedule → escalate. "
                "All actions contribute to the total score."
            ),
        },
    )
