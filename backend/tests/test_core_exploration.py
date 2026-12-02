"""Core exploration regressions: isolated DB, no network/model calls."""

import json
from types import SimpleNamespace
import pytest
from app.autonomous import AutonomousExplorer, ExploreGoal
from app.live_budget import DevelopmentBudget
from app.live_demo import BudgetExhausted
from app.models import Star
from test_autonomous import FakeSDK, call


def test_selected_context_is_not_a_tool_observation(db, star):
    sdk = FakeSDK([call("finish_exploration", {"direction": "先了解发光用途", "star_ids": [star["id"]]})])
    run = SimpleNamespace(events=[], state={})
    result = AutonomousExplorer(db, run, sdk).execute(
        ExploreGoal(text="从这颗星星探索", selected_star_id=star["id"], exploration_mode="star")
    )
    assert result["stop_reason"] == "completed"
    assert result["evidence"] == [] and result["tool_executions"] == 0
    assert result["selected_context"][0]["star_id"] == star["id"]
    context = json.loads(sdk.contexts[0][1].content)
    assert context["selected_context"][0]["title"] == star["title"]
    assert not any(e["kind"] == "tool" for e in run.events)


@pytest.mark.parametrize("mode", ["star", "free", "inspiration"])
def test_mode_and_star_contract(client, star, mode):
    request = dict(
        request_type="explore", text="海洋", exploration_mode=mode, exploration_direction="knowledge"
    )
    if mode == "star":
        request["selected_star_id"] = star["id"]
    response = client.post("/api/agent/runs", json=request)
    assert response.status_code == 201, response.text
    assert response.json()["state"]["request"]["exploration_mode"] == mode
    if mode == "star":
        assert response.json()["state"]["related_stars"][0]["star_id"] == star["id"]
    if mode == "free":
        assert response.json()["state"]["related_stars"] == []


@pytest.mark.parametrize("endpoint", ["/api/agent/runs", "/api/agent/autonomous"])
def test_reject_missing_archived_or_conflicting_selection(client, db, star, endpoint):
    base = dict(text="海洋", exploration_mode="star")
    if endpoint.endswith("runs"):
        base["request_type"] = "explore"
    for sid in [None, "missing", star["id"]]:
        db.get(Star, star["id"]).status = "archived"
        db.commit()
        payload = {**base, **({"selected_star_id": sid} if sid else {})}
        assert client.post(endpoint, json=payload).status_code in {404, 422}
    base.update(exploration_mode="free", selected_star_id=star["id"])
    assert client.post(endpoint, json=base).status_code == 422


def test_token_limit_stops_new_reservation_after_actual_usage(tmp_path):
    ledger = DevelopmentBudget(tmp_path / "budget.db", request_limit=12, token_limit=50000)
    attempt = ledger.reserve("a")
    ledger.finish(attempt, dict(input_tokens=49000, output_tokens=1001, total_tokens=50001), "succeeded")
    with pytest.raises(BudgetExhausted):
        ledger.reserve("b")
    assert ledger.snapshot()["remaining"] == 0
    assert ledger.snapshot()["requests"] == 1


def test_selected_details_do_not_apply_activity_cost_to_reading(db, star):
    sdk = FakeSDK(
        [
            call("get_star_details", {"star_id": star["id"]}),
            call("finish_exploration", {"direction": "了解这颗星星", "star_ids": [star["id"]]}, "2"),
        ]
    )
    run = SimpleNamespace(events=[], state={})
    result = AutonomousExplorer(db, run, sdk).execute(
        ExploreGoal(
            text="了解",
            selected_star_id=star["id"],
            exploration_mode="star",
            available_minutes=15,
            energy_level="low",
            budget=0,
        )
    )
    assert result["stop_reason"] == "completed"
    assert result["evidence"][0]["star_id"] == star["id"]


def test_continuation_inherits_star_and_preserves_parent(db, star):
    from copy import deepcopy
    from app.main import begin_run, resolve_continuation
    from app.schemas import AgentRequest

    request = AgentRequest(
        request_type="explore",
        text="海洋",
        selected_star_id=star["id"],
        exploration_mode="star",
        exploration_direction="knowledge",
        learning_source={"text": "公开的原始用户材料，供本次知识探索使用。"},
    )
    parent, _ = begin_run(db, "explore", request.model_dump(), None)
    parent.status = "succeeded"
    parent.state = {"request": request.model_dump(), "learning_card": {"takeaway": "旧回答"}}
    db.commit()
    snapshot = deepcopy(parent.state)
    child = AgentRequest(
        request_type="explore",
        text="继续了解",
        parent_run_id=parent.run_id,
        exploration_direction="knowledge",
    )
    resolved = resolve_continuation(db, child)
    assert resolved.selected_star_id == star["id"] and resolved.exploration_mode == "star"
    assert resolved.learning_source == request.learning_source
    assert parent.state == snapshot
    from fastapi import HTTPException

    with pytest.raises(HTTPException):
        resolve_continuation(db, child.model_copy(update={"selected_star_id": "different"}))
