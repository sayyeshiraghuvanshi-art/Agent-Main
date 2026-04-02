"""
Observation model – what the agent sees at each step.
"""
from __future__ import annotations

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class Priority(str, Enum):
    """Email urgency levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Category(str, Enum):
    """Pre-defined email categories."""
    SPAM = "spam"
    MEETING = "meeting"
    BUG_REPORT = "bug_report"
    CUSTOMER_COMPLAINT = "customer_complaint"
    HR = "hr"
    PRODUCTION_ISSUE = "production_issue"
    GENERAL = "general"
    MARKETING = "marketing"


class EmailMessage(BaseModel):
    """A single email in a thread."""
    message_id: str = Field(..., description="Unique message identifier")
    sender: str = Field(..., description="Sender email address")
    subject: str = Field(..., description="Email subject line")
    body: str = Field(..., description="Full email body text")
    timestamp: str = Field(..., description="ISO-8601 timestamp")
    is_reply: bool = Field(default=False, description="True if this is a reply")


class Observation(BaseModel):
    """Full observation returned by reset() and step()."""

    thread_id: str = Field(..., description="Unique conversation thread identifier")
    email: EmailMessage = Field(..., description="The current email to process")
    sender: str = Field(..., description="Sender address (convenience accessor)")
    history: List[EmailMessage] = Field(
        default_factory=list,
        description="Previous messages in this thread (oldest first)"
    )
    category: Optional[Category] = Field(
        default=None,
        description="Assigned category (None until agent classifies)"
    )
    priority: Optional[Priority] = Field(
        default=None,
        description="Assigned priority (None until agent classifies)"
    )
    step_number: int = Field(default=0, description="Current step within episode")
    max_steps: int = Field(default=10, description="Maximum steps before done=True")
    task_name: str = Field(default="easy_task", description="Active task identifier")
    metadata: dict = Field(default_factory=dict, description="Extra task-specific data")
