"""Fake SDK through real HTTP, graph and tools; no network credentials."""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import ToolMessage
from sqlalchemy.orm import sessionmaker

from app import autonomous, main
from app.config import Settings
from app.db import get_session
from app.live_demo import SessionBudget, validate_live_config
from app.models import Star
from test_autonomous import call


@pytest.fixture
def live(monkeypatch):
    config = Settings(
        autonomous_live=True,
        mock_mode=True,
        model_provider="bailian",
        model_api_key="fake-only",
        model_name="fake-qwen",
        model_api_base_url="https://example.invalid/v1",
        database_url="sqlite:///./.cache/live-demo/session-test.db",
    )
    monkeypatch.setattr(main, "settings", lambda: config)
    monkeypatch.setattr(main, "live_budget", SessionBudget())
    return config


@pytest.mark.parametrize("first,args", [("browse_stars", {"limit": 3}), ("search_stars", {"query": "海洋"})])
def test_live_http_graph(client, db, star, live, monkeypatch, first, args):
    db.get(Star, star["id"]).estimated_minutes = 10
    db.commit()
    contexts = []
    usage = dict(input_tokens=10, output_tokens=5, total_tokens=15)

    class SDK:
        def bind_tools(self, **contract):
            return self

        def invoke(self, messages):
            contexts.append(deepcopy(messages))
            n = len(contexts)
            response = [
                call(first, args),
                call("get_star_details", {"star_id": star["id"]}, "two"),
                call(
                    "submit_exploration_result", {"direction": "观察兴趣", "star_ids": [star["id"]]}, "three"
                ),
            ][n - 1]
            response.usage_metadata = usage
            return response

    monkeypatch.setattr(autonomous, "ChatOpenAI", lambda **kw: SDK())
    headers = {"Idempotency-Key": "same"}
    result = client.post("/api/agent/autonomous", json={"text": "海洋"}, headers=headers).json()
    assert result["mode"] == "live" and result["model_name"] == "fake-qwen"
    assert result["status"] == "succeeded", result
    assert result["state"]["autonomous"]["mode"] == "live"
    assert result["state"]["autonomous"]["usage"]["total_tokens"] == 45
    assert result["state"]["autonomous"]["final"]["star_ids"] == [star["id"]]
    assert any(isinstance(m, ToolMessage) for m in contexts[1])
    assert (
        client.post("/api/agent/autonomous", json={"text": "海洋"}, headers=headers).json()["run_id"]
        == result["run_id"]
    )
    assert len(contexts) == 3 and main.live_budget.requests == 3
    assert client.get("/api/health").json()["mock_mode"] is True
    assert client.get(f"/api/agent/runs/{result['run_id']}").json()["status"] == "succeeded"


def test_failure_and_exhaustion(client, live, monkeypatch):
    class SDK:
        def invoke(self, messages):
            raise TimeoutError("secret-canary")

    monkeypatch.setattr(autonomous, "live_client", lambda config: SDK())
    for n in range(4):
        result = client.post(
            "/api/agent/autonomous", json={"text": "新目标"}, headers={"Idempotency-Key": str(n)}
        ).json()
        assert result["status"] == "failed"
        assert result["error_type"] == ("model_timeout" if n < 3 else "session_budget_exhausted")
        assert "secret-canary" not in str(result)
    assert main.live_budget.requests == 3 and main.live_budget.runs == 3


def test_invalid_configuration(client, live, monkeypatch):
    live.model_api_key = ""
    monkeypatch.setattr(autonomous, "live_client", lambda config: pytest.fail("must not invoke"))
    assert client.post("/api/agent/autonomous", json={"text": "目标"}).status_code == 409
    with pytest.raises(ValueError):
        validate_live_config(live)
    live.model_api_key = "fake"
    live.database_url = "sqlite:///personal.db"
    with pytest.raises(ValueError):
        validate_live_config(live)


def test_concurrent_http_and_request_cap(db, live, monkeypatch):
    class SDK:
        def invoke(self, messages):
            return call("ask_clarification", {"question": "补充兴趣好吗？"})

    monkeypatch.setattr(autonomous, "live_client", lambda config: SDK())
    factory = sessionmaker(db.get_bind(), expire_on_commit=False)

    def dependency():
        with factory() as session:
            yield session

    main.app.dependency_overrides[get_session] = dependency
    try:
        with TestClient(main.app) as client:

            def post(key):
                return client.post(
                    "/api/agent/autonomous", json={"text": "目标"}, headers={"Idempotency-Key": key}
                ).json()

            with ThreadPoolExecutor(max_workers=6) as pool:
                results = list(pool.map(post, ["same"] * 6))
            assert len({r["run_id"] for r in results}) == 1
            with ThreadPoolExecutor(max_workers=6) as pool:
                list(pool.map(post, [str(i) for i in range(6)]))
            assert main.live_budget.runs == main.live_budget.requests == 3
    finally:
        main.app.dependency_overrides.clear()
    budget = SessionBudget(max_requests=9)
    with ThreadPoolExecutor(max_workers=20) as pool:

        def request(_):
            try:
                budget.invoke(SDK(), [])
                return 1
            except ValueError:
                return 0

        assert sum(pool.map(request, range(30))) == 9
    assert budget.requests == 9


def test_startup_rejects_missing_config(live):
    live.model_api_key = ""
    with pytest.raises(ValueError, match="unsafe_or_missing"):
        with TestClient(main.app):
            pass
