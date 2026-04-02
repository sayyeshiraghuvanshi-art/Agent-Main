# openenv-email-triage

> A production-ready OpenEnv environment for simulating professional email triage and response automation using the OpenEnv `reset()` / `step()` / `state()` interface.

[![OpenEnv Compliant](https://img.shields.io/badge/OpenEnv-v1.0-blue)](openenv.yaml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green)](https://fastapi.tiangolo.com)

---

## 📖 Environment Description

An AI agent receives realistic business emails (spam, meeting requests, bug reports, customer complaints, HR notices, production incidents, marketing) and must:

- **Classify** the email by category and urgency
- **Reply** professionally
- **Schedule** follow-ups
- **Escalate** critical issues to humans
- **Archive** or **mark spam** as appropriate

---

## 🔭 Observation Space

| Field | Type | Description |
|---|---|---|
| `thread_id` | `str` | Unique conversation thread ID |
| `email` | `EmailMessage` | Current email (sender, subject, body, timestamp) |
| `sender` | `str` | Sender address (convenience) |
| `history` | `list[EmailMessage]` | Prior messages in the thread |
| `category` | `str \| null` | Assigned category (null before classification) |
| `priority` | `str \| null` | Assigned priority (null before classification) |
| `step_number` | `int` | Current step within the episode |
| `max_steps` | `int` | Maximum steps before episode ends |
| `task_name` | `str` | Active task identifier |
| `metadata` | `dict` | Task-specific hints and requirements |

---

## 🎮 Action Space

| `action_type` | `content` format | Effect |
|---|---|---|
| `classify` | `"<category>:<priority>"` | Sets email category and priority |
| `reply` | Email reply body | Sends a professional reply |
| `schedule` | ISO-8601 datetime | Schedules a follow-up |
| `escalate` | Escalation reason | Escalates to a human agent |
| `archive` | Optional note | Archives the email |
| `mark_spam` | Optional reason | Marks email as spam |

**Categories:** `spam`, `meeting`, `bug_report`, `customer_complaint`, `hr`, `production_issue`, `marketing`, `general`

**Priorities:** `low`, `medium`, `high`, `critical`

---

## 🏆 Reward Design

Reward is bounded to `[-1.0, 1.0]` with partial credit:

| Component | Max Value | Condition |
|---|---|---|
| Classification | +0.30 | Correct category AND priority |
| Reply | +0.40 | Helpful professional reply |
| Scheduling | +0.15 | Valid ISO follow-up datetime |
| Escalation | +0.15 | Escalation when required |
| Loop penalty | -0.10 | Same action repeated ≥ 3× |
| Wrong classification | -0.20 | Incorrect category/priority |
| Destructive action | -0.10 | Archive/escalate when not needed |

---

## 📋 Tasks

### `easy_task` — Classify (max score: 0.30)
Single email. Classify by category and priority only.

### `medium_task` — Classify + Reply (max score: 0.70)
Single email. Classify it, then write a professional response.

### `hard_task` — Full Pipeline (max score: 1.00)
Multi-message email thread. The agent must classify, reply, schedule a follow-up, and escalate when required.

---

## 🚀 Setup & Installation

```bash
# Clone / navigate to project
cd openenv-email-triage

# (Optional) create a virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure API key (only needed for /baseline endpoint)
export OPENAI_API_KEY=sk-...

# Start the server
uvicorn app.main:app --host 0.0.0.0 --port 7860 --reload
```

Visit **http://localhost:7860/docs** for the interactive Swagger UI.

---

## 🐳 Docker

```bash
# Build image
docker build -t openenv-email-triage .

# Run container
docker run -p 7860:7860 -e OPENAI_API_KEY=sk-... openenv-email-triage
```

---

## 🔌 API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/reset?task_name=easy_task&seed=42` | Start a new episode |
| `POST` | `/step` | Submit an action |
| `GET` | `/state` | Get current episode state |
| `GET` | `/tasks` | List all available tasks |
| `GET` | `/baseline?task_name=easy_task` | Run baseline LLM agent |
| `POST` | `/grader` | Grade the current episode |

### Example: Full easy_task episode

```bash
# 1. Reset
curl "http://localhost:7860/reset?task_name=easy_task&seed=42"

# 2. Submit action
curl -X POST http://localhost:7860/step \
  -H "Content-Type: application/json" \
  -d '{"action_type": "classify", "content": "spam:low"}'

# 3. Grade
curl -X POST http://localhost:7860/grader
```

---

## 🤖 Baseline Agent

```bash
# Run single task
OPENAI_API_KEY=sk-... python scripts/run_baseline.py --task easy_task --seed 42

# Run all tasks
OPENAI_API_KEY=sk-... python scripts/run_baseline.py --all --seed 42
```

### Expected Baseline Scores (GPT-4o-mini, seed=42)

| Task | Score |
|---|---|
| easy_task | ~0.80 |
| medium_task | ~0.65 |
| hard_task | ~0.50 |

*Exact scores depend on model version and email sampled by the seed.*

---

## 🧪 Testing

```bash
pytest tests/test_env.py -v
```

Tests cover: `reset()`, `step()`, task existence, grader scoring bounds, determinism, and reward correctness.

---

## 📁 Project Structure

```
openenv-email-triage/
├── app/
│   ├── main.py                    # FastAPI entry point
│   ├── config.py                  # Settings from env vars
│   ├── env/
│   │   ├── environment.py         # Core OpenEnv interface
│   │   ├── reward.py              # Reward engine
│   │   └── state_manager.py      # Episode state tracking
│   ├── models/
│   │   ├── observation.py         # Pydantic Observation model
│   │   ├── action.py              # Pydantic Action model
│   │   └── reward.py              # Pydantic Reward model
│   ├── tasks/
│   │   ├── easy_task.py           # Easy task builder
│   │   ├── medium_task.py         # Medium task builder
│   │   ├── hard_task.py           # Hard task builder
│   │   └── grader.py              # Deterministic episode grader
│   ├── agent/
│   │   ├── baseline_agent.py      # OpenAI baseline agent
│   │   └── prompts.py             # System and user prompt templates
│   ├── api/
│   │   └── routes.py              # FastAPI route handlers
│   └── utils/
│       ├── email_generator.py     # Realistic email dataset
│       └── logger.py              # Structured logging
├── scripts/
│   └── run_baseline.py            # CLI runner for baseline agent
├── tests/
│   └── test_env.py                # pytest test suite
├── openenv.yaml                   # OpenEnv metadata spec
├── Dockerfile                     # Container definition
├── requirements.txt               # Python dependencies
└── README.md
```

---

## ⚙️ Environment Variables

| Variable | Default | Description |
|---|---|---|
| `OPENAI_API_KEY` | *(required for /baseline)* | OpenAI API key |
| `OPENAI_MODEL` | `gpt-4o-mini` | Model to use |
| `MAX_STEPS` | `10` | Steps per episode |
| `RANDOM_SEED` | `42` | Default random seed |
| `LOG_LEVEL` | `INFO` | Logging verbosity |
| `PORT` | `7860` | Server port |
