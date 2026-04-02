"""
Test suite for openenv-email-triage environment.

Run with: pytest tests/test_env.py -v
"""
from __future__ import annotations

import pytest

from app.env.environment import EmailTriageEnvironment
from app.models.action import Action, ActionType
from app.models.observation import Category, Observation, Priority
from app.models.reward import Reward
from app.tasks.grader import grade_episode


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def env() -> EmailTriageEnvironment:
    """Return a fresh environment instance."""
    return EmailTriageEnvironment()


# ---------------------------------------------------------------------------
# reset() tests
# ---------------------------------------------------------------------------

class TestReset:
    def test_reset_returns_observation(self, env):
        obs = env.reset("easy_task", seed=42)
        assert isinstance(obs, Observation)

    def test_reset_fields_populated(self, env):
        obs = env.reset("easy_task", seed=42)
        assert obs.thread_id
        assert obs.email.sender
        assert obs.email.subject
        assert obs.email.body
        assert obs.step_number == 0

    def test_reset_medium_task(self, env):
        obs = env.reset("medium_task", seed=1)
        assert obs.task_name == "medium_task"

    def test_reset_hard_task(self, env):
        obs = env.reset("hard_task", seed=7)
        assert obs.task_name == "hard_task"

    def test_reset_invalid_task_raises(self, env):
        with pytest.raises(ValueError):
            env.reset("nonexistent_task")

    def test_reset_is_deterministic(self, env):
        obs1 = env.reset("easy_task", seed=99)
        obs2 = env.reset("easy_task", seed=99)
        assert obs1.thread_id == obs2.thread_id
        assert obs1.email.subject == obs2.email.subject

    def test_reset_different_seeds_differ(self, env):
        obs1 = env.reset("easy_task", seed=1)
        obs2 = env.reset("easy_task", seed=2)
        # There's a tiny chance they match, but extremely unlikely with full email sets
        # We check either subject or thread differs
        assert obs1.thread_id != obs2.thread_id or obs1.email.subject != obs2.email.subject


# ---------------------------------------------------------------------------
# step() tests
# ---------------------------------------------------------------------------

class TestStep:
    def test_step_returns_four_elements(self, env):
        env.reset("easy_task", seed=42)
        obs, reward, done, info = env.step(
            Action(action_type=ActionType.CLASSIFY, content="general:low")
        )
        assert isinstance(obs, Observation)
        assert isinstance(reward, Reward)
        assert isinstance(done, bool)
        assert isinstance(info, dict)

    def test_step_increments_step_number(self, env):
        env.reset("easy_task", seed=42)
        obs, _, _, _ = env.step(Action(action_type=ActionType.CLASSIFY, content="general:low"))
        assert obs.step_number == 1

    def test_step_without_reset_raises(self, env):
        with pytest.raises(RuntimeError):
            env.step(Action(action_type=ActionType.CLASSIFY, content="general:low"))

    def test_mark_spam_ends_episode(self, env):
        env.reset("easy_task", seed=42)
        _, _, done, _ = env.step(Action(action_type=ActionType.MARK_SPAM))
        assert done is True

    def test_archive_ends_episode(self, env):
        env.reset("easy_task", seed=42)
        _, _, done, _ = env.step(Action(action_type=ActionType.ARCHIVE))
        assert done is True

    def test_reward_total_in_bounds(self, env):
        env.reset("easy_task", seed=42)
        _, reward, _, _ = env.step(
            Action(action_type=ActionType.CLASSIFY, content="spam:low")
        )
        assert -1.0 <= reward.total <= 1.0

    def test_correct_classification_positive_reward(self, env):
        """
        Seed 42 on easy_task should produce a spam email based on template.
        We verify that a perfectly correct classify gives positive reward.
        """
        obs = env.reset("easy_task", seed=42)
        # Build the correct content from internal state
        expected_cat = env._state.expected_category.value
        expected_pri = env._state.expected_priority.value
        _, reward, _, _ = env.step(
            Action(
                action_type=ActionType.CLASSIFY,
                content=f"{expected_cat}:{expected_pri}",
            )
        )
        assert reward.total > 0

    def test_wrong_classification_negative_reward(self, env):
        obs = env.reset("easy_task", seed=42)
        # Deliberately pick a wrong category
        wrong_cat = "spam" if env._state.expected_category.value != "spam" else "meeting"
        _, reward, _, _ = env.step(
            Action(action_type=ActionType.CLASSIFY, content=f"{wrong_cat}:low")
        )
        assert reward.total <= 0


# ---------------------------------------------------------------------------
# Tasks existence tests
# ---------------------------------------------------------------------------

class TestTasksExist:
    @pytest.mark.parametrize("task_name", ["easy_task", "medium_task", "hard_task"])
    def test_task_resets_successfully(self, env, task_name):
        obs = env.reset(task_name, seed=1)
        assert obs.task_name == task_name


# ---------------------------------------------------------------------------
# Grader tests
# ---------------------------------------------------------------------------

class TestGrader:
    def test_grader_returns_score_in_range(self, env):
        env.reset("easy_task", seed=42)
        env.step(Action(action_type=ActionType.CLASSIFY, content="spam:low"))
        result = grade_episode(env._state)
        assert 0.0 <= result.score <= 1.0

    def test_perfect_easy_task_score(self, env):
        env.reset("easy_task", seed=42)
        cat = env._state.expected_category.value
        pri = env._state.expected_priority.value
        env.step(Action(action_type=ActionType.CLASSIFY, content=f"{cat}:{pri}"))
        result = grade_episode(env._state)
        assert result.score == pytest.approx(1.0)

    def test_grader_details_keys(self, env):
        env.reset("easy_task", seed=99)
        env.step(Action(action_type=ActionType.CLASSIFY, content="general:low"))
        result = grade_episode(env._state)
        for key in ("classification_score", "reply_score", "normalised_score"):
            assert key in result.details

    def test_hard_task_partial_scoring(self, env):
        env.reset("hard_task", seed=5)
        cat = env._state.expected_category.value
        pri = env._state.expected_priority.value
        # Only classify (partial credit)
        env.step(Action(action_type=ActionType.CLASSIFY, content=f"{cat}:{pri}"))
        result = grade_episode(env._state)
        # Hard task requires more than just classification, so score < 1.0
        assert result.score < 1.0
        assert result.score > 0.0

    def test_state_method_returns_dict(self, env):
        env.reset("medium_task", seed=3)
        s = env.state()
        assert isinstance(s, dict)
        assert "observation" in s
        assert "cumulative_reward" in s
        assert "done" in s
