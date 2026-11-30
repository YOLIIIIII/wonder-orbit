"""Real graph + installed SDK/HTTP serialization; all responses synthetic, no network."""

import json
from types import SimpleNamespace

import httpx
import pytest
from langchain_core.messages import ToolMessage

from app import autonomous as module
from app.models import Star
from test_autonomous import call, run_graph


def test_budget_schedule_and_final_context(db, star):
    sid = star["id"]
    db.get(Star, sid).estimated_minutes = 10
    db.commit()
    result, _, sdk = run_graph(
        db,
        [
            call("search_stars", {"query": "海洋"}, "one"),
            call("get_star_details", {"star_id": sid}, "two"),
            call("submit_exploration_result", {"direction": "重拾这个真实兴趣", "star_ids": [sid]}, "three"),
        ],
    )
    assert result["stop_reason"] == "completed"
    assert result["model_requests"] == 3 and result["tool_executions"] == 2
    control = [module.request_control(messages) for messages in sdk.contexts]
    assert [c["used_requests"] for c in control] == [0, 1, 2]
    assert [c["remaining_requests_including_current"] for c in control] == [3, 2, 1]
    assert [c["stage"] for c in control] == ["exploration", "exploration", "final"]
    observations = [m for m in sdk.contexts[2] if isinstance(m, ToolMessage)]
    assert [m.tool_call_id for m in observations] == ["one", "two"]
    assert all(json.loads(m.content)[0]["star_id"] == sid for m in observations)


def test_early_final_after_one_tool(db, star):
    db.get(Star, star["id"]).estimated_minutes = 5
    db.commit()
    result, _, sdk = run_graph(
        db,
        [
            call("browse_stars", {}),
            call("finish_exploration", {"direction": "一个有依据的方向", "star_ids": [star["id"]]}, "end"),
        ],
    )
    assert result["model_requests"] == len(sdk.contexts) == 2
    assert result["tool_executions"] == 1 and result["stop_reason"] == "completed"


@pytest.mark.parametrize(
    "reply,reason",
    [
        (call("search_stars", {"query": "new"}, "three"), "tool_not_available_in_stage"),
        (
            call("finish_exploration", {"direction": "wrong final tool", "star_ids": ["unknown"]}, "three"),
            "tool_not_available_in_stage",
        ),
        (
            call("submit_exploration_result", {"direction": "bad", "star_ids": []}, "three"),
            "invalid_arguments",
        ),
        (
            call("submit_exploration_result", {"direction": "bad", "star_ids": ["absent"]}, "three"),
            "invalid_evidence",
        ),
        (
            call(
                "submit_exploration_result",
                {"direction": "bad", "star_ids": ["x"], "insufficient_reason": "also"},
                "three",
            ),
            "invalid_arguments",
        ),
        (call("submit_exploration_result", {}, "three"), "invalid_arguments"),
    ],
)
def test_final_rejections_never_execute_or_request_again(db, reply, reason):
    result, _, sdk = run_graph(
        db,
        [
            call("browse_stars", {"limit": 1}, "one"),
            call("search_stars", {"query": "no-match"}, "two"),
            reply,
        ],
    )
    assert result["stop_reason"] == reason and result["final"] is None
    assert result["tool_executions"] == 2 and len(sdk.contexts) == 3


def test_final_insufficient_evidence_and_early_clarification(db):
    result, _, _ = run_graph(
        db,
        [
            call("browse_stars", {"limit": 1}, "one"),
            call("search_stars", {"query": "no-match"}, "two"),
            call(
                "submit_exploration_result",
                {"insufficient_reason": "现有档案没有可用依据，请先收藏一个兴趣。"},
                "three",
            ),
        ],
    )
    assert result["stop_reason"] == "clarification_required" and result["final"] is None
    assert result["evidence"] == [] and result["question"]
    early, _, sdk = run_graph(db, [call("ask_clarification", {"question": "想先收藏什么？"})])
    assert early["model_requests"] == len(sdk.contexts) == 1 and early["tool_executions"] == 0


@pytest.mark.parametrize("kind", ["text", "invalid_json", "multiple"])
def test_final_protocol_fail_closed(db, kind):
    from langchain_core.messages import AIMessage

    reply = (
        AIMessage(content="plain text is not a terminal submission")
        if kind == "text"
        else AIMessage(
            content="",
            invalid_tool_calls=[dict(name="submit_exploration_result", args="{", id="three", error="bad")],
        )
        if kind == "invalid_json"
        else AIMessage(
            content="",
            tool_calls=[
                dict(name="submit_exploration_result", args={"insufficient_reason": "none"}, id=n)
                for n in ["a", "b"]
            ],
        )
    )
    result, _, sdk = run_graph(
        db, [call("browse_stars", {"limit": 1}, "one"), call("search_stars", {"query": "none"}, "two"), reply]
    )
    assert result["stop_reason"] == "invalid_tool_call" and len(sdk.contexts) == 3


def test_installed_sdk_wire_contract_and_graph(db, star, monkeypatch, tmp_path):
    actual_sdk = module.ChatOpenAI
    sid = star["id"]
    db.get(Star, sid).estimated_minutes = 10
    db.commit()
    requests = []

    def transport(request):
        body = json.loads(request.content)
        requests.append(body)
        n = len(requests)
        assert n <= 3
        name, args = [
            ("search_stars", {"query": "海洋"}),
            ("get_star_details", {"star_id": sid}),
            ("submit_exploration_result", {"direction": "海洋兴趣方向", "star_ids": [sid]}),
        ][n - 1]
        return httpx.Response(
            200,
            json={
                "id": f"public-{n}",
                "object": "chat.completion",
                "created": 0,
                "model": "qwen3.8-flash",
                "choices": [
                    {
                        "index": 0,
                        "finish_reason": "tool_calls",
                        "message": {
                            "role": "assistant",
                            "content": "",
                            "tool_calls": [
                                {
                                    "id": f"sdk-{n}",
                                    "type": "function",
                                    "function": {"name": name, "arguments": json.dumps(args)},
                                }
                            ],
                        },
                    }
                ],
                "usage": {"prompt_tokens": 10, "completion_tokens": 2, "total_tokens": 12},
            },
        )

    client = httpx.Client(transport=httpx.MockTransport(transport))
    monkeypatch.setattr(module, "ChatOpenAI", lambda **kwargs: actual_sdk(**kwargs, http_client=client))
    config = SimpleNamespace(
        model_name="qwen3.8-flash",
        model_provider="bailian",
        model_api_key="public-fixture",
        model_api_base_url="https://public.invalid/v1",
    )
    try:
        run = SimpleNamespace(events=[])
        result = module.AutonomousExplorer(db, run, module.live_client(config), mode="fake_sdk_http").execute(
            module.ExploreGoal(text="海洋")
        )
    finally:
        client.close()
    assert result["stop_reason"] == "completed" and result["usage"]["total_tokens"] == 36
    assert [r["tool_choice"] for r in requests[:2]] == ["auto", "auto"]
    final = requests[2]
    assert final["tool_choice"] == {"type": "function", "function": {"name": "submit_exploration_result"}}
    assert [t["function"]["name"] for t in final["tools"]] == ["submit_exploration_result"]
    assert [m["tool_call_id"] for m in final["messages"] if m["role"] == "tool"] == ["sdk-1", "sdk-2"]
    assert all(
        r["parallel_tool_calls"] is False and r["enable_thinking"] is False and "temperature" not in r
        for r in requests
    )
    # Body only; never persist transport headers or SDK objects.
    (tmp_path / "sdk-wire.json").write_text(
        json.dumps(
            {"mode": "local_fake_transport", "requests": requests, "state": result},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf8",
    )
