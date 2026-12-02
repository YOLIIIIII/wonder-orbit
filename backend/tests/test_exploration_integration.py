import json
from types import SimpleNamespace
from langchain_core.messages import AIMessage
from app import main, autonomous
from app.models import AgentRun
from app.exploration_history import star_history
from app.tool_diagnostics import protocol_diagnostics
from app.autonomous import phase_contracts
from test_agentic_product import product  # noqa: F401,F811
from test_autonomous import call


def test_knowledge_contract_is_small_and_forced():
    contract = phase_contracts(True, ["finish_knowledge"])["exploration"]
    assert contract["tool_choice"] == "finish_knowledge"
    schema = contract["tools"][0]["function"]["parameters"]
    assert set(schema["properties"]) == {"star_ids", "knowledge", "insufficient_reason"}


def test_compact_activity_schema_preserves_required_title_field():
    contract = phase_contracts(True, ["finish_activity"])["exploration"]
    schema = contract["tools"][0]["function"]["parameters"]
    proposal = schema["$defs"]["Proposal"]
    assert "title" in proposal["properties"]
    assert set(proposal["required"]) <= set(proposal["properties"])


def test_invalid_json_diagnostics_do_not_store_content():
    message = AIMessage(
        content="",
        invalid_tool_calls=[
            dict(
                name="choose_next_action",
                args='{"secret":"private',
                id="1",
                error="secret",
                type="invalid_tool_call",
            )
        ],
        response_metadata={"finish_reason": "length"},
    )
    result = protocol_diagnostics(message, "choose_next_action")
    assert result["truncated"]
    assert result["calls"][0]["parse_status"] == "invalid_json"
    assert "private" not in json.dumps(result)


def test_history_uses_real_link_and_caps_ai_text(db, star):
    for i, sid in enumerate([star["id"], "other"]):
        db.add(
            AgentRun(
                run_id=str(i),
                request_key=str(i),
                request_hash="x",
                request_type="explore",
                mode="mock",
                model_name="fake",
                state={
                    "request": {"selected_star_id": sid, "text": "question"},
                    "learning_card": {"takeaway": "a" * 1000},
                },
            )
        )
    db.commit()
    result = star_history(db, star["id"])
    assert len(result) == 1 and result[0]["kind"] == "ai_discussion"
    assert len(result[0]["summary"]) == 400


def test_activity_has_confirmed_approval_and_history(client, star, product, monkeypatch):  # noqa: F811
    activity = dict(
        title="听身边的节奏",
        description="留意环境声音中的疏密。",
        estimated_minutes=5,
        estimated_budget=0,
        energy_level="low",
        steps=["静听周围一分钟", "轻轻拍出其中一种节奏"],
        based_on_star_ids=[star["id"]],
        rationale="一次自愿的节奏体验",
        uncertainties=["选择安全安静的位置"],
    )

    class SDK:
        def invoke(self, messages):
            assert "related_history" in messages[1].content
            control = autonomous.request_control(messages)
            assert "get_star_details" not in control["allowed_tools"]
            return call("finish_activity", {"activity": activity})

    monkeypatch.setattr(main, "decision_client", lambda _: SDK())
    run = client.post(
        "/api/agent/runs",
        json={
            "request_type": "explore",
            "text": "选个小尝试",
            "exploration_mode": "star",
            "selected_star_id": star["id"],
            "budget": 0,
        },
    ).json()
    assert run["status"] == "awaiting_decision", json.dumps(run, ensure_ascii=False)
    assert client.get("/api/quests").json() == []
    approval = client.post(f"/api/agent/runs/{run['run_id']}/decision", json={"approved": True, "index": 0})
    assert approval.status_code == 200, approval.text
    quest_id = approval.json()["quest_id"]
    assert (
        client.post(
            f"/api/quests/{quest_id}/reflections",
            json={"outcome": "completed", "user_feedback": "喜欢静听声音"},
        ).status_code
        == 201
    )
    history = client.get(f"/api/stars/{star['id']}/history").json()
    assert any(item.get("feedback") == "喜欢静听声音" for item in history)


def test_knowledge_cannot_escape_through_interest_result(client, star, product, monkeypatch):  # noqa: F811
    monkeypatch.setattr(
        main,
        "decision_client",
        lambda _: SimpleNamespace(
            invoke=lambda _: call(
                "finish_exploration", {"direction": "无来源科学结论", "star_ids": [star["id"]]}
            )
        ),
    )
    run = client.post(
        "/api/agent/autonomous",
        json={
            "text": "为什么发光",
            "selected_star_id": star["id"],
            "exploration_mode": "star",
            "exploration_direction": "knowledge",
        },
    ).json()
    assert run["status"] == "failed" and not run["state"].get("learning_card")


def test_free_creation_does_not_invent_star_or_quest(client, product, monkeypatch):  # noqa: F811
    monkeypatch.setattr(
        main,
        "decision_client",
        lambda _: SimpleNamespace(
            invoke=lambda _: call(
                "finish_activity", {"creative_response": "小镇的影子先醒来，替每扇窗挑了一个朝向。"}
            )
        ),
    )
    run = client.post(
        "/api/agent/runs",
        json={
            "request_type": "explore",
            "text": "写一段虚构开场",
            "exploration_mode": "free",
            "exploration_direction": "creative",
        },
    ).json()
    assert run["status"] == "succeeded", run
    assert run["state"]["autonomous"]["final"]["star_ids"] == []
    assert client.get("/api/stars").json() == []
    assert client.get("/api/quests").json() == []


def test_inspiration_terminal_cannot_smuggle_activity():
    explorer = object.__new__(autonomous.AutonomousExplorer)
    explorer.product = True
    explorer.pending = {"args": {"star_ids": [], "activity": {"title": "not a direction"}}}
    result = explorer.finalize({"goal": {"exploration_mode": "inspiration"}})
    assert result["safe_error"] == "invalid_arguments"


def test_zero_budget_schema_requires_explicit_free_activity():
    contract = phase_contracts(True, ["finish_activity"], zero_budget=True)["exploration"]
    proposal = contract["tools"][0]["function"]["parameters"]["$defs"]["Proposal"]
    assert proposal["properties"]["estimated_budget"]["enum"] == [0]
    assert "estimated_budget" in proposal["required"]


def test_last_request_activity_contract_cannot_offer_knowledge():
    contract = phase_contracts(True, ["finish_activity", "ask_clarification"])["final"]
    schema = contract["tools"][0]["function"]["parameters"]
    assert set(schema["properties"]) == {"activity", "creative_response", "insufficient_reason"}
    assert "Knowledge" not in schema.get("$defs", {})


def test_native_action_arguments_preserve_required_proposal_fields():
    schema = phase_contracts(True, ["finish_activity"])["exploration"]["tools"][0]["function"]["parameters"]
    assert "anyOf" in schema["properties"]["arguments"]
    assert "rationale" in schema["$defs"]["Proposal"]["required"]


def test_product_ledger_is_separate_and_survives_recreation(tmp_path, monkeypatch):
    from app import live_budget

    monkeypatch.setattr(live_budget, "BATCH_PATH", tmp_path / "development" / "budget.sqlite3")
    config = SimpleNamespace(
        live_product_ledger=True,
        database_url="sqlite:///session-product.db",
        live_session_requests=20,
        live_batch_token_limit=50000,
    )
    ledger = live_budget.development_budget(config)
    attempt = ledger.reserve("user-run")
    ledger.finish(attempt, {"input_tokens": 2, "output_tokens": 1, "total_tokens": 3}, "succeeded")
    assert live_budget.development_budget(config).snapshot()["requests"] == 1
    assert ledger.path.name == "product-budget.sqlite3"
    assert not live_budget.BATCH_PATH.exists()
