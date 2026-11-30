"""AGENT-007 single-use two-case public window. Default offline; no daily Live switch."""

# ruff: noqa: E402
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import shutil
import sys
from time import perf_counter
from types import SimpleNamespace
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend"), str(ROOT / "evals")]
BASE = ROOT / ".cache/agent007-live"
FREEZE = BASE / "freeze"
LEDGER = BASE / "budget"
SOURCE = BASE / "source.db"
AUTH = "AGENT-007:2runs:6requests"
WINDOW = "legacy"
MAX_REQUESTS = 6
FILES = sorted(
    [str(p.relative_to(ROOT)).replace("\\", "/") for p in (ROOT / "backend/app").glob("*.py")]
    + [
        "evals/run_autonomous_live.py",
        "evals/autonomous_live_cases.json",
        "evals/collect_learning_quality_v3.py",
        "evals/run_live.py",
        "pyproject.toml",
        "uv.lock",
    ]
)
PARAMETERS = dict(
    model="qwen3.8-flash",
    timeout=30,
    max_tokens=2048,
    max_retries=0,
    use_responses_api=False,
    extra_body={"enable_thinking": False},
    temperature="unset",
    tool_choice="auto",
    parallel_tool_calls=False,
)


def select_window(window):
    """New window reuses this runner; never mutates legacy evidence or slots."""
    global BASE, FREEZE, LEDGER, SOURCE, AUTH, WINDOW, MAX_REQUESTS
    if window != "final-v1":
        raise ValueError("legacy_window_closed")
    WINDOW, MAX_REQUESTS = window, 3
    BASE = ROOT / ".cache/agent007-final-v1"
    FREEZE, LEDGER, SOURCE = BASE / "freeze", BASE / "budget", BASE / "source.db"
    AUTH = "AGENT-007-FINAL-v1:1run:3requests"


def cases():
    data = json.loads((ROOT / "evals/autonomous_live_cases.json").read_text("utf8"))
    if WINDOW == "final-v1":
        data["version"] = "agent007-final-v1"
        data["cases"] = data["cases"][:1]
        data["cases"][0]["expectation"] = (
            "First two decisions autonomous or early end; final request exposes only submit_exploration_result. Grounded direction or insufficient evidence; no fourth request."
        )
        data["limits"]["total_requests"] = 3
    return data


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@contextmanager
def isolated_environment():
    values = dict(
        DATABASE_URL="sqlite:///" + SOURCE.as_posix(),
        MOCK_MODE="false",
        MODEL_MAX_RETRIES="0",
        LANGSMITH_TRACING="false",
        LANGCHAIN_TRACING_V2="false",
    )
    previous = {k: os.environ.get(k) for k in values}
    try:
        os.environ.update(values)
        yield
    finally:
        for k, v in previous.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def runtime():
    from app.autonomous import SYSTEM_PROMPT, tool_definitions, phase_contracts, STRATEGY_VERSION
    from app.tool_diagnostics import sdk_versions
    from app.config import Settings

    config = Settings()
    return dict(
        cases=cases(),
        window=WINDOW,
        max_requests=MAX_REQUESTS,
        prompt=SYSTEM_PROMPT,
        tools=tool_definitions(),
        parameters=PARAMETERS,
        strategy=STRATEGY_VERSION,
        phase_contracts=phase_contracts(),
        budget_schedule=[
            dict(
                used_requests=n,
                remaining_requests_including_current=3 - n,
                stage="final" if n == 2 else "exploration",
            )
            for n in range(3)
        ],
        configuration=dict(
            provider=config.model_provider,
            model=config.model_name,
            timeout=config.model_timeout,
            max_tokens=config.model_max_tokens,
            retries=config.model_max_retries,
            effective_mock=config.effective_mock,
            endpoint_sha256=hashlib.sha256(config.model_api_base_url.encode()).hexdigest(),
        ),
        dependencies={**sdk_versions(), **{p: version(p) for p in ("langgraph", "sqlalchemy")}},
    )


def prepare():
    from alembic.config import Config
    from alembic import command
    from sqlalchemy.orm import Session
    from app.db import make_engine
    from app.models import Star, UserPreference
    from collect_learning_quality_v3 import durable_create

    assert not FREEZE.exists() and not LEDGER.exists() and not SOURCE.exists(), "existing_window"
    BASE.mkdir(parents=True, exist_ok=True)
    command.upgrade(Config(str(ROOT / "alembic.ini")), "head")
    engine = make_engine("sqlite:///" + SOURCE.as_posix())
    data = runtime()
    with Session(engine) as session:
        for row in data["cases"]["stars"]:
            session.add(
                Star(
                    **row,
                    original_text=f"公开合成演示兴趣：{row['title']}，不是科学资料。",
                    description=f"合成用户希望探索：{row['title']}",
                    tags=[row["category"]],
                    source_type="manual",
                    created_at=datetime(2026, 11, 29, tzinfo=timezone.utc),
                )
            )
        session.add(UserPreference(id=1, explicit=data["cases"]["preferences"], candidates=[]))
        session.commit()
    engine.dispose()
    FREEZE.mkdir()
    hashes = {}
    for name in FILES:
        hashes[name] = digest(ROOT / name)
        target = FREEZE / "snapshot" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    manifest = dict(
        created_at=datetime.now(timezone.utc).isoformat(),
        files=hashes,
        runtime=data,
        database_sha256=digest(SOURCE),
        database="public synthetic only; seven Stars, zero Quests/Runs",
    )
    durable_create(FREEZE / "manifest.json", manifest)
    (FREEZE / "manifest.sha256").write_text(digest(FREEZE / "manifest.json"), encoding="ascii")
    verify()
    return manifest


def verify():
    assert digest(FREEZE / "manifest.json") == (FREEZE / "manifest.sha256").read_text("ascii"), (
        "manifest_changed"
    )
    manifest = json.loads((FREEZE / "manifest.json").read_text("utf8"))
    assert set(manifest["files"]) == set(FILES), "source_list_changed"
    for name, sha in manifest["files"].items():
        assert digest(ROOT / name) == sha and digest(FREEZE / "snapshot" / name) == sha, (
            "source_snapshot_changed"
        )
    assert manifest["runtime"] == runtime(), "runtime_changed"
    assert digest(SOURCE) == manifest["database_sha256"], "source_database_changed"
    return manifest


def safe_text(value):
    if not isinstance(value, str):
        return None
    if any(
        s in value.lower()
        for s in ("reasoning_content", "api_key", "authorization", "sk-", "bearer ", "response_headers")
    ):
        return "<redacted>"
    return value[:16000]


def public_response(message):
    from app.autonomous import SCHEMAS
    from app.tool_diagnostics import value_type

    usage = getattr(message, "usage_metadata", None)
    metadata = getattr(message, "response_metadata", {}) or {}
    finish = metadata.get("finish_reason")
    calls = []
    for group in ("tool_calls", "invalid_tool_calls"):
        for c in getattr(message, group, []) or []:
            name = c.get("name")
            args = None
            if name in SCHEMAS:
                try:
                    args = json.loads(
                        json.dumps(
                            SCHEMAS[name].model_validate(c.get("args")).model_dump(), ensure_ascii=False
                        )
                    )
                    if any(
                        s in json.dumps(args).lower()
                        for s in ("api_key", "reasoning_content", "sk-", "bearer ")
                    ):
                        args = None
                except ValueError:
                    pass
            calls.append(
                dict(
                    group=group,
                    name=name if name in SCHEMAS else "<redacted>",
                    id=safe_text(c.get("id")),
                    arguments_type=value_type(c.get("args")),
                    arguments=args,
                )
            )
    valid = getattr(message, "tool_calls", []) or []
    invalid = getattr(message, "invalid_tool_calls", []) or []
    conditions = (
        (["sdk_invalid_tool_calls"] if invalid else [])
        + (["no_valid_tool_call"] if not valid else [])
        + (["multiple_tool_calls"] if len(valid) > 1 else [])
        + (["unknown_tool"] if any(c.get("name") not in SCHEMAS for c in valid) else [])
    )
    return dict(
        user_visible_text=safe_text(getattr(message, "content", None)),
        calls=calls,
        conditions=conditions,
        finish_reason=finish if finish in ("stop", "length", "tool_calls", "content_filter") else None,
        usage={
            k: usage[k]
            for k in ("input_tokens", "output_tokens", "total_tokens")
            if isinstance(usage, dict) and type(usage.get(k)) is int and usage[k] >= 0
        }
        or None,
        valid_count=len(getattr(message, "tool_calls", []) or []),
        invalid_count=len(getattr(message, "invalid_tool_calls", []) or []),
    )


def public_messages(messages):
    rows, pending = [], {}
    for msg in messages:
        row = dict(role=msg.type)
        if msg.type == "ai":
            assert not pending, "unanswered_tool_call"
            row["response"] = public_response(msg)
            pending = {c["id"]: c for c in row["response"]["calls"] if c["group"] == "tool_calls"}
        else:
            row["content"] = safe_text(msg.content)
        if msg.type == "tool":
            assert msg.tool_call_id in pending, "tool_message_unmatched"
            row.update(tool_call_id=msg.tool_call_id, association_verified=True)
            del pending[msg.tool_call_id]
        elif msg.type == "human":
            assert not pending, "unanswered_tool_call"
        rows.append(row)
    assert not pending, "unanswered_tool_call"
    return rows


class BudgetClient:
    def __init__(self, sdk, case, report, persist, verifier=verify, ledger=LEDGER):
        self.sdk, self.case, self.report, self.persist = sdk, case, report, persist
        self.verifier, self.ledger, self.count = verifier, ledger, 0

    def invoke(self, messages):
        from collect_learning_quality_v3 import durable_create

        self.verifier()
        assert self.count < 3 and self.report["attempts"] < MAX_REQUESTS, "request_limit"
        context = public_messages(messages)
        self.count += 1
        self.report["attempts"] += 1
        name = f"{self.case}-{self.count}"
        durable_create(
            self.ledger / f"{name}.attempt.json",
            dict(
                case=self.case,
                number=self.count,
                attempted_at=datetime.now(timezone.utc).isoformat(),
                messages=context,
            ),
        )
        row = dict(number=self.count, status="attempted_unknown", messages=context)
        from app.autonomous import request_control, phase_contracts

        if "\nRUN_CONTROL=" in messages[0].content:
            control = request_control(messages)
            row["control"] = control
            row["tool_contract"] = phase_contracts()[control["stage"]]
        self.report["cases"][self.case]["requests"].append(row)
        self.persist()
        start = perf_counter()
        try:
            response = self.sdk.invoke(messages)
            row.update(status="returned", response=public_response(response))
            return response
        except Exception:
            row.update(status="failed", safe_error="sdk_or_capture_failure")
            raise
        finally:
            row["elapsed_ms"] = round((perf_counter() - start) * 1000)
            self.persist()
            durable_create(self.ledger / f"{name}.result.json", row)


def sample(config, sdk_factory=None):
    from sqlalchemy import text
    from sqlalchemy.orm import Session
    from app.db import make_engine
    from app.autonomous import AutonomousExplorer, ExploreGoal, live_client
    from run_live import validate_live_config
    from collect_learning_quality_v3 import durable_create, snapshot

    validate_live_config(config)
    assert config.model_provider == "bailian" and config.model_name == "qwen3.8-flash"
    assert config.model_timeout == 30 and config.model_max_tokens == 2048 and config.model_max_retries == 0
    manifest = verify()
    assert not LEDGER.exists(), "window_already_used"
    LEDGER.mkdir()
    durable_create(LEDGER / "plan.json", manifest)
    report = dict(
        attempts=0,
        mode="live",
        cases={
            c["id"]: dict(status="not_run", goal=c["goal"], requests=[])
            for c in manifest["runtime"]["cases"]["cases"]
        },
    )

    def persist():
        snapshot(BASE / "results.json", report)

    persist()
    engine = make_engine("sqlite:///" + SOURCE.as_posix())
    try:
        from langsmith import tracing_context

        with tracing_context(enabled=False), Session(engine) as session:
            session.execute(text("PRAGMA query_only=ON"))
            for case in manifest["runtime"]["cases"]["cases"]:
                cid = case["id"]
                entry = report["cases"][cid]
                run = SimpleNamespace(events=[])
                start = perf_counter()
                try:
                    sdk = (sdk_factory or live_client)(config)
                    client = BudgetClient(sdk, cid, report, persist, verifier=verify, ledger=LEDGER)
                    result = AutonomousExplorer(session, run, client, mode="live").execute(
                        ExploreGoal(**case["goal"])
                    )
                    returned = [r for r in entry["requests"] if r["status"] == "returned"]
                    observed = any(
                        any(m["role"] == "tool" and m.get("association_verified") for m in r["messages"])
                        for r in returned
                    )
                    entry.update(
                        status="executed",
                        state=result,
                        events=run.events,
                        complete_loop=bool(result.get("final") and result["tool_executions"] and observed),
                        model_name=config.model_name,
                        mode="live",
                        run_id=str(uuid4()),
                    )
                    if result.get("safe_error") or len(returned) != client.count:
                        entry["status"] = "stopped"
                        break
                except Exception:
                    entry.update(status="failed", safe_error="runner_or_persistence_failure")
                    break
                finally:
                    entry["elapsed_ms"] = round((perf_counter() - start) * 1000)
                    persist()
                    durable_create(LEDGER / f"{cid}.complete.json", entry)
    finally:
        engine.dispose()
        report["source_database_unchanged"] = digest(SOURCE) == manifest["database_sha256"]
        persist()
        durable_create(LEDGER / "closed.json", dict(attempts=report["attempts"]))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--allow-live", action="store_true")
    parser.add_argument("--authorization")
    parser.add_argument("--window", choices=["legacy", "final-v1"], default="legacy")
    args = parser.parse_args()
    assert not (args.prepare and args.allow_live), "separate_prepare_required"
    if args.window == "final-v1":
        select_window(args.window)
    elif args.prepare or args.allow_live:
        raise ValueError("legacy_window_closed")
    os.chdir(ROOT)
    with isolated_environment():
        if args.prepare:
            prepare()
            print("Frozen baseline saved and independently verified; requests=0")
        elif args.allow_live:
            assert args.authorization == AUTH, "explicit_authorization_required"
            from app.config import Settings

            report = sample(Settings())
            print(
                json.dumps(
                    dict(
                        attempts=report["attempts"],
                        statuses={k: v["status"] for k, v in report["cases"].items()},
                    )
                )
            )
        else:
            print(json.dumps(dict(mode="offline_plan", authorization=AUTH, parameters=PARAMETERS)))
    print("Temporary environment restored")


if __name__ == "__main__":
    main()
