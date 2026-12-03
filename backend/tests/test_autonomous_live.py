"""Offline budget/capture tests; never use the public Live window."""

import json
from pathlib import Path
import sys
from types import SimpleNamespace

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "evals"))
import run_autonomous_live as runner


def test_unified_budget_and_association(tmp_path):
    reply = AIMessage(
        content="public output", tool_calls=[dict(name="browse_stars", args={}, id="actual-id")]
    )
    contexts = []

    def invoke(messages):
        contexts.append(messages)
        assert (tmp_path / f"A-{len(contexts)}.attempt.json").exists()
        return reply

    report = dict(attempts=0, cases={"A": dict(requests=[])})
    client = runner.BudgetClient(
        SimpleNamespace(invoke=invoke), "A", report, lambda: None, verifier=lambda: None, ledger=tmp_path
    )
    messages = [HumanMessage(content="public")]
    for _ in range(3):
        client.invoke(messages)
    with pytest.raises(AssertionError, match="request_limit"):
        client.invoke(messages)
    assert len(contexts) == report["attempts"] == 3
    associated = runner.public_messages(
        [*messages, reply, ToolMessage(content="[]", tool_call_id="actual-id")]
    )
    assert associated[-1]["association_verified"]
    with pytest.raises(AssertionError, match="tool_message_unmatched"):
        runner.public_messages([ToolMessage(content="[]", tool_call_id="invented")])


@pytest.mark.parametrize("failure", ["verify", "attempt", "persist"])
def test_pre_call_failures_never_invoke_sdk(tmp_path, failure):
    def fail():
        raise OSError("private-canary")

    report = dict(attempts=0, cases={"A": dict(requests=[])})
    if failure == "attempt":
        (tmp_path / "A-1.attempt.json").write_text("{}")
    client = runner.BudgetClient(
        SimpleNamespace(invoke=lambda m: pytest.fail("SDK invoked")),
        "A",
        report,
        fail if failure == "persist" else lambda: None,
        verifier=fail if failure == "verify" else lambda: None,
        ledger=tmp_path,
    )
    with pytest.raises(OSError):
        client.invoke([HumanMessage(content="public")])


def test_capture_redacts_private_and_hidden_fields():
    response = AIMessage(
        content=[dict(type="text", text="hidden-canary")],
        tool_calls=[dict(name="unknown-secret-canary", args={"secret": "secret-canary"}, id="public-id")],
        additional_kwargs={"reasoning_content": "hidden-canary"},
        response_metadata={"response_headers": {"authorization": "sk-canary"}},
    )
    safe = json.dumps(runner.public_response(response))
    assert "canary" not in safe and "<redacted>" in safe
    assert runner.public_response(response)["conditions"] == ["unknown_tool"]


def test_environment_restored(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "public-previous-value")
    with runner.isolated_environment():
        import os

        assert os.environ["DATABASE_URL"].endswith("source.db")
    assert os.environ["DATABASE_URL"] == "public-previous-value"


def test_persistence_failure_after_response_is_not_retried(tmp_path):
    attempts = []
    saves = []

    def persist():
        saves.append(1)
        if len(saves) == 2:
            raise OSError("disk-failed")

    report = dict(attempts=0, cases={"A": dict(requests=[])})
    client = runner.BudgetClient(
        SimpleNamespace(invoke=lambda m: attempts.append(1) or AIMessage(content="x")),
        "A",
        report,
        persist,
        verifier=lambda: None,
        ledger=tmp_path,
    )
    with pytest.raises(OSError):
        client.invoke([HumanMessage(content="public")])
    assert len(attempts) == report["attempts"] == 1


def test_sdk_failure_stops_second_case_and_closes_window(db, tmp_path, monkeypatch):
    from app.config import Settings

    source = Path(db.get_bind().url.database)
    monkeypatch.setattr(runner, "SOURCE", source)
    monkeypatch.setattr(runner, "BASE", tmp_path)
    monkeypatch.setattr(runner, "LEDGER", tmp_path / "budget")
    manifest = dict(
        database_sha256=runner.digest(source),
        runtime=dict(cases=dict(cases=[dict(id=cid, goal=dict(text="public goal")) for cid in ("A", "B")])),
    )
    monkeypatch.setattr(runner, "verify", lambda: manifest)
    config = Settings(
        _env_file=None,
        mock_mode=False,
        model_api_key="public-fixture",
        model_provider="bailian",
        model_name="qwen3.8-flash",
        model_api_base_url="https://public-alpha.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
        model_max_retries=0,
        model_timeout=30,
        model_max_tokens=2048,
    )
    sdk_calls = []

    def fail(messages):
        sdk_calls.append(1)
        raise RuntimeError("private-canary")

    result = runner.sample(config, sdk_factory=lambda c: SimpleNamespace(invoke=fail))
    assert result["attempts"] == len(sdk_calls) == 1
    assert result["cases"]["B"]["status"] == "not_run"
    assert result["source_database_unchanged"]
    assert (tmp_path / "budget/closed.json").exists()
    assert "private-canary" not in (tmp_path / "results.json").read_text(encoding="utf-8")
    with pytest.raises(AssertionError, match="window_already_used"):
        runner.sample(config, sdk_factory=lambda c: pytest.fail("reopened"))


def test_live_adapter_options_are_fixed(monkeypatch):
    from app import autonomous

    captured = {"bindings": []}

    class SDK:
        def __init__(self, **kwargs):
            captured.update(kwargs)

        def bind_tools(self, tools, **kwargs):
            captured["bindings"].append(dict(tools=tools, **kwargs))
            return self

    monkeypatch.setattr(autonomous, "ChatOpenAI", SDK)
    autonomous.live_client(
        SimpleNamespace(
            model_provider="bailian",
            model_name="qwen3.8-flash",
            model_api_key="public-fixture",
            model_api_base_url="https://public.invalid/v1",
        )
    )
    assert captured["max_retries"] == 0 and captured["bindings"][0]["tool_choice"] == "auto"
    assert (
        all(b["parallel_tool_calls"] is False for b in captured["bindings"]) and "temperature" not in captured
    )
    assert captured["timeout"] == 30 and captured["max_tokens"] == 2048
    assert {t["function"]["name"] for t in captured["bindings"][0]["tools"]} == set(autonomous.SCHEMAS) - {
        "submit_exploration_result"
    }
    assert captured["bindings"][1]["tool_choice"] == "submit_exploration_result"
    assert len(captured["bindings"][1]["tools"]) == 1


def test_new_single_window_is_independent_and_reuses_A(monkeypatch, tmp_path):
    old_base = runner.BASE
    old_cases = runner.cases()
    (tmp_path / "evals").mkdir()
    (tmp_path / "evals/autonomous_live_cases.json").write_text(json.dumps(old_cases), encoding="utf8")
    monkeypatch.setattr(runner, "ROOT", tmp_path)
    for name in ("BASE", "FREEZE", "LEDGER", "SOURCE", "AUTH", "WINDOW", "MAX_REQUESTS"):
        monkeypatch.setattr(runner, name, getattr(runner, name))
    runner.select_window("final-v1")
    assert runner.BASE != old_base and runner.MAX_REQUESTS == 3
    assert len(runner.cases()["cases"]) == 1
    assert runner.cases()["cases"][0]["goal"] == old_cases["cases"][0]["goal"]
    assert runner.AUTH == "AGENT-007-FINAL-v1:1run:3requests"
    assert not runner.LEDGER.exists()
    with pytest.raises(ValueError, match="legacy_window_closed"):
        runner.select_window("legacy")


@pytest.mark.parametrize("tamper", ["source", "snapshot", "manifest", "database", "runtime"])
def test_frozen_baseline_rejects_changes(tmp_path, monkeypatch, tamper):
    root = tmp_path / "repo"
    root.mkdir()
    source = root / "source.py"
    source.write_text("public code", encoding="utf8")
    dbpath = root / "public.db"
    dbpath.write_bytes(b"public synthetic fixture")
    freeze = root / "freeze"
    (freeze / "snapshot").mkdir(parents=True)
    (freeze / "snapshot/source.py").write_bytes(source.read_bytes())
    manifest = dict(
        files={"source.py": runner.digest(source)},
        runtime={"strategy": "v1"},
        database_sha256=runner.digest(dbpath),
    )
    (freeze / "manifest.json").write_text(json.dumps(manifest), encoding="utf8")
    (freeze / "manifest.sha256").write_text(runner.digest(freeze / "manifest.json"), encoding="ascii")
    for name, value in dict(ROOT=root, FREEZE=freeze, SOURCE=dbpath, FILES=["source.py"]).items():
        monkeypatch.setattr(runner, name, value)
    monkeypatch.setattr(runner, "runtime", lambda: {"strategy": "v1"})
    assert runner.verify() == manifest
    target = {
        "source": source,
        "snapshot": freeze / "snapshot/source.py",
        "manifest": freeze / "manifest.json",
        "database": dbpath,
    }.get(tamper)
    if target:
        target.write_bytes(target.read_bytes() + b"changed")
    else:
        monkeypatch.setattr(runner, "runtime", lambda: {"strategy": "changed"})
    with pytest.raises(AssertionError):
        runner.verify()
