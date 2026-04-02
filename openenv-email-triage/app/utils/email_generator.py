"""
Realistic email dataset generator for openenv-email-triage.

Produces deterministic emails based on a seed so episodes are reproducible.
"""
from __future__ import annotations

import random
import uuid
from datetime import datetime, timezone, timedelta
from typing import List

from app.models.observation import Category, EmailMessage, Priority


# ---------------------------------------------------------------------------
# Raw email templates per category
# ---------------------------------------------------------------------------

_TEMPLATES: dict[str, list[dict]] = {
    Category.SPAM: [
        {
            "sender": "deals@promo-blast.io",
            "subject": "🔥 You WON a $1000 Amazon Gift Card! Claim Now!",
            "body": (
                "Congratulations! You have been selected as our lucky winner. "
                "Click below to claim your $1000 Amazon Gift Card before midnight. "
                "Limited time offer! Act now: http://totally-legit-promo.io/claim"
            ),
            "priority": Priority.LOW,
        },
        {
            "sender": "noreply@enlargeyourprofit.biz",
            "subject": "Make $5000/day working from home – No experience needed",
            "body": (
                "Dear Friend,\n\nOur proprietary system generates passive income 24/7. "
                "Join 10,000+ happy members. Zero risk. Start today!\n\n"
                "Reply STOP to unsubscribe."
            ),
            "priority": Priority.LOW,
        },
        {
            "sender": "pharmacy@cheapmeds-online.ru",
            "subject": "Discount Prescriptions – No Rx Required",
            "body": (
                "Get your meds at 90% off. No prescription needed. "
                "Fast shipping worldwide. Order now at http://cheapmeds-online.ru/"
            ),
            "priority": Priority.LOW,
        },
    ],
    Category.MEETING: [
        {
            "sender": "sarah.jones@company.com",
            "subject": "Q3 Planning Meeting – Tomorrow 10 AM",
            "body": (
                "Hi team,\n\nJust a reminder that we have our Q3 planning sync tomorrow "
                "at 10 AM in Conference Room B. Please bring your OKR drafts.\n\n"
                "Agenda:\n1. Q2 retrospective\n2. Q3 goals\n3. Resource allocation\n\n"
                "Best,\nSarah"
            ),
            "priority": Priority.MEDIUM,
        },
        {
            "sender": "david.chen@partner-corp.com",
            "subject": "Partnership Call – Can we align on Thursday?",
            "body": (
                "Hello,\n\nI'd like to schedule a 30-minute call to discuss our joint "
                "go-to-market strategy. Are you available Thursday between 2-5 PM EST?\n\n"
                "Please let me know and I'll send a calendar invite.\n\nThanks,\nDavid"
            ),
            "priority": Priority.MEDIUM,
        },
    ],
    Category.BUG_REPORT: [
        {
            "sender": "dev-alerts@internal.company.com",
            "subject": "[BUG] NullPointerException in checkout service – PROD",
            "body": (
                "Automated alert from Sentry:\n\n"
                "Error: NullPointerException at CheckoutService.java:142\n"
                "Occurrences: 47 in last 5 minutes\n"
                "Affected users: ~230\n\n"
                "Stack trace:\n"
                "  at com.company.checkout.CheckoutService.processPayment(CheckoutService.java:142)\n"
                "  at com.company.checkout.CheckoutController.submit(CheckoutController.java:88)\n\n"
                "Please investigate immediately."
            ),
            "priority": Priority.CRITICAL,
        },
        {
            "sender": "mike.torres@company.com",
            "subject": "Dashboard pagination broken on Firefox",
            "body": (
                "Hi,\n\nI noticed that the analytics dashboard pagination is broken "
                "on Firefox 125. Clicking 'Next' reloads the page instead of loading "
                "the next set of results. Works fine on Chrome.\n\n"
                "Steps to reproduce:\n1. Open dashboard in Firefox\n"
                "2. Scroll to bottom\n3. Click 'Next'\n\nThanks,\nMike"
            ),
            "priority": Priority.MEDIUM,
        },
    ],
    Category.CUSTOMER_COMPLAINT: [
        {
            "sender": "angry.customer@gmail.com",
            "subject": "TERRIBLE SERVICE – Order #84721 still not arrived after 3 weeks",
            "body": (
                "I placed order #84721 three weeks ago and it has STILL not arrived. "
                "I contacted support twice and got no resolution. This is completely "
                "unacceptable. I want a full refund immediately or I'm filing a "
                "chargeback with my credit card company.\n\n"
                "This is my last warning before I post a 1-star review everywhere."
            ),
            "priority": Priority.HIGH,
        },
        {
            "sender": "j.smith@hotmail.com",
            "subject": "Wrong item delivered",
            "body": (
                "Hello,\n\nI received the wrong item in my order. I ordered a blue "
                "XL t-shirt but received a red M t-shirt. Order number: #91234.\n\n"
                "Please advise on how to return and get the correct item.\n\nThanks"
            ),
            "priority": Priority.MEDIUM,
        },
    ],
    Category.HR: [
        {
            "sender": "hr@company.com",
            "subject": "Annual Performance Review – Action Required by Friday",
            "body": (
                "Dear Employee,\n\nThis is a reminder that your self-evaluation for "
                "the annual performance review is due by end of day Friday. Please "
                "log into the HR portal and complete your assessment.\n\n"
                "If you have any questions, contact hr@company.com.\n\nHR Team"
            ),
            "priority": Priority.MEDIUM,
        },
        {
            "sender": "recruiting@company.com",
            "subject": "Interview Panel Request – Software Engineer Candidate",
            "body": (
                "Hi,\n\nWe have a Software Engineer candidate interviewing next Tuesday. "
                "Would you be available for a 45-minute technical panel between 2-4 PM? "
                "Please confirm your availability.\n\nRecruitment Team"
            ),
            "priority": Priority.MEDIUM,
        },
    ],
    Category.PRODUCTION_ISSUE: [
        {
            "sender": "oncall-alerts@pagerduty.company.com",
            "subject": "[P0] Database cluster failover – 100% error rate on API",
            "body": (
                "CRITICAL ALERT – PagerDuty Incident #INC-8821\n\n"
                "Service: Primary Database Cluster\n"
                "Status: FAILOVER IN PROGRESS\n"
                "Impact: 100% error rate on all API endpoints\n"
                "Duration: 4 minutes and counting\n\n"
                "Runbook: https://wiki.company.com/runbooks/db-failover\n"
                "Acknowledge this alert immediately."
            ),
            "priority": Priority.CRITICAL,
        },
        {
            "sender": "monitoring@company.com",
            "subject": "[WARNING] Memory usage at 92% on prod-server-07",
            "body": (
                "Alert: prod-server-07 memory utilization has reached 92%.\n"
                "Threshold: 90%\nCurrent: 92%\n\n"
                "Top processes by memory:\n"
                "  java  PID 1234  45%\n"
                "  redis PID 5678  23%\n\n"
                "Please investigate to prevent an OOM event."
            ),
            "priority": Priority.HIGH,
        },
    ],
    Category.MARKETING: [
        {
            "sender": "newsletter@techblog.io",
            "subject": "This week in tech: AI, Cloud, and DevOps roundup",
            "body": (
                "Hi there,\n\nHere's your weekly digest:\n\n"
                "• OpenAI releases GPT-5 preview\n"
                "• AWS announces 30% price reduction on EC2\n"
                "• Kubernetes 1.30 released\n\n"
                "Click to read more on our blog.\n\nUnsubscribe | Preferences"
            ),
            "priority": Priority.LOW,
        },
    ],
    Category.GENERAL: [
        {
            "sender": "alice@company.com",
            "subject": "Office snacks restock – any requests?",
            "body": (
                "Hey team,\n\nWe're restocking the kitchen this week. "
                "Drop your snack requests in the #snacks Slack channel "
                "by Wednesday noon.\n\nAlice 🍕"
            ),
            "priority": Priority.LOW,
        },
    ],
}


def generate_email(
    category: Category,
    rng: random.Random,
    thread_id: str | None = None,
    is_reply: bool = False,
) -> EmailMessage:
    """Return a deterministic EmailMessage for the given category."""
    templates = _TEMPLATES[category]
    template = rng.choice(templates)
    msg_id = str(uuid.UUID(int=rng.getrandbits(128)))
    ts = datetime.now(timezone.utc) - timedelta(minutes=rng.randint(0, 120))
    return EmailMessage(
        message_id=msg_id,
        sender=template["sender"],
        subject=("Re: " + template["subject"]) if is_reply else template["subject"],
        body=template["body"],
        timestamp=ts.isoformat(),
        is_reply=is_reply,
    )


def generate_thread(
    categories: List[Category],
    rng: random.Random,
) -> tuple[str, EmailMessage, List[EmailMessage], Priority]:
    """
    Generate a multi-email thread.

    Returns (thread_id, current_email, history, priority).
    The last category in *categories* is the current email; earlier ones form the history.
    """
    thread_id = str(uuid.UUID(int=rng.getrandbits(128)))
    messages: List[EmailMessage] = []
    priority = Priority.LOW

    for i, cat in enumerate(categories):
        is_reply = i > 0
        msg = generate_email(cat, rng, thread_id=thread_id, is_reply=is_reply)
        # Take the highest priority in the thread
        template_priority = rng.choice(_TEMPLATES[cat])["priority"]
        if list(Priority).index(template_priority) > list(Priority).index(priority):
            priority = template_priority
        messages.append(msg)

    current = messages[-1]
    history = messages[:-1]
    return thread_id, current, history, priority
