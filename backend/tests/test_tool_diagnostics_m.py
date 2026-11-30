"""Synthetic protocol cases; none reconstructs the lost L-01 response."""

from copy import deepcopy
import json
from types import SimpleNamespace

import pytest
from app import model_adapter as module
from app.model_adapter import ModelAdapter, ModelFailure
from app.schemas import ProposalResult
from test_learning_quality_evals import config, load

m = load("diagnostic_m_tests", "run_tool_diagnostic_m.py")
TOOL = "generate_quest_proposal"
GOOD = dict(name=TOOL, args=dict(proposals=[], questions=[]))


def response(calls=None, invalid=None, **kwargs):
    return SimpleNamespace(
        tool_calls=[deepcopy(GOOD)] if calls is None else calls, invalid_tool_calls=invalid or [], **kwargs
    )


def install(monkeypatch, result):
    calls = []

    class Fake:
        def __init__(self, **kwargs):
            assert kwargs["max_retries"] == 0

        def bind_tools(self, tools, **kwargs):
            assert kwargs["tool_choice"] == TOOL
            return self

        def invoke(self, messages):
            calls.append(messages)
            return result

    monkeypatch.setattr(module, "ChatOpenAI", Fake)
    return calls


@pytest.mark.parametrize(
    "calls,invalid,kind,conditions",
    [
        ([GOOD], [], None, []),
        ([], [], "invalid_tool_call", ["no_valid_tool_call"]),
        ([GOOD, GOOD], [], "invalid_tool_call", ["multiple_tool_calls"]),
        ([dict(name="private-name", args={})], [], "invalid_tool_call", ["tool_name_mismatch"]),
        ([GOOD], [dict(name=TOOL, args="{")], "invalid_tool_call", ["sdk_invalid_tool_calls"]),
        ([dict(name=TOOL, args={"proposals": "bad"})], [], "invalid_model_output", []),
        (
            [GOOD, dict(name="private-name", args={})],
            [dict(args="{")],
            "invalid_tool_call",
            ["sdk_invalid_tool_calls", "multiple_tool_calls", "tool_name_mismatch"],
        ),
        ([], [dict(args="{")], "invalid_tool_call", ["sdk_invalid_tool_calls", "no_valid_tool_call"]),
    ],
)
def test_protocol_matrix(monkeypatch, calls, invalid, kind, conditions):
    invoke = install(monkeypatch, response(deepcopy(calls), invalid, content="ordinary public text"))
    adapter = ModelAdapter(config())

    # Schema validation is the only continuation. Invalid protocol never reaches it.
    class GuardSchema:
        @staticmethod
        def model_json_schema():
            return ProposalResult.model_json_schema()

        @staticmethod
        def model_validate(value):
            assert kind != "invalid_tool_call", "protocol failure reached candidate logic"
            return ProposalResult.model_validate(value)

    if kind:
        with pytest.raises(ModelFailure) as exc:
            adapter.request(TOOL, GuardSchema, {})
        assert exc.value.kind == kind
    else:
        assert adapter.request(TOOL, GuardSchema, {}).proposals == []
    assert len(invoke) == 1
    diag = adapter.last_tool_diagnostics
    assert diag["conditions"] == conditions
    assert diag["valid_tool_call_count"] == len(calls)
    assert diag["invalid_tool_call_count"] == len(invalid)
    assert diag["finish_reason"] is diag["sdk_usage"] is None
    assert "private-name" not in json.dumps(diag)


def test_metadata_allowlist_and_public_capture(monkeypatch, tmp_path):
    secret = "sk-private-canary"
    msg = response(
        [],
        [dict(name=secret, args='{"reasoning_content":"sk-private-canary",')],
        content=[dict(type="reasoning", text=secret)],
        usage_metadata=dict(input_tokens=2, output_tokens=3, total_tokens=5, secret=secret),
        response_metadata=dict(finish_reason="tool_calls", headers=secret),
        additional_kwargs=dict(reasoning_content=secret),
    )
    install(monkeypatch, msg)
    adapter = ModelAdapter(config())
    with pytest.raises(ModelFailure):
        adapter.request(TOOL, ProposalResult, {})
    saved = dict(protocol=adapter.last_tool_diagnostics, evidence=m.public_evidence(msg))
    target = tmp_path / "safe.json"
    m.snapshot(target, saved)
    text = target.read_text("utf8")
    for forbidden in (secret, "reasoning_content", "headers", "additional_kwargs"):
        assert forbidden not in text
    assert saved["protocol"]["sdk_usage"]["total_tokens"] == 5
    assert saved["protocol"]["finish_reason"] == "tool_calls"
    assert saved["evidence"]["arguments"][0]["json_parse"] == "failed"
    msg.invalid_tool_calls[0]["args"] = json.dumps({"proposals": [], "reasoning_content": secret})
    msg.content = "A public answer"
    assert secret not in json.dumps(m.public_evidence(msg))
    assert m.public_evidence(msg)["user_visible_text"] == "A public answer"
    msg.content = secret
    assert secret not in json.dumps(m.public_evidence(msg))


def test_diagnostic_error_does_not_bypass(monkeypatch):
    install(monkeypatch, response([]))

    def broken(*a):
        raise ValueError("private error")

    monkeypatch.setattr(module, "protocol_diagnostics", broken)
    adapter = ModelAdapter(config())
    with pytest.raises(ModelFailure, match="invalid_tool_call"):
        adapter.request(TOOL, ProposalResult, {})
    assert adapter.last_tool_diagnostics == {"diagnostic_status": "unavailable"}


def prepare(root):
    for name in m.FILES:
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((m.ROOT / name).read_bytes())
    m.freeze(root)


def test_window_one_slot_public_failure(monkeypatch, tmp_path):
    prepare(tmp_path)
    calls = install(monkeypatch, response([], content="public explanation"))
    report = m.sample(
        config(model_max_tokens=2048),
        allow_live=True,
        authorization=m.AUTHORIZATION,
        public_materials_only=True,
        root=tmp_path,
    )
    assert report["failure_type"] == "invalid_tool_call"
    assert report["protocol"]["conditions"] == ["no_valid_tool_call"]
    assert report["public_evidence"]["user_visible_text"] == "public explanation"
    assert len(calls) == 1
    assert len(list((tmp_path / m.LEDGER).glob("*.attempt.json"))) == 1
    with pytest.raises(FileExistsError):
        m.sample(
            config(model_max_tokens=2048),
            allow_live=True,
            authorization=m.AUTHORIZATION,
            public_materials_only=True,
            root=tmp_path,
        )
    assert len(calls) == 1


@pytest.mark.parametrize("change", ["source", "snapshot", "sdk", "manifest"])
def test_freeze_tampering_stops(monkeypatch, tmp_path, change):
    prepare(tmp_path)
    if change == "source":
        target = tmp_path / m.FILES[0]
    elif change == "snapshot":
        target = tmp_path / m.FREEZE / "snapshot" / m.FILES[0]
    elif change == "manifest":
        target = tmp_path / m.FREEZE / "manifest.json"
    else:
        monkeypatch.setattr(m, "sdk_versions", lambda: {})
        target = None
    if target:
        target.write_bytes(target.read_bytes() + b" ")
    with pytest.raises(ValueError):
        m.verify_freeze(tmp_path)


def test_default_and_no_authorization(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(m, "sample", lambda *a, **kw: pytest.fail("unexpected sampler"))
    assert m.main([]) == 0
    assert json.loads(capsys.readouterr().out)["max_requests"] == 1
    with pytest.raises(ValueError):
        # Call original function via a fresh module, without Settings or .env access.
        load("m_auth_test", "run_tool_diagnostic_m.py").sample(object(), root=tmp_path)
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("kind", ["valid", "schema", "invalid_json"])
def test_actual_installed_sdk_conversion(monkeypatch, kind):
    from langchain_openai.chat_models.base import _convert_dict_to_message

    args = (
        "{"
        if kind == "invalid_json"
        else json.dumps({"proposals": "bad"} if kind == "schema" else {"proposals": [], "questions": []})
    )
    msg = _convert_dict_to_message(
        dict(
            role="assistant",
            content="",
            tool_calls=[dict(id="public-call", type="function", function=dict(name=TOOL, arguments=args))],
        )
    )
    install(monkeypatch, msg)
    adapter = ModelAdapter(config())
    if kind == "valid":
        assert adapter.request(TOOL, ProposalResult, {}).proposals == []
    else:
        with pytest.raises(ModelFailure) as exc:
            adapter.request(TOOL, ProposalResult, {})
        assert exc.value.kind == ("invalid_tool_call" if kind == "invalid_json" else "invalid_model_output")


@pytest.mark.parametrize("kind", ["valid", "schema", "interrupt", "storage"])
def test_window_outcomes_and_no_resume(monkeypatch, tmp_path, kind):
    prepare(tmp_path)
    msg = response([dict(name=TOOL, args={"proposals": "bad"})] if kind == "schema" else None)
    calls = install(monkeypatch, msg)
    if kind == "storage":

        def fail(*args):
            raise OSError("private storage error")

        monkeypatch.setattr(m, "snapshot", fail)
    if kind == "interrupt":

        class Interrupt:
            def __init__(self, **kw):
                pass

            def bind_tools(self, *a, **kw):
                return self

            def invoke(self, messages):
                calls.append(messages)
                raise KeyboardInterrupt

        monkeypatch.setattr(module, "ChatOpenAI", Interrupt)
    kwargs = dict(allow_live=True, authorization=m.AUTHORIZATION, public_materials_only=True, root=tmp_path)
    if kind in ("interrupt", "storage"):
        with pytest.raises(KeyboardInterrupt if kind == "interrupt" else OSError):
            m.sample(config(model_max_tokens=2048), **kwargs)
    else:
        report = m.sample(config(model_max_tokens=2048), **kwargs)
        assert report["status"] == ("executed" if kind == "valid" else "failed")
        if kind == "schema":
            assert report["failure_type"] == "invalid_model_output"
            assert report["public_evidence"]["arguments"][0]["schema_known_arguments"]["proposals"] == "bad"
            assert report["validation_errors"]
    assert len(calls) == (0 if kind == "storage" else 1)
    with pytest.raises(FileExistsError):
        m.sample(config(model_max_tokens=2048), **kwargs)


def test_missing_freeze_and_config_block_before_sdk(monkeypatch, tmp_path):
    calls = install(monkeypatch, response())
    kwargs = dict(allow_live=True, authorization=m.AUTHORIZATION, public_materials_only=True, root=tmp_path)
    with pytest.raises(ValueError, match="l01_generation_config_required"):
        m.sample(config(), **kwargs)
    with pytest.raises(FileNotFoundError):
        m.sample(config(model_max_tokens=2048), **kwargs)
    assert not calls and not list(tmp_path.iterdir())
