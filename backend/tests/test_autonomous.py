"""Fake SDK drives the production StateGraph and database tools; zero Live calls."""

from copy import deepcopy
import json
from types import SimpleNamespace

import pytest
from langchain_core.messages import AIMessage, ToolMessage
from sqlalchemy import func, select

from app.autonomous import AutonomousExplorer, ExploreGoal, MockDecision
from app.models import Quest, Star, UserPreference


def call(name, args, id="sdk-call-1", usage=None):
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": id}], usage_metadata=usage)


class FakeSDK:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.contexts = []

    def invoke(self, messages):
        self.contexts.append(deepcopy(messages))
        reply = next(self.replies)
        if isinstance(reply, Exception):
            raise reply
        return reply


def run_graph(db, replies, **goal):
    run = SimpleNamespace(events=[])
    sdk = FakeSDK(replies)
    explorer = AutonomousExplorer(db, run, sdk, mode="fake")
    result = explorer.execute(ExploreGoal(text="海洋或随便找点灵感", **goal))
    return result, run, sdk


@pytest.mark.parametrize("first,args", [("browse_stars", {"limit": 3}), ("search_stars", {"query": "海洋"})])
def test_distinct_decision_paths_and_observation(db, star, first, args, tmp_path):
    sid = star["id"]
    db.get(Star, sid).estimated_minutes = 10
    db.commit()
    result, run, sdk = run_graph(
        db,
        [
            call(first, args),
            call("get_star_details", {"star_id": sid}, "sdk-call-2"),
            call("submit_exploration_result", {"direction": "重拾海洋兴趣", "star_ids": [sid]}, "sdk-call-3"),
        ],
    )
    assert result["stop_reason"] == "completed"
    assert result["model_requests"] == 3 and result["tool_executions"] == 2
    assert [e["name"] for e in run.events if e["kind"] == "tool"] == [first, "get_star_details"]
    observed = [m for m in sdk.contexts[1] if isinstance(m, ToolMessage)]
    assert len(observed) == 1 and observed[0].tool_call_id == "sdk-call-1"
    assert json.loads(observed[0].content)[0]["star_id"] == sid
    assert any(isinstance(m, ToolMessage) and m.tool_call_id == "sdk-call-2" for m in sdk.contexts[2])
    assert db.scalar(select(func.count()).select_from(Quest)) == 0
    (tmp_path / f"{first}-trace.json").write_text(
        json.dumps({"state": result, "events": run.events}, ensure_ascii=False), encoding="utf8"
    )


@pytest.mark.parametrize(
    "reply,reason",
    [
        (call("persist_approved_quest", {}), "unknown_tool"),
        (call("network", {}), "unknown_tool"),
        (call("browse_stars", {"limit": 99}), "invalid_arguments"),
        (call("search_stars", {"query": "海洋", "sql": "x"}), "invalid_arguments"),
        (AIMessage(content="pretend final"), "invalid_tool_call"),
        (call("browse_stars", {}, ""), "missing_tool_call_id"),
        (RuntimeError("secret-canary"), "model_failure"),
        (TimeoutError("secret-canary"), "model_timeout"),
        (
            AIMessage(
                content="",
                tool_calls=[
                    {"name": "browse_stars", "args": {}, "id": "a"},
                    {"name": "browse_stars", "args": {}, "id": "b"},
                ],
            ),
            "invalid_tool_call",
        ),
        (
            AIMessage(
                content="",
                invalid_tool_calls=[{"name": "browse_stars", "args": "{", "id": "bad", "error": "invalid"}],
            ),
            "invalid_tool_call",
        ),
        (call("finish_exploration", {"direction": "fake", "star_ids": ["absent"]}), "invalid_evidence"),
        (call("get_star_details", {"star_id": "unseen"}), "tool_error"),
    ],
)
def test_fail_closed(db, reply, reason):
    result, run, _ = run_graph(db, [reply])
    assert result["stop_reason"] == reason and result["final"] is None
    assert "secret-canary" not in json.dumps(run.state)
    assert db.scalar(select(func.count()).select_from(Quest)) == 0


def test_empty_and_no_results(db, star):
    result, _, sdk = run_graph(
        db,
        [
            call("search_stars", {"query": "zzzzzz"}),
            call("ask_clarification", {"question": "换个方向好吗？"}, "sdk-call-2"),
        ],
    )
    assert json.loads(sdk.contexts[1][-1].content) == []
    assert result["stop_reason"] == "clarification_required"
    db.delete(db.get(Star, star["id"]))
    db.commit()
    run = SimpleNamespace(events=[])
    assert (
        AutonomousExplorer(db, run, MockDecision()).execute(ExploreGoal(text="灵感"))["stop_reason"]
        == "clarification_required"
    )


def test_repetition_and_budget(db, star):
    result, _, _ = run_graph(db, [call("browse_stars", {}), call("browse_stars", {}, "new-id")])
    assert result["stop_reason"] == "repeated_call" and result["tool_executions"] == 1
    result, _, sdk = run_graph(db, [call("browse_stars", {"limit": n}, str(n)) for n in [1, 2, 3]])
    assert result["stop_reason"] == "tool_not_available_in_stage"
    assert result["tool_executions"] == 2 and len(sdk.contexts) == 3


def test_constraint_filter_unknown_archived_and_actual_usage(db, star):
    s = db.get(Star, star["id"])
    s.estimated_minutes, s.estimated_budget = 5, 0
    db.commit()
    usage = {"input_tokens": 10, "output_tokens": 2, "total_tokens": 12}
    result, _, _ = run_graph(
        db,
        [
            call("browse_stars", {}, usage=usage),
            call("finish_exploration", {"direction": "海洋", "star_ids": [s.id]}, "two", usage),
        ],
        available_minutes=10,
        budget=0,
    )
    assert result["usage"]["total_tokens"] == 24
    for field, value in [("estimated_budget", None), ("estimated_budget", 1), ("status", "archived")]:
        setattr(s, field, value)
        db.commit()
        result, _, sdk = run_graph(
            db,
            [call("browse_stars", {}), call("ask_clarification", {"question": "调整约束？"}, "two")],
            available_minutes=10,
            budget=0,
        )
        assert json.loads(sdk.contexts[1][-1].content) == []


def test_api_persistence_idempotency_and_approval(client, star, db):
    db.get(Star, star["id"]).estimated_minutes = 10
    db.commit()
    payload = {"text": "找点灵感"}
    headers = {"Idempotency-Key": "autonomous-test"}
    first = client.post("/api/agent/autonomous", json=payload, headers=headers)
    assert first.status_code == 201
    run = first.json()
    assert run["mode"] == "mock" and run["state"]["autonomous"]["model_requests"] == 3
    assert (
        client.post("/api/agent/autonomous", json=payload, headers=headers).json()["run_id"] == run["run_id"]
    )
    assert (
        client.post(f"/api/agent/runs/{run['run_id']}/decision", json={"approved": True}).status_code == 409
    )
    assert client.post("/api/agent/autonomous", json={"text": "x", "budget": -1}).status_code == 422


def test_explicit_preference_constraints_do_not_get_guessed(db, star):
    s = db.get(Star, star["id"])
    s.estimated_minutes, s.estimated_budget, s.energy_level = 5, 0, "high"
    db.add(UserPreference(id=1, explicit={"energy_level": "low"}, candidates=[]))
    db.commit()
    for explicit in ({"energy_level": "low"}, {"constraints": ["不外出"]}, {"min_minutes": 10}):
        db.get(UserPreference, 1).explicit = explicit
        db.commit()
        result, _, sdk = run_graph(
            db, [call("browse_stars", {}), call("ask_clarification", {"question": "调整偏好吗？"}, "two")]
        )
        assert json.loads(sdk.contexts[1][-1].content) == []
        assert result["final"] is None


def test_live_client_is_never_constructed_without_new_authorization(monkeypatch):
    from app import autonomous

    monkeypatch.setattr(autonomous, "ChatOpenAI", lambda **kw: pytest.fail("Live client constructed"))
    with pytest.raises(ValueError, match="autonomous_live_not_authorized"):
        autonomous.decision_client(SimpleNamespace(effective_mock=False))


def test_executor_budget_guard_without_prompt(db):
    run = SimpleNamespace(events=[])
    explorer = AutonomousExplorer(db, run, MockDecision())
    explorer.pending = {"name": "browse_stars", "args": {}}
    assert explorer.execute_tool({"tool_executions": 3})["stop_reason"] == "tool_execution_limit"
