"""
Deterministic grader – scores a completed episode in [0.0, 1.0].

Grading is computed from the episode's accumulated state:
  - Was the category correctly classified?
  - Was a reply sent (if required)?
  - Was a follow-up scheduled (if required)?
  - Was escalation triggered (if required)?

Partial credit is awarded for each completed sub-goal.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.env.state_manager import EpisodeState


@dataclass
class GradeResult:
    """Structured grading output."""

    score: float          # Final score in [0.0, 1.0]
    max_score: float      # Maximum achievable score for this task
    details: dict         # Component-level breakdown


def grade_episode(state: EpisodeState) -> GradeResult:
    """
    Grade a completed episode deterministically.

    Weights:
      classification correct    → 0.30
      reply sent (if required)  → 0.40
      schedule set (if req.)    → 0.15
      escalation done (if req.) → 0.15

    Partial credit is given even if the episode is still in progress
    (e.g. for the grader endpoint).
    """
    meta = state.task_metadata
    requires_reply = meta.get("requires_reply", False)
    requires_schedule = meta.get("requires_schedule", False)
    requires_escalation = meta.get("requires_escalation", False)

    # --- Classification (0.30) ---
    classification_score = 0.0
    if state.category == state.expected_category and state.priority == state.expected_priority:
        classification_score = 0.30
    elif state.category == state.expected_category:
        classification_score = 0.15
    elif state.priority == state.expected_priority:
        classification_score = 0.10

    # --- Reply (0.40) ---
    reply_score = 0.0
    if requires_reply:
        if state.replied:
            reply_score = 0.40

    # --- Schedule (0.15) ---
    schedule_score = 0.0
    if requires_schedule:
        if state.scheduled:
            schedule_score = 0.15

    # --- Escalation (0.15) ---
    escalation_score = 0.0
    if requires_escalation:
        if state.escalated:
            escalation_score = 0.15

    # Determine max achievable score for this task config
    max_score = 0.30  # classification always counts
    if requires_reply:
        max_score += 0.40
    if requires_schedule:
        max_score += 0.15
    if requires_escalation:
        max_score += 0.15

    total = round(classification_score + reply_score + schedule_score + escalation_score, 4)
    # Normalise relative to max achievable
    normalised = round(total / max_score, 4) if max_score > 0 else 0.0

    return GradeResult(
        score=normalised,
        max_score=max_score,
        details={
            "classification_score": classification_score,
            "reply_score": reply_score,
            "schedule_score": schedule_score,
            "escalation_score": escalation_score,
            "raw_total": total,
            "max_score": max_score,
            "normalised_score": normalised,
            "expected_category": state.expected_category.value,
            "expected_priority": state.expected_priority.value,
            "got_category": state.category.value if state.category else None,
            "got_priority": state.priority.value if state.priority else None,
            "replied": state.replied,
            "scheduled": state.scheduled,
            "escalated": state.escalated,
        },
    )
