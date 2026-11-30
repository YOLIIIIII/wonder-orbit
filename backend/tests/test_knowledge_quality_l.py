"""L campaign guards: synthetic SDK transport only, never live network."""

from copy import deepcopy
import json
import shutil
from types import SimpleNamespace

import pytest
from test_learning_quality_evals import load, config
from app import model_adapter
from app.model_adapter import ModelAdapter


def raw_for(row):
    from app.schemas import LearningCard, ProposalResult

    source = row["context"]["request"]["learning_source"]
    quote = source["text"]
    return ProposalResult(
        proposals=[],
        learning_card=LearningCard(
            evidence_quote=quote,
            quote_start=0,
            quote_end=len(quote),
            takeaway="Fake SDK output, not a semantic quality judgment",
            interest_relevance="synthetic",
            uncertainties=["synthetic"],
            follow_up_question="synthetic?",
            source_label=source["label"],
            source_url=source["url"],
        ),
    ).model_dump(mode="json")


g = load("knowledge_l_tests", "run_knowledge_quality_l.py")


def install(monkeypatch, root, failure=None, bad_source=False):
    # Synthetic transport regression uses the CURRENT adapter/schema, not a G replay.
    calls = []

    class Fake:
        def __init__(self, **kw):
            assert kw["max_retries"] == 0

        def bind_tools(self, tools, **kw):
            assert kw["tool_choice"] == "generate_quest_proposal"
            return self

        def invoke(self, messages):
            sid = f"L-{len(calls) + 1:02d}"
            assert (root / f".cache/knowledge-quality-l-budget/{sid}.attempt.json").is_file()
            saved = json.loads((root / ".cache/knowledge-quality-l/raw.json").read_text(encoding="utf8"))
            row = saved["results"][len(calls)]
            assert row["status"] == "attempted_unknown" and row["model_messages"]
            assert row["model_payload"] == json.loads(messages[1].content)
            calls.append(sid)
            if failure == "interrupt":
                raise KeyboardInterrupt
            if failure in {"timeout", "rate_limit", "runner"}:
                cls = type(
                    {"timeout": "TimeoutError", "rate_limit": "RateLimitError", "runner": "Error"}[failure],
                    (Exception,),
                    {},
                )
                raise cls("SECRET ERROR")
            raw = raw_for(row)
            if bad_source:
                raw["learning_card"]["source_label"] = "wrong"
            raw["proposals"] = [
                dict(
                    title="synthetic",
                    description="synthetic",
                    estimated_minutes=100,
                    estimated_budget=None,
                    energy_level="high",
                    steps=["synthetic"],
                    based_on_star_ids=["invalid-id"],
                    rationale="synthetic",
                    uncertainties=[],
                )
            ]
            if failure == "invalid_model_output":
                raw["proposals"][0]["estimated_minutes"] = "SECRET VALUE"
                raw["SECRET EXTRA FIELD"] = "SECRET VALUE"
            return SimpleNamespace(
                tool_calls=[
                    dict(
                        name="wrong" if failure == "invalid_tool_call" else "generate_quest_proposal",
                        args=raw,
                    )
                ],
                invalid_tool_calls=[],
                usage_metadata=dict(input_tokens=10, output_tokens=20, total_tokens=30),
            )

    monkeypatch.setattr(model_adapter, "ChatOpenAI", Fake)
    return calls


def test_default_no_config_or_model(monkeypatch, capsys, tmp_path):
    with pytest.raises(ValueError, match="allow_live_required"):
        g.sample(object(), root=tmp_path)
    monkeypatch.setattr(g, "sample", lambda *a, **kw: pytest.fail("offline invoked sampler"))
    assert g.main([]) == 0
    assert json.loads(capsys.readouterr().out)["max_requests"] == 4


def test_fixed_material_and_continuation():
    rows = g.contexts()
    assert [r["sample_id"] for r in rows] == ["L-01", "L-02", "L-03", "L-04"]
    assert (
        rows[0]["context"]["request"]["learning_source"] == rows[3]["context"]["request"]["learning_source"]
    )
    assert rows[3]["context"]["request"]["parent_run_id"]
    assert rows[0]["expectations"] != rows[3]["expectations"]


@pytest.mark.parametrize(
    "changes",
    [
        {"mock_mode": True},
        {"model_api_key": ""},
        {"model_name": "other"},
        {"model_max_retries": 1},
        {"model_api_base_url": "https://api.openai.com/v1"},
    ],
)
def test_preflight_rejects_without_reservation(monkeypatch, tmp_path, changes):
    calls = install(monkeypatch, tmp_path)
    with pytest.raises(ValueError):
        g.sample(config(**changes), allow_live=True, authorization=g.AUTHORIZATION, root=tmp_path)
    assert not calls and not list(tmp_path.iterdir())


def test_four_slots_source_and_quest_failures_continue(monkeypatch, tmp_path):
    calls = install(monkeypatch, tmp_path, bad_source=True)
    report = g.sample(config(), root=tmp_path, allow_live=True, authorization=g.AUTHORIZATION)
    assert len(calls) == len(set(calls)) == report["attempted_requests"] == 4
    for row in report["results"]:
        assert row["status"] == "executed" and row["gate"]["reason"] == "source_gate_rejected"
        assert row["raw_output"]["proposals"] and not row["validated_output"]["proposals"]
        assert row["quest"]["proposals"][0]["constraint_errors"]
        assert not row["quest"]["proposals"][0]["retrieved_star_ids_match"]
        assert row["usage"]["total_tokens"] == 30
        assert all(r["score"] == "not_rated" for r in row["manual"].values())
    assert report["results"][0]["model_messages"] != report["results"][3]["model_messages"]
    for row in report["results"]:
        assert "temperature" in row["unset_parameters"]
        assert "temperature" not in row["actual_parameters"]
        assert row["actual_parameters"]["extra_body"] == {"enable_thinking": False}
        assert row["sdk_usage"]["total_tokens"] == 30
        assert "api_key" not in row["actual_parameters"]
    shutil.rmtree(tmp_path / ".cache/knowledge-quality-l")
    with pytest.raises(FileExistsError):
        g.sample(config(), root=tmp_path, allow_live=True, authorization=g.AUTHORIZATION)
    assert len(calls) == 4


@pytest.mark.parametrize(
    "failure", ["timeout", "rate_limit", "runner", "invalid_tool_call", "invalid_model_output", "interrupt"]
)
def test_failure_stops_no_replay(monkeypatch, tmp_path, failure):
    calls = install(monkeypatch, tmp_path, failure)
    if failure == "interrupt":
        with pytest.raises(KeyboardInterrupt):
            g.sample(config(), root=tmp_path, allow_live=True, authorization=g.AUTHORIZATION)
        report = json.loads((tmp_path / ".cache/knowledge-quality-l/raw.json").read_text(encoding="utf8"))
        assert report["results"][0]["status"] == "attempted_unknown"
    else:
        report = g.sample(config(), root=tmp_path, allow_live=True, authorization=g.AUTHORIZATION)
        assert report["results"][0]["status"] == "failed"
    assert report["results"][1]["status"] == "not_run" and len(calls) == 1
    assert "SECRET" not in json.dumps(report)
    if failure == "invalid_model_output":
        assert report["results"][0]["validation_errors"] == [
            dict(path=["proposals", 0, "estimated_minutes"], type="int_parsing"),
            dict(path=["<unknown_field>"], type="extra_forbidden"),
        ]
    with pytest.raises(FileExistsError):
        g.sample(config(), root=tmp_path, allow_live=True, authorization=g.AUTHORIZATION)


def test_double_request_blocked(monkeypatch, tmp_path):
    calls = install(monkeypatch, tmp_path)
    original = ModelAdapter.proposals

    def double(self, *args):
        original(self, *args)
        return original(self, *args)

    monkeypatch.setattr(ModelAdapter, "proposals", double)
    report = g.sample(config(), root=tmp_path, allow_live=True, authorization=g.AUTHORIZATION)
    assert len(calls) == 1
    assert report["results"][0]["failure_type"] == "request_budget_exceeded"


def test_storage_failure_never_calls_or_restarts(monkeypatch, tmp_path):
    calls = install(monkeypatch, tmp_path)

    def fail(*a):
        raise OSError("SECRET STORAGE")

    monkeypatch.setattr(g, "snapshot", fail)
    with pytest.raises(OSError):
        g.sample(config(), root=tmp_path, allow_live=True, authorization=g.AUTHORIZATION)
    assert not calls
    with pytest.raises(FileExistsError):
        g.sample(config(), root=tmp_path, allow_live=True, authorization=g.AUTHORIZATION)


def test_raw_unchanged_by_diagnostics():
    row = g.contexts()[0]
    raw = raw_for(row)
    before = deepcopy(raw)
    g.quest_diagnostics(row["context"], raw)
    g.observe(g.AgentRequest.model_validate(row["context"]["request"]), raw)
    assert raw == before


def test_offline_subprocess_audit():
    import subprocess
    import sys

    script = r"""
import sys,runpy

def audit(event,args):
    if event.startswith('socket.') or event.startswith('sqlite3.'):
        raise RuntimeError('offline access forbidden')
    if event == 'open':
        name=str(args[0]).replace(chr(92),'/')
        if name.endswith('/.env') or name == '.env' or '/.cache/' in name:
            raise RuntimeError('private file forbidden')
sys.addaudithook(audit)
sys.argv=['evals/run_knowledge_quality_l.py']
runpy.run_path(sys.argv[0],run_name='__main__')
"""
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "-c", script],
        cwd=g.ROOT,
        capture_output=True,
        text=True,
        encoding="utf8",
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["mode"] == "offline_plan"


def test_attempt_storage_failure_stops(monkeypatch, tmp_path):
    calls = install(monkeypatch, tmp_path)
    create = g.durable_create

    def fail_attempt(path, value):
        if path.name.endswith(".attempt.json"):
            raise OSError("SECRET STORAGE")
        return create(path, value)

    monkeypatch.setattr(g, "durable_create", fail_attempt)
    report = g.sample(config(), root=tmp_path, allow_live=True, authorization=g.AUTHORIZATION)
    assert not calls and report["results"][0]["status"] == "failed"
    assert report["results"][1]["status"] == "not_run"


def test_persisted_global_slots_block(monkeypatch, tmp_path):
    calls = install(monkeypatch, tmp_path)
    create = g.durable_create

    def prefill(path, value):
        create(path, value)
        if path.name == "plan.json":
            for i in range(4):
                create(path.parent / f"occupied-{i}.attempt.json", {})

    monkeypatch.setattr(g, "durable_create", prefill)
    report = g.sample(config(), root=tmp_path, allow_live=True, authorization=g.AUTHORIZATION)
    assert not calls and report["results"][0]["failure_type"] == "request_budget_exceeded"


@pytest.mark.parametrize("authorization", [None, "", "AGENT-004-L:5"])
def test_explicit_authorization_required(tmp_path, authorization):
    with pytest.raises(ValueError, match="allow_live_required"):
        g.sample(object(), allow_live=True, authorization=authorization, root=tmp_path)
    assert not list(tmp_path.iterdir())


def test_suite_tampering_rejected(monkeypatch, tmp_path):
    target = tmp_path / "evals"
    target.mkdir()
    path = target / "knowledge_l_cases.json"
    original = (g.ROOT / "evals/knowledge_l_cases.json").read_bytes()
    path.write_bytes(original.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    monkeypatch.setattr(g, "ROOT", tmp_path)
    assert len(g.contexts()) == 4
    path.write_bytes(original + b" ")
    with pytest.raises(ValueError, match="fixed_l_suite_changed"):
        g.contexts()


def test_usage_missing_is_unknown(monkeypatch, tmp_path):
    install(monkeypatch, tmp_path)
    factory = model_adapter.ChatOpenAI

    class Missing(factory):
        def invoke(self, messages):
            response = super().invoke(messages)
            response.usage_metadata = None
            return response

    monkeypatch.setattr(model_adapter, "ChatOpenAI", Missing)
    report = g.sample(config(), root=tmp_path, allow_live=True, authorization=g.AUTHORIZATION)
    assert all(row["usage"] == row["sdk_usage"] == "unknown" for row in report["results"])


def test_rubric_tampering_rejected(monkeypatch, tmp_path):
    (tmp_path / "evals").mkdir()
    (tmp_path / "evals/KNOWLEDGE_L_RUBRIC.md").write_text("changed", encoding="utf8")
    monkeypatch.setattr(g, "ROOT", tmp_path)
    with pytest.raises(ValueError, match="fixed_l_rubric_changed"):
        g.sample(config(), allow_live=True, authorization=g.AUTHORIZATION, root=tmp_path)
    assert not (tmp_path / ".cache").exists()
