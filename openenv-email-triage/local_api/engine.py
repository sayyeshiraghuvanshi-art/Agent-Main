"""
Local AI Engine — No external APIs required.

Provides:
  - Email category & priority classification (weighted keyword scoring)
  - Professional reply generation (category-specific templates)
  - Follow-up scheduling (datetime extraction + defaults)
  - Escalation detection & reason generation
  - Full agent decision pipeline
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Optional


# ---------------------------------------------------------------------------
# Keyword scoring maps
# ---------------------------------------------------------------------------

CATEGORY_KEYWORDS: dict[str, list[tuple[str, float]]] = {
    "spam": [
        ("won", 3.0), ("winner", 3.0), ("gift card", 3.0), ("claim your", 2.5),
        ("click here", 2.0), ("unsubscribe", 1.5), ("free offer", 2.5),
        ("limited time", 1.5), ("act now", 2.0), ("congratulations", 1.5),
        ("lottery", 3.0), ("prize", 2.5), ("dear friend", 2.0),
        ("earn money", 2.5), ("make money fast", 3.0), ("100% free", 2.5),
    ],
    "production_issue": [
        ("production", 3.0), ("p0", 3.5), ("p1", 2.5), ("outage", 3.5),
        ("down", 2.0), ("failover", 3.0), ("100% error", 3.5), ("incident", 2.5),
        ("sev1", 3.5), ("sev2", 2.5), ("alert firing", 3.0), ("pagerduty", 2.5),
        ("on-call", 2.0), ("unavailable", 2.0), ("service degraded", 3.0),
        ("critical failure", 3.5), ("database down", 3.5), ("crash", 2.5),
        ("5xx", 2.5), ("502", 2.0), ("503", 2.0), ("500 error", 2.5),
    ],
    "bug_report": [
        ("bug", 2.5), ("exception", 2.5), ("stacktrace", 3.0), ("traceback", 3.0),
        ("error", 1.5), ("null pointer", 3.0), ("null reference", 3.0),
        ("unexpected behavior", 2.0), ("regression", 2.5), ("broken", 2.0),
        ("not working", 1.5), ("fails", 1.5), ("crash", 2.0), ("fix needed", 2.0),
        ("reproduce", 2.0), ("steps to reproduce", 2.5), ("github issue", 2.0),
        ("defect", 2.5), ("cannot login", 2.0), ("404", 1.5),
    ],
    "customer_complaint": [
        ("complaint", 3.0), ("refund", 2.5), ("wrong item", 2.5), ("terrible", 2.5),
        ("disappointed", 2.5), ("unacceptable", 2.5), ("not satisfied", 2.0),
        ("poor service", 2.5), ("angry", 2.0), ("frustrated", 2.0),
        ("never again", 2.5), ("escalate", 1.5), ("manager", 1.5),
        ("lawsuit", 3.0), ("charged incorrectly", 2.5), ("cancel my order", 2.5),
        ("return", 1.5), ("money back", 2.5), ("where is my order", 2.5),
    ],
    "meeting": [
        ("meeting", 2.5), ("call", 1.5), ("schedule", 2.0), ("agenda", 2.5),
        ("calendar", 2.0), ("invite", 2.0), ("zoom", 2.0), ("teams", 1.5),
        ("sync", 1.5), ("catch up", 2.0), ("standup", 2.0), ("discussion",  1.5),
        ("availability", 2.0), ("time slot", 2.0), ("let's meet", 2.5),
        ("conference", 2.0), ("webinar", 2.0), ("office hours", 2.0),
    ],
    "hr": [
        ("performance review", 3.0), ("hr", 2.0), ("recruiting", 2.5),
        ("interview", 2.5), ("onboarding", 2.5), ("payroll", 2.5),
        ("benefits", 2.0), ("leave request", 2.5), ("vacation", 1.5),
        ("sick day", 2.0), ("resignation", 3.0), ("offer letter", 3.0),
        ("salary", 2.5), ("promotion", 2.5), ("annual review", 2.5),
        ("human resources", 3.0), ("employee", 1.5), ("policy", 1.5),
    ],
    "marketing": [
        ("newsletter", 2.5), ("campaign", 2.0), ("promotion", 2.0),
        ("discount", 2.0), ("sale", 1.5), ("deal", 1.5), ("offer", 1.5),
        ("subscribe", 1.5), ("product launch", 2.5), ("webinar", 1.5),
        ("demo", 1.5), ("marketing", 3.0), ("announcement", 1.5),
        ("press release", 2.0), ("partnership", 2.0), ("sponsorship", 2.0),
    ],
}

PRIORITY_RULES: list[tuple[str, str, float]] = [
    # (keyword, priority, weight)
    ("p0", "critical", 10.0),
    ("sev1", "critical", 10.0),
    ("outage", "critical", 8.0),
    ("production down", "critical", 10.0),
    ("critical failure", "critical", 9.0),
    ("100% error", "critical", 9.0),
    ("urgent", "high", 5.0),
    ("asap", "high", 4.0),
    ("p1", "high", 6.0),
    ("sev2", "high", 6.0),
    ("incident", "high", 4.0),
    ("bug", "high", 3.0),
    ("complaint", "high", 3.0),
    ("important", "medium", 2.0),
    ("please review", "medium", 1.5),
    ("meeting", "medium", 1.5),
    ("follow up", "low", 1.0),
    ("newsletter", "low", 2.0),
    ("marketing", "low", 2.0),
    ("fyi", "low", 2.0),
]

ESCALATION_TRIGGERS = [
    "production_issue", "customer_complaint",
]

ESCALATION_KEYWORDS = [
    "lawsuit", "legal action", "ceo", "board", "executive", "sev1", "p0",
    "life threatening", "safety", "data breach", "security incident",
]


# ---------------------------------------------------------------------------
# Reply templates per category
# ---------------------------------------------------------------------------

REPLY_TEMPLATES: dict[str, str] = {
    "spam": (
        "Thank you for your message. This email appears to be unsolicited. "
        "We have noted your communication and taken appropriate action."
    ),
    "production_issue": (
        "Thank you for reporting this incident. Our on-call engineering team has been "
        "immediately notified and is investigating the issue with the highest priority. "
        "We will provide updates every 30 minutes until resolution. "
        "Please standby — our SRE team is actively working on a fix."
    ),
    "bug_report": (
        "Thank you for reporting this bug. I have created a ticket in our issue tracker "
        "and assigned it to the relevant engineering team. We will investigate the root cause "
        "and aim to have a fix deployed in the next sprint. "
        "I will keep you updated on progress."
    ),
    "customer_complaint": (
        "I sincerely apologize for the experience you have had. This is not the standard "
        "of service we strive to provide. I am personally escalating your case to our "
        "customer experience team to ensure this is resolved swiftly. "
        "You will hear from us within 24 hours with a concrete resolution."
    ),
    "meeting": (
        "Thank you for reaching out! I would be happy to connect. "
        "I have reviewed my calendar and can make myself available. "
        "Please feel free to send a calendar invite at your earliest convenience, "
        "and I will confirm promptly."
    ),
    "hr": (
        "Thank you for your message. I have received your request and forwarded it "
        "to our HR department for review. Someone from the HR team will follow up "
        "with you within 1-2 business days."
    ),
    "marketing": (
        "Thank you for sharing this information. We have received your marketing "
        "communication and will review it with our team. "
        "We appreciate you keeping us informed about this opportunity."
    ),
    "general": (
        "Thank you for your email. I have received your message and will review it "
        "carefully. I will get back to you with a detailed response within one business day. "
        "Please do not hesitate to follow up if you have any urgent concerns."
    ),
}


# ---------------------------------------------------------------------------
# Classification engine
# ---------------------------------------------------------------------------

def classify_email(subject: str, body: str) -> tuple[str, str]:
    """
    Classify email into (category, priority) using weighted keyword scoring.

    Returns:
        category: one of spam/meeting/bug_report/customer_complaint/hr/production_issue/marketing/general
        priority: one of low/medium/high/critical
    """
    text_lower = (subject + " " + body).lower()
    subject_lower = subject.lower()

    # --- Category scoring ---
    scores: dict[str, float] = {cat: 0.0 for cat in CATEGORY_KEYWORDS}
    for category, keywords in CATEGORY_KEYWORDS.items():
        for kw, weight in keywords:
            count = text_lower.count(kw)
            if kw in subject_lower:
                count += 1  # subject boost
            scores[category] += count * weight

    best_category = max(scores, key=lambda c: scores[c])
    if scores[best_category] < 1.0:
        best_category = "general"

    # --- Priority scoring ---
    priority_scores: dict[str, float] = {
        "critical": 0.0, "high": 0.0, "medium": 0.0, "low": 0.0
    }
    for kw, priority, weight in PRIORITY_RULES:
        if kw in text_lower:
            priority_scores[priority] += weight
        if kw in subject_lower:
            priority_scores[priority] += weight * 0.5  # extra for subject

    # Category-based priority defaults
    category_defaults = {
        "production_issue": "critical",
        "bug_report": "high",
        "customer_complaint": "high",
        "meeting": "medium",
        "hr": "medium",
        "marketing": "low",
        "spam": "low",
        "general": "medium",
    }

    best_priority_score = max(priority_scores, key=lambda p: priority_scores[p])
    if priority_scores[best_priority_score] < 2.0:
        best_priority = category_defaults.get(best_category, "medium")
    else:
        best_priority = best_priority_score

    return best_category, best_priority


# ---------------------------------------------------------------------------
# Reply generator
# ---------------------------------------------------------------------------

def generate_reply(category: str, subject: str, sender: str) -> str:
    """Generate a professional reply based on email category."""
    sender_name = _extract_name(sender)
    greeting = f"Dear {sender_name}," if sender_name else "Dear Sender,"
    template = REPLY_TEMPLATES.get(category, REPLY_TEMPLATES["general"])
    return f"{greeting}\n\n{template}\n\nBest regards,\nEmail Triage Team"


def _extract_name(sender: str) -> str:
    """Extract a name from an email address or display name."""
    # Match "Display Name <email>" format
    match = re.match(r'^([^<]+)\s*<', sender)
    if match:
        return match.group(1).strip().split()[0]
    # Extract from email address before @
    match = re.match(r'^([^@]+)@', sender)
    if match:
        raw = match.group(1).replace(".", " ").replace("_", " ")
        return raw.split()[0].capitalize()
    return ""


# ---------------------------------------------------------------------------
# Scheduling engine
# ---------------------------------------------------------------------------

def generate_schedule(body: str) -> str:
    """
    Extract or infer a follow-up datetime from the email body.
    Returns an ISO-8601 datetime string.
    """
    now = datetime.utcnow()
    body_lower = body.lower()

    # Try to extract day references
    if "tomorrow" in body_lower:
        target = now + timedelta(days=1)
    elif "next week" in body_lower:
        target = now + timedelta(weeks=1)
    elif "monday" in body_lower:
        target = _next_weekday(now, 0)
    elif "tuesday" in body_lower:
        target = _next_weekday(now, 1)
    elif "wednesday" in body_lower:
        target = _next_weekday(now, 2)
    elif "thursday" in body_lower:
        target = _next_weekday(now, 3)
    elif "friday" in body_lower:
        target = _next_weekday(now, 4)
    elif "end of day" in body_lower or "eod" in body_lower:
        target = now.replace(hour=17, minute=0, second=0, microsecond=0)
    elif "end of week" in body_lower or "eow" in body_lower:
        target = _next_weekday(now, 4)  # Friday
    else:
        # Default: follow up in 24 hours
        target = now + timedelta(hours=24)

    # Set time to 10:00 AM if not today
    if target.date() != now.date():
        target = target.replace(hour=10, minute=0, second=0, microsecond=0)

    return target.strftime("%Y-%m-%dT%H:%M:%S")


def _next_weekday(dt: datetime, weekday: int) -> datetime:
    """Return the next occurrence of a given weekday (0=Mon, 4=Fri)."""
    days_ahead = weekday - dt.weekday()
    if days_ahead <= 0:
        days_ahead += 7
    return dt + timedelta(days=days_ahead)


# ---------------------------------------------------------------------------
# Escalation engine
# ---------------------------------------------------------------------------

def should_escalate(category: str, priority: str, body: str) -> tuple[bool, str]:
    """
    Determine if the email should be escalated and why.

    Returns:
        (should_escalate: bool, reason: str)
    """
    body_lower = body.lower()

    # Always escalate critical priority in production or complaint
    if priority == "critical" and category in ESCALATION_TRIGGERS:
        return True, f"Critical {category.replace('_', ' ')} requires immediate human attention."

    # Escalate on specific high-risk keywords
    for kw in ESCALATION_KEYWORDS:
        if kw in body_lower:
            return True, f"Email contains sensitive escalation trigger: '{kw}'. Human review required."

    return False, ""


# ---------------------------------------------------------------------------
# Full agent decision pipeline
# ---------------------------------------------------------------------------

def decide_action(
    subject: str,
    body: str,
    sender: str,
    step_number: int,
    category: Optional[str],
    priority: Optional[str],
    task_name: str,
) -> dict[str, str]:
    """
    Full agent decision logic.

    Determines what action to take based on current state, task, and email content.

    Returns:
        {"action_type": str, "content": str}
    """
    # Step 1: Always classify first
    if category is None or priority is None:
        cat, pri = classify_email(subject, body)
        return {"action_type": "classify", "content": f"{cat}:{pri}"}

    # Easy task: classify only
    if task_name == "easy_task":
        cat, pri = classify_email(subject, body)
        return {"action_type": "classify", "content": f"{cat}:{pri}"}

    # Medium task: classify → reply
    if task_name == "medium_task":
        if step_number == 0:
            cat, pri = classify_email(subject, body)
            return {"action_type": "classify", "content": f"{cat}:{pri}"}
        return {
            "action_type": "reply",
            "content": generate_reply(category, subject, sender),
        }

    # Hard task: classify → reply → schedule → escalate (if needed)
    if task_name == "hard_task":
        if step_number == 0:
            cat, pri = classify_email(subject, body)
            return {"action_type": "classify", "content": f"{cat}:{pri}"}
        if step_number == 1:
            return {
                "action_type": "reply",
                "content": generate_reply(category, subject, sender),
            }
        if step_number == 2:
            return {
                "action_type": "schedule",
                "content": generate_schedule(body),
            }
        # Step 3+: escalate if needed, else archive
        needs_escalation, reason = should_escalate(category, priority, body)
        if needs_escalation:
            return {"action_type": "escalate", "content": reason}
        return {"action_type": "archive", "content": "Episode complete — no escalation required."}

    # Default fallback
    cat, pri = classify_email(subject, body)
    return {"action_type": "classify", "content": f"{cat}:{pri}"}
