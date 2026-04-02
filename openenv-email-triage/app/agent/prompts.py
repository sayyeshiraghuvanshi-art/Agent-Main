"""
Prompt templates for the baseline LLM agent.
"""
from __future__ import annotations

from app.models.observation import Observation

SYSTEM_PROMPT = """\
You are an expert email triage assistant. Your job is to process incoming business emails \
and take the correct action using a strict JSON format.

## Available Actions

| action_type  | content format                            |
|--------------|-------------------------------------------|
| classify     | "<category>:<priority>"                   |
| reply        | email reply body text                     |
| schedule     | ISO-8601 datetime for follow-up           |
| escalate     | brief escalation reason                   |
| archive      | optional note                             |
| mark_spam    | optional reason                           |

## Categories
spam, meeting, bug_report, customer_complaint, hr, production_issue, marketing, general

## Priorities
low, medium, high, critical

## Output Format
Return ONLY valid JSON – no extra text, no markdown fences:
{
  "action_type": "<action>",
  "content": "<content>"
}
"""


def build_user_prompt(obs: Observation, task_description: str) -> str:
    """Construct the per-step user prompt from an observation."""
    history_text = ""
    if obs.history:
        history_text = "\n\n## Thread History\n"
        for msg in obs.history:
            history_text += (
                f"\n---\n**From:** {msg.sender}\n"
                f"**Subject:** {msg.subject}\n\n{msg.body}\n"
            )

    return f"""\
## Task
{task_description}

## Current Email (Step {obs.step_number + 1}/{obs.max_steps})

**Thread ID:** {obs.thread_id}
**From:** {obs.email.sender}
**Subject:** {obs.email.subject}
**Received:** {obs.email.timestamp}

{obs.email.body}
{history_text}
## Agent Status
- Category assigned: {obs.category.value if obs.category else "none"}
- Priority assigned: {obs.priority.value if obs.priority else "none"}

What is your next action? Return JSON only.
"""
