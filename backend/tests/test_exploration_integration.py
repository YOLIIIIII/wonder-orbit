import json
import pytest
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
    assert set(schema["properties"]) == {"answer", "citations", "follow_up_question", "uncertainties"}


@pytest.mark.parametrize("theme", ["深海", "请从我的兴趣档案选一个有意思的探索方向。"])
@pytest.mark.parametrize("malformed", [False, True])
def test_archive_inspiration_one_request_and_explicit_fallback(db, star, theme, malformed):
    from test_autonomous import FakeSDK
    from app.models import Star

    observed = db.get(Star, star["id"])
    observed.estimated_minutes = 5
    observed.estimated_budget = 0
    observed.energy_level = "low"
    db.commit()
    reply = call(
        "recommend_inspiration",
        {
            "title": "发光的视觉语言",
            "reason": "从收藏里的微光延伸到光的表现方式",
            "next_direction": "可以进一步了解相关艺术技法",
            "star_id": star["id"],
        },
    )
    if malformed:
        reply = call("recommend_inspiration", {"title": "缺字段", "star_id": "invented"})
    sdk = FakeSDK([reply])
    run = SimpleNamespace(events=[], state={})
    result = autonomous.AutonomousExplorer(
        db,
        run,
        sdk,
        product=True,
        max_requests=1,
        provider=SimpleNamespace(searches=0, extracts=0, credits=0, remaining_searches=0),
    ).execute(autonomous.ExploreGoal(text=theme, exploration_mode="inspiration"))
    assert result["stop_reason"] == "completed", run.events
    assert result["model_requests"] == 1
    assert result["final"]["star_ids"] == [star["id"]]
    assert ("程序降级" in result["final"]["direction"]) == malformed
    assert autonomous.request_control(sdk.contexts[0])["allowed_tools"] == ["recommend_inspiration"]
    assert [e["name"] for e in run.events if e["kind"] == "tool"] == [
        "browse_stars" if theme.startswith("请从") else "search_stars"
    ]


def test_inspiration_empty_archive_has_no_model_request(db):
    from test_autonomous import FakeSDK

    sdk = FakeSDK([])
    result = autonomous.AutonomousExplorer(
        db,
        SimpleNamespace(events=[], state={}),
        sdk,
        product=True,
        provider=SimpleNamespace(searches=0, extracts=0, credits=0, remaining_searches=0),
    ).execute(autonomous.ExploreGoal(text="版画", exploration_mode="inspiration"))
    assert result["model_requests"] == 0 and result["stop_reason"] == "clarification_required"
    assert not sdk.contexts


def test_flat_knowledge_rejects_historical_extra_take():
    from app.rag import KnowledgeAnswer
    from pydantic import ValidationError

    with pytest.raises(ValidationError) as exc:
        KnowledgeAnswer.model_validate(
            {
                "answer": "依据",
                "take": "不能吞掉的额外字段",
                "citations": [{"source_id": "src-real", "passage_id": "p0"}],
                "follow_up_question": "继续？",
            }
        )
    assert any(e["loc"] == ("take",) and e["type"] == "extra_forbidden" for e in exc.value.errors())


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


def test_inspiration_can_follow_real_knowledge_intent():
    contract = phase_contracts(True, ["web_search", "finish_exploration"])["exploration"]
    schema = contract["tools"][0]["function"]["parameters"]
    branches = [b for b in schema["oneOf"] if b["properties"]["action"]["const"] == "web_search"]
    assert branches[0]["properties"]["action"] == {"const": "web_search"}
    assert "query" in branches[0]["properties"]["arguments"]["properties"]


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
    assert schema["oneOf"][0]["properties"]["action"] == {"const": "finish_activity"}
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


def test_selected_generation_contract_omits_server_ids():
    contract = phase_contracts(True, ["finish_activity"], zero_budget=True, selected_ids=["real"])
    schema = contract["exploration"]["tools"][0]["function"]["parameters"]
    assert "based_on_star_ids" not in schema["$defs"]["Proposal"]["properties"]
    assert "rationale" in schema["$defs"]["Proposal"]["required"]


@pytest.mark.parametrize("encoded", [False, True])
def test_real_failure_alias_is_audited(client, star, product, monkeypatch, encoded):  # noqa: F811
    class SDK:
        def invoke(self, messages):
            args = {"direction": "沿着真实收藏追问发光的用途", "related_star_ids": [star["id"]]}
            return call(
                "choose_next_action",
                {"action": "finish_exploration", "arguments": json.dumps(args) if encoded else args},
            )

    monkeypatch.setattr(main, "decision_client", lambda _: SDK())
    response = client.post(
        "/api/agent/runs",
        json={
            "request_type": "explore",
            "text": "从此出发",
            "exploration_mode": "star",
            "selected_star_id": star["id"],
        },
    )
    run = response.json()
    assert run["status"] == "succeeded", run
    assert any(e["kind"] == "adapter" for e in run["events"])
    assert run["state"]["autonomous"]["final"]["star_ids"] == [star["id"]]


def test_installed_sdk_sends_bound_action_schema(monkeypatch):
    import httpx
    from langchain_core.messages import SystemMessage

    sdk = autonomous.ChatOpenAI
    bodies = []

    def transport(request):
        body = json.loads(request.content)
        bodies.append(body)
        return httpx.Response(
            200,
            json={
                "id": "fake",
                "object": "chat.completion",
                "created": 0,
                "model": "fake",
                "choices": [
                    {
                        "index": 0,
                        "finish_reason": "tool_calls",
                        "message": {
                            "role": "assistant",
                            "content": "",
                            "tool_calls": [
                                {
                                    "id": "one",
                                    "type": "function",
                                    "function": {
                                        "name": "choose_next_action",
                                        "arguments": json.dumps(
                                            {"action": "search_stars", "arguments": {"query": "海洋"}}
                                        ),
                                    },
                                }
                            ],
                        },
                    }
                ],
                "usage": {"prompt_tokens": 10, "completion_tokens": 2, "total_tokens": 12},
            },
        )

    with httpx.Client(transport=httpx.MockTransport(transport)) as http:
        monkeypatch.setattr(autonomous, "ChatOpenAI", lambda **kw: sdk(**kw, http_client=http))
        client = autonomous.live_client(
            SimpleNamespace(
                model_provider="bailian",
                model_name="fake",
                model_api_key="fake",
                model_api_base_url="https://example.invalid/v1",
                live_mode=True,
            )
        )
        result = client.invoke(
            [
                SystemMessage(
                    content="\nRUN_CONTROL="
                    + json.dumps(
                        {"stage": "exploration", "allowed_tools": ["search_stars", "finish_exploration"]}
                    )
                )
            ]
        )
    schema = bodies[0]["tools"][0]["function"]["parameters"]
    branches = {b["properties"]["action"]["const"]: b["properties"]["arguments"] for b in schema["oneOf"]}
    assert "query" in branches["search_stars"]["required"]
    assert "star_ids" in branches["finish_exploration"]["required"]
    assert bodies[0]["parallel_tool_calls"] is False
    assert result.tool_calls[0]["args"]["action"] == "search_stars"


def test_inspiration_handoff_preserves_explicit_knowledge_intent(db, star):
    from test_autonomous import FakeSDK

    sdk = FakeSDK([call("ask_clarification", {"question": "请提供可靠材料"})])
    result = autonomous.AutonomousExplorer(
        db,
        SimpleNamespace(events=[], state={}),
        sdk,
        product=True,
        provider=SimpleNamespace(searches=0, extracts=0, credits=0, remaining_searches=0),
    ).execute(autonomous.ExploreGoal(text="深海为什么会发光？", exploration_mode="inspiration"))
    assert result["goal"]["exploration_direction"] == "knowledge"
    assert result["model_requests"] == 1
    assert "finish_exploration" not in autonomous.request_control(sdk.contexts[-1])["allowed_tools"]


def test_inspiration_filters_activity_over_current_time(db, star):
    from test_autonomous import FakeSDK
    from app.models import Star

    row = db.get(Star, star["id"])
    row.estimated_minutes = 120
    db.commit()
    sdk = FakeSDK([])
    result = autonomous.AutonomousExplorer(
        db,
        SimpleNamespace(events=[], state={}),
        sdk,
        product=True,
        provider=SimpleNamespace(searches=0, extracts=0, credits=0, remaining_searches=0),
    ).execute(autonomous.ExploreGoal(text="深海", exploration_mode="inspiration", available_minutes=30))
    assert result["model_requests"] == 0
    assert not result["evidence"]
