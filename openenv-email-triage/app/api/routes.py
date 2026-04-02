"""
FastAPI route definitions for the OpenEnv email triage API.

Endpoints:
  GET  /reset          – reset the environment
  POST /step           – submit an action
  GET  /state          – retrieve current episode state
  GET  /tasks          – list available tasks
  GET  /baseline       – run baseline local AI agent (no API key required)
  POST /grader         – grade the current episode
  GET  /ai/health      – check local AI API status
"""
from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.env.environment import EmailTriageEnvironment
from app.models.action import Action
from app.tasks.grader import grade_episode
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

# Global singleton environment (one episode at a time per server instance)
_env = EmailTriageEnvironment()


# ---------------------------------------------------------------------------
# Request / Response schemas
# ---------------------------------------------------------------------------

class ResetResponse(BaseModel):
    observation: dict
    task_name: str
    message: str


class StepRequest(BaseModel):
    action_type: str
    content: str = ""
    metadata: dict = {}


class StepResponse(BaseModel):
    observation: dict
    reward: dict
    done: bool
    info: dict


class GraderResponse(BaseModel):
    score: float
    max_score: float
    details: dict


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/reset", response_model=ResetResponse, tags=["Environment"])
async def reset(
    task_name: str = Query(default="easy_task", description="Task: easy_task | medium_task | hard_task"),
    seed: Optional[int] = Query(default=None, description="Random seed for reproducibility"),
) -> ResetResponse:
    """Reset the environment and start a new episode."""
    try:
        obs = _env.reset(task_name=task_name, seed=seed)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return ResetResponse(
        observation=obs.model_dump(),
        task_name=task_name,
        message=f"Episode started for task '{task_name}'",
    )


@router.post("/step", response_model=StepResponse, tags=["Environment"])
async def step(body: StepRequest) -> StepResponse:
    """Submit an action to the environment."""
    try:
        action = Action(
            action_type=body.action_type,
            content=body.content,
            metadata=body.metadata,
        )
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    try:
        obs, reward, done, info = _env.step(action)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return StepResponse(
        observation=obs.model_dump(),
        reward=reward.model_dump(),
        done=done,
        info=info,
    )


@router.get("/state", tags=["Environment"])
async def state() -> Dict[str, Any]:
    """Return the current episode state."""
    return _env.state()


@router.get("/tasks", tags=["Tasks"])
async def list_tasks() -> Dict[str, Any]:
    """Return metadata for all available tasks."""
    return {
        "tasks": [
            {
                "name": "easy_task",
                "description": "Classify a single email (spam vs important).",
                "max_score": 0.30,
                "required_actions": ["classify"],
            },
            {
                "name": "medium_task",
                "description": "Classify the email and write a professional reply.",
                "max_score": 0.70,
                "required_actions": ["classify", "reply"],
            },
            {
                "name": "hard_task",
                "description": (
                    "Process a multi-message thread: classify → reply → schedule → escalate."
                ),
                "max_score": 1.00,
                "required_actions": ["classify", "reply", "schedule", "escalate"],
            },
        ]
    }


@router.get("/baseline", tags=["Agent"])
async def run_baseline(
    task_name: str = Query(default="easy_task"),
    seed: Optional[int] = Query(default=None),
) -> Dict[str, Any]:
    """
    Run the local AI agent for one episode.

    No API key required — powered by the local AI server on port 8001.
    Make sure the local AI server is running:
      python -m local_api.server
    """
    try:
        from app.agent.baseline_agent import BaselineAgent
        agent = BaselineAgent()
        fresh_env = EmailTriageEnvironment()
        result = agent.run_episode(fresh_env, task_name=task_name, seed=seed)
        return result
    except RuntimeError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/ai/health", tags=["Agent"])
async def ai_health() -> Dict[str, Any]:
    """Check if the local AI API server is running."""
    import requests as req
    try:
        resp = req.get("http://localhost:8001/health", timeout=3)
        return resp.json()
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Local AI API not reachable: {exc}. Run: python -m local_api.server",
        )


@router.post("/grader", response_model=GraderResponse, tags=["Tasks"])
async def grade() -> GraderResponse:
    """Grade the current episode state."""
    if _env._state is None:
        raise HTTPException(status_code=400, detail="No active episode. Call /reset first.")
    result = grade_episode(_env._state)
    return GraderResponse(
        score=result.score,
        max_score=result.max_score,
        details=result.details,
    )
