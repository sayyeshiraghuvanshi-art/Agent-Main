"""
Reward model – structured breakdown of the scalar reward signal.
"""
from __future__ import annotations

from pydantic import BaseModel, Field


class RewardBreakdown(BaseModel):
    """Per-component reward scores contributing to the total."""

    classification_score: float = Field(
        default=0.0,
        ge=0.0,
        le=0.3,
        description="Reward for correct category + priority classification (max 0.3)"
    )
    reply_score: float = Field(
        default=0.0,
        ge=0.0,
        le=0.4,
        description="Reward for a helpful, contextually accurate reply (max 0.4)"
    )
    scheduling_score: float = Field(
        default=0.0,
        ge=0.0,
        le=0.15,
        description="Reward for correctly scheduling follow-up (max 0.15)"
    )
    escalation_score: float = Field(
        default=0.0,
        ge=0.0,
        le=0.15,
        description="Reward for appropriate escalation decision (max 0.15)"
    )
    penalty: float = Field(
        default=0.0,
        le=0.0,
        description="Negative penalty (loop detection, destructive actions, bad classif.)"
    )


class Reward(BaseModel):
    """Full reward signal returned by step()."""

    total: float = Field(..., ge=-1.0, le=1.0, description="Total reward, clipped to [-1, 1]")
    breakdown: RewardBreakdown = Field(
        default_factory=RewardBreakdown,
        description="Component-level breakdown"
    )
    reason: str = Field(default="", description="Human-readable explanation")
