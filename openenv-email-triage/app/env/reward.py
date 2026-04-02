"""
Reward engine – computes per-step reward from action and episode state.

Scoring schema (bounded [0, 1]):
  classify correct category + priority  → +0.30
  helpful reply                         → +0.40
  correct scheduling                    → +0.15
  appropriate escalation                → +0.15
  loop penalty (same action ≥3×)        → -0.10 per extra repeat
  wrong classification                  → -0.20
  destructive / out-of-order action     → -0.10
"""
from __future__ import annotations

from app.env.state_manager import EpisodeState
from app.models.action import Action, ActionType
from app.models.observation import Category, Priority
from app.models.reward import Reward, RewardBreakdown
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Minimum reply length to count as a helpful response (characters)
_MIN_REPLY_LENGTH = 30

# Keywords that indicate a substantive, professional reply
_GOOD_REPLY_KEYWORDS = [
    "apologize", "apologies", "sorry", "resolved", "fix", "fixed",
    "thank", "thanks", "happy to", "please", "let me", "we will",
    "scheduled", "follow", "escalated", "addressed", "help",
    "meeting", "confirm", "attached", "forward",
]


def _reply_quality(content: str) -> float:
    """
    Heuristic reply quality score in [0, 1].

    Checks length and presence of professional-language keywords.
    """
    if len(content.strip()) < _MIN_REPLY_LENGTH:
        return 0.0
    lower = content.lower()
    hits = sum(1 for kw in _GOOD_REPLY_KEYWORDS if kw in lower)
    return min(1.0, hits / 3)


def compute_reward(action: Action, state: EpisodeState) -> Reward:
    """
    Compute the reward for *action* given the current *state*.

    Returns a :class:`Reward` instance with a detailed breakdown.
    """
    breakdown = RewardBreakdown()
    reasons: list[str] = []

    # ------------------------------------------------------------------
    # Loop penalty – detect repeated identical action types
    # ------------------------------------------------------------------
    if state.is_loop(action.action_type, threshold=3):
        breakdown.penalty -= 0.10
        reasons.append(f"Loop penalty: {action.action_type} repeated ≥3 times")

    # ------------------------------------------------------------------
    # Per-action scoring
    # ------------------------------------------------------------------
    if action.action_type == ActionType.CLASSIFY:
        # Parse "category:priority" from content
        parts = action.content.lower().split(":")
        if len(parts) == 2:
            cat_str, pri_str = parts[0].strip(), parts[1].strip()
            cat_correct = cat_str == state.expected_category.value
            pri_correct = pri_str == state.expected_priority.value
            if cat_correct and pri_correct:
                breakdown.classification_score = 0.30
                reasons.append("Classification fully correct (+0.30)")
            elif cat_correct:
                breakdown.classification_score = 0.15
                reasons.append("Category correct but priority wrong (+0.15)")
            elif pri_correct:
                breakdown.classification_score = 0.10
                reasons.append("Priority correct but category wrong (+0.10)")
            else:
                breakdown.penalty -= 0.20
                reasons.append("Classification wrong: -0.20")
        else:
            breakdown.penalty -= 0.10
            reasons.append("Malformed classify content: -0.10")

    elif action.action_type == ActionType.REPLY:
        if not state.category:
            # Replied without classifying first
            breakdown.penalty -= 0.10
            reasons.append("Replied before classifying: -0.10")
        elif state.replied:
            breakdown.penalty -= 0.05
            reasons.append("Duplicate reply: -0.05")
        else:
            quality = _reply_quality(action.content)
            breakdown.reply_score = round(0.40 * quality, 4)
            reasons.append(f"Reply quality {quality:.2f} → +{breakdown.reply_score:.2f}")
            state.replied = True

    elif action.action_type == ActionType.SCHEDULE:
        requires_schedule = state.task_metadata.get("requires_schedule", False)
        if requires_schedule and not state.scheduled:
            # Basic validation: content should look like a date/time
            if any(ch.isdigit() for ch in action.content):
                breakdown.scheduling_score = 0.15
                reasons.append("Follow-up scheduled correctly (+0.15)")
                state.scheduled = True
            else:
                breakdown.penalty -= 0.05
                reasons.append("Schedule content missing datetime: -0.05")
        elif not requires_schedule:
            breakdown.penalty -= 0.05
            reasons.append("Task does not require scheduling: -0.05")
        else:
            breakdown.penalty -= 0.05
            reasons.append("Duplicate schedule: -0.05")

    elif action.action_type == ActionType.ESCALATE:
        requires_escalation = state.task_metadata.get("requires_escalation", False)
        if requires_escalation and not state.escalated:
            breakdown.escalation_score = 0.15
            reasons.append("Escalation appropriate (+0.15)")
            state.escalated = True
        elif not requires_escalation:
            breakdown.penalty -= 0.05
            reasons.append("Unnecessary escalation: -0.05")
        else:
            breakdown.penalty -= 0.03
            reasons.append("Duplicate escalation: -0.03")

    elif action.action_type == ActionType.ARCHIVE:
        # Archiving spam or low-priority general email is fine
        if state.expected_category in (Category.SPAM, Category.MARKETING, Category.GENERAL):
            # No extra reward but not penalised
            reasons.append("Archived low-priority/spam email (neutral)")
            state.archived = True
        else:
            breakdown.penalty -= 0.10
            reasons.append("Archived important email: -0.10")
            state.archived = True

    elif action.action_type == ActionType.MARK_SPAM:
        if state.expected_category == Category.SPAM:
            # Equivalent to a correct classification
            breakdown.classification_score = 0.30
            reasons.append("Correctly marked spam (+0.30)")
        else:
            breakdown.penalty -= 0.20
            reasons.append("Marked non-spam as spam: -0.20")
        state.spam_marked = True

    # ------------------------------------------------------------------
    # Aggregate
    # ------------------------------------------------------------------
    total = round(
        breakdown.classification_score
        + breakdown.reply_score
        + breakdown.scheduling_score
        + breakdown.escalation_score
        + breakdown.penalty,
        4,
    )
    # Clip to [-1, 1]
    total = max(-1.0, min(1.0, total))

    return Reward(
        total=total,
        breakdown=breakdown,
        reason=" | ".join(reasons) if reasons else "No reward components",
    )
