"""
Local AI API Server

A standalone FastAPI server (port 8001) that acts as the local AI backend.
No external LLM APIs are used — all logic is handled by the local engine.

Endpoints:
  GET  /health                — health check
  POST /decide                — full agent decision  
  POST /classify              — classify email only
  POST /reply                 — generate reply only
  POST /schedule              — generate follow-up datetime
  POST /escalate              — check if escalation needed
"""
from __future__ import annotations

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from local_api.engine import (
    classify_email,
    generate_reply,
    generate_schedule,
    should_escalate,
    decide_action,
)

app = FastAPI(
    title="Local Email Triage AI API",
    description="A fully local AI API for email triage — no external services required.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Request / Response models
# ---------------------------------------------------------------------------

class EmailInput(BaseModel):
    subject: str
    body: str
    sender: str = ""


class DecideInput(BaseModel):
    subject: str
    body: str
    sender: str = ""
    step_number: int = 0
    category: Optional[str] = None
    priority: Optional[str] = None
    task_name: str = "easy_task"


class ClassifyResponse(BaseModel):
    category: str
    priority: str
    classification: str  # "category:priority"


class ReplyResponse(BaseModel):
    reply: str


class ScheduleResponse(BaseModel):
    datetime_iso: str


class EscalateResponse(BaseModel):
    should_escalate: bool
    reason: str


class DecideResponse(BaseModel):
    action_type: str
    content: str


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/health", tags=["System"])
def health():
    """Check if the local AI API is running."""
    return {"status": "ok", "service": "local-email-triage-ai", "version": "1.0.0"}


@app.post("/classify", response_model=ClassifyResponse, tags=["AI"])
def classify(email: EmailInput):
    """
    Classify an email by category and priority.

    Categories: spam, meeting, bug_report, customer_complaint,
                hr, production_issue, marketing, general

    Priorities: low, medium, high, critical
    """
    category, priority = classify_email(email.subject, email.body)
    return ClassifyResponse(
        category=category,
        priority=priority,
        classification=f"{category}:{priority}",
    )


@app.post("/reply", response_model=ReplyResponse, tags=["AI"])
def reply(email: EmailInput, category: str = "general"):
    """Generate a professional reply for the given email category."""
    reply_text = generate_reply(category, email.subject, email.sender)
    return ReplyResponse(reply=reply_text)


@app.post("/schedule", response_model=ScheduleResponse, tags=["AI"])
def schedule(email: EmailInput):
    """Extract or infer a follow-up datetime from the email body."""
    dt = generate_schedule(email.body)
    return ScheduleResponse(datetime_iso=dt)


@app.post("/escalate", response_model=EscalateResponse, tags=["AI"])
def escalate(email: EmailInput, category: str = "general", priority: str = "medium"):
    """Determine whether the email requires human escalation."""
    escalate_flag, reason = should_escalate(category, priority, email.body)
    return EscalateResponse(should_escalate=escalate_flag, reason=reason)


@app.post("/decide", response_model=DecideResponse, tags=["AI"])
def decide(input: DecideInput):
    """
    Full agent decision pipeline.

    Given the current observation state, returns the best next action.
    This is the primary endpoint used by the baseline agent.
    """
    action = decide_action(
        subject=input.subject,
        body=input.body,
        sender=input.sender,
        step_number=input.step_number,
        category=input.category,
        priority=input.priority,
        task_name=input.task_name,
    )
    return DecideResponse(**action)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    uvicorn.run(
        "local_api.server:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info",
    )
