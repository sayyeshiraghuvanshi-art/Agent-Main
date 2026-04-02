"""
Action model – what the agent can do each step.
"""
from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class ActionType(str, Enum):
    """All supported agent actions."""
    CLASSIFY = "classify"
    REPLY = "reply"
    SCHEDULE = "schedule"
    ESCALATE = "escalate"
    ARCHIVE = "archive"
    MARK_SPAM = "mark_spam"


class Action(BaseModel):
    """A single agent action submitted via POST /step."""

    action_type: ActionType = Field(
        ...,
        description="The kind of action to perform"
    )
    content: str = Field(
        default="",
        description=(
            "Free-text payload whose meaning depends on action_type:\n"
            "  classify  → 'category:priority' e.g. 'bug_report:high'\n"
            "  reply     → the reply text\n"
            "  schedule  → ISO datetime string for follow-up\n"
            "  escalate  → escalation reason / note\n"
            "  archive   → optional note\n"
            "  mark_spam → optional reason"
        )
    )
    metadata: dict = Field(
        default_factory=dict,
        description="Optional extra parameters (e.g. confidence scores)"
    )
